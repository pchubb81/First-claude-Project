# Expected Performance Bottlenecks - Analysis

Based on code review, here are the bottlenecks we expect to find when running the 100-user load test.

---

## Summary Table

| Bottleneck | Severity | Root Cause | Expected Impact | Fix |
|-----------|----------|-----------|-----------------|-----|
| File I/O | **CRITICAL** | JSON files used for all data | 3-5x slowdown with 100 users | Migrate to PostgreSQL |
| Authentication | **HIGH** | Bcrypt hashing (intentionally slow) | Login 2-3x slower than other ops | Token caching/refresh tokens |
| Memory Growth | **HIGH** | All data in memory + no GC | Memory leak over time | Implement proper database |
| List Tasks | **MEDIUM** | No pagination or indexing | Gets slower as task count grows | Add pagination + DB indexes |
| Concurrency | **MEDIUM** | Global state without locking | Race conditions under load | Use proper database |
| Error Handling | **LOW** | Weak exception handling | May miss errors in logs | Improve logging |

---

## Bottleneck #1: File I/O (CRITICAL)

### The Problem

Current implementation:
```python
# main.py - Global dictionaries
users_db = load_users()   # Read from JSON file
tasks_db = load_tasks()   # Read from JSON file

# Every operation writes back to file
def save_users(users: dict) -> None:
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)  # Synchronous write
```

With 100 concurrent users:
```
User 1: POST /tasks → Load tasks from file → Wait for file lock → Save → 100ms
User 2: POST /tasks → Load tasks from file → BLOCKED (file locked) → Wait 50ms → Save → 150ms
User 3: POST /tasks → Load tasks from file → BLOCKED → Wait 100ms → Save → 200ms
...
User 100: POST /tasks → Load tasks from file → BLOCKED → Wait 3000ms → Save → 3100ms!
```

### What We'll See in Load Test

```
POST /tasks (create):
├─ Average response: 120-150ms (OK at start)
├─ Max response: 500-2000ms (terrible under load)
├─ Error rate: 0-5% (timeouts)
└─ Trend: Gets worse over time as more tasks are created

Reason:
- JSON serialization overhead (slow)
- File locking (blocking operations)
- No concurrent read/write support
- Task count keeps growing → file gets bigger → slower
```

### Expected Graph Over Time

```
Response Time (ms)
│
500 ├─────────────────────────*
    │                      ╱╱╱
400 ├─────────────────────╱
    │                  ╱╱
300 ├────────────────╱─────── Growing!
    │              ╱╱
200 ├──────────────╱───────── As tasks increase
    │           ╱╱
100 ├────────────────────────
    │
  0 └─┴─────────────────────
    0    1    2    3    4    5 minutes
              ^
          File lock contention
          increases over time
```

### How to Confirm

Check in Locust dashboard:
```
POST /tasks Statistics:
├─ Average increases from 100ms → 200ms over 5 minutes?
├─ Max increases from 300ms → 1000ms+?
└─ Error rate increases from 0% → 2%+?
→ This confirms file I/O bottleneck!
```

### Solution

```python
# Instead of JSON files:
from sqlalchemy import create_engine

DATABASE_URL = "postgresql://user:password@localhost/tasks_db"
engine = create_engine(DATABASE_URL)

# Benefits:
# ✓ Concurrent read/write support
# ✓ Query optimization (no need to load everything)
# ✓ Indexing for fast searches
# ✓ ACID transactions
# ✓ Much faster: 10-30ms instead of 100-200ms
```

---

## Bottleneck #2: Authentication (HIGH)

### The Problem

```python
# auth.py
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
    #                          ↑
    # This uses bcrypt which intentionally takes 100-200ms!
```

Bcrypt is designed to be slow to prevent password cracking. But under load:

```
100 users × 150ms per login = 15,000ms total time
Under sequential loads, not too bad.

BUT with concurrent logins:
├─ Users 1-20: Normal speed (150ms each)
├─ Users 21-40: Slower (system CPU getting saturated)
├─ Users 41-100: Much slower (300-500ms each)
```

### What We'll See

```
POST /auth/login Statistics:
├─ Average: 150-200ms (bcrypt is slow by design)
├─ 95th %ile: 250-350ms
├─ 99th %ile: 400-500ms
└─ Much slower than other endpoints!
```

### Expected Pattern

```
Response Time by Percentile:
├─ Average (50th %ile): 150ms
├─ 95th percentile: 250ms
├─ 99th percentile: 400ms
└─ Max: 600-800ms

Why the wide distribution?
- CPU saturates with concurrent hashing
- Other requests get de-prioritized
- System load increases over time
```

### Solution Options

```python
# Option 1: Token Caching (5 minute cache)
from functools import lru_cache

@lru_cache(maxsize=1000)
def cached_login(username: str) -> Token:
    # Only hash once per user per 5 minutes
    # Subsequent logins from cache
    # Result: 150ms → 2ms (75x faster!)

# Option 2: Refresh Tokens
POST /auth/login → access_token + refresh_token
Tokens last:
├─ access_token: 15 minutes (fast, from cache)
├─ refresh_token: 7 days (used to get new access token)
Result: Users login once, then refresh token for week

# Option 3: OAuth/OpenID
Let third-party handle authentication
├─ Google/GitHub login
├─ No bcrypt burden
├─ 2-3x faster
```

---

## Bottleneck #3: Memory Growth (HIGH)

### The Problem

```python
# main.py
users_db = load_users()   # All users in memory
tasks_db = load_tasks()   # All tasks in memory!

# Over time:
├─ Start: 0 users, 0 tasks
├─ 1 min: 100 users, 500 tasks (≈50KB)
├─ 3 min: 100 users, 2000 tasks (≈200KB)
├─ 5 min: 100 users, 5000 tasks (≈500KB)

# No cleanup! Tasks keep growing.
```

### What We'll See

```
Memory Usage Over Time:
│
250MB ├──────────────*
      │            ╱╱
200MB ├────────────╱──────── Growing!
      │         ╱╱
150MB ├────────╱──────────── Memory leak
      │      ╱╱
100MB ├─────╱───────────────
      │   ╱╱
 50MB ├──╱────────────────
      │
  0MB └─┴──────────────────
       0   1   2   3   4   5
           Time (minutes)
```

Each new task added to `tasks_db[task_id] = {json object}`

Never cleaned up → Memory grows linearly

### Solution

```python
# Use database with automatic memory management
# Database stores data on disk, not in RAM
# Only load what's needed
# Memory usage stays constant ✓
```

---

## Bottleneck #4: List Tasks (MEDIUM)

### The Problem

```python
# main.py - List all tasks for user
@app.get("/tasks")
async def list_tasks(current_user: TokenData = Depends(verify_token)):
    """List all tasks for the current user."""
    # Filters data in Python (not database!)
    user_tasks = [
        TaskResponse(...)
        for task in tasks_db.values()  # Iterates ALL tasks!
        if task["user_id"] == current_user.user_id
    ]
    return user_tasks
```

Problem:
```
With 100 users × 50 tasks each = 5000 total tasks
Each list_tasks request must iterate all 5000 tasks!
└─ Takes ~50-100ms (slow!)

Better approach:
SELECT * FROM tasks WHERE user_id = ? LIMIT 50
└─ Takes ~5-10ms (10x faster!)
```

### What We'll See

```
GET /tasks Statistics:
├─ Average: 50-100ms
├─ Grows to 150-200ms as more tasks added
├─ No filtering optimization
└─ Most frequent operation (36% of load)
    So this is significant bottleneck!
```

### Why It Matters

```
Per minute with 100 users:
├─ 36% doing GET /tasks = ~360 requests/min
├─ Each takes 100ms = 36 seconds wasted
├─ Wastes 6% of total capacity!

With optimization:
├─ Each takes 10ms = 3.6 seconds
├─ Gains 32 seconds of capacity
└─ Handles 50% more concurrent users!
```

### Solution

```python
# Add pagination
@app.get("/tasks")
async def list_tasks(
    skip: int = 0,
    limit: int = 50,
    current_user: TokenData = Depends(verify_token)
):
    # With database:
    user_tasks = db.query(Task)\
        .filter(Task.user_id == user.id)\
        .offset(skip)\
        .limit(limit)\
        .all()  # Only fetch 50, not 5000!

# Response time: 100ms → 10ms
```

---

## Bottleneck #5: Concurrency (MEDIUM)

### The Problem

```python
# Global mutable state without synchronization
users_db = {}  # Not thread-safe!
tasks_db = {}  # Not thread-safe!

# Under concurrent load:
User 1: Read users_db
User 2: Write users_db (modify dictionary)
User 1: Iterate users_db (but it changed!) → KeyError or corrupted state
```

### What We'll See

```
Occasional errors during test:
├─ "KeyError: 'task-uuid-123'" (task was modified while iterating)
├─ "RuntimeError: dictionary changed size during iteration"
├─ Corrupted task data (race conditions)
└─ Low error rate (1-2%) but still bad!
```

### Why This Happens

```python
# Python list/dict operations are NOT atomic
Task 1: data = tasks_db.copy()          # Line 1
Task 2: tasks_db[new_id] = new_task     # Task 1 is between operations!
Task 1: return [t for t in data]        # data changed, iteration corrupted
```

### Solution

Use proper database with transaction support:
```python
# Database guarantees atomic operations
# "Either all or nothing" semantics
# No race conditions
# No corrupted data
```

---

## Expected Performance Summary

### Response Times Under 100 Concurrent Users

```
Endpoint                  Average    95th %ile   99th %ile
─────────────────────────────────────────────────────────
GET /health               15ms       25ms        40ms       ✅ Great
GET /tasks/{id}           25ms       50ms        100ms      ✅ Good
PUT /tasks/{id}           130ms      320ms       620ms      ⚠️  Slow
DELETE /tasks/{id}        90ms       200ms       400ms      ⚠️  Slow
POST /tasks               120ms      300ms       600ms      ⚠️  Slow (file I/O)
POST /auth/login          150ms      250ms       400ms      ⚠️  Slow (bcrypt)
GET /tasks                80-150ms   200-400ms   400-800ms  ⚠️  Very slow (grows over time!)
POST /auth/register       100ms      150ms       250ms      ⚠️  Slow
```

### Error Rates

```
Expected under 100 users:
├─ Timeouts: 0-1%
├─ Server errors (500): <0.1%
├─ Other errors: <0.5%
└─ Total: <2% (acceptable but not great)

If errors exceed 3%:
└─ API is overloaded
```

### Throughput

```
Requests per second:
├─ Peak RPS: 35-45
├─ Sustained RPS: 30-40
├─ Should stay constant throughout test
└─ If it drops over time → bottleneck found!
```

---

## How to Use This Analysis

### Before Running Test:
"Here's what I expect to find..."

### After Running Test:
"The results match my predictions! The bottlenecks are..."

### Next Steps:
"To fix this, I'll..."

---

## Confirmation Checklist

During load test, watch for:

- [ ] POST /tasks average time increases from 100ms → 200ms+?
  → **File I/O bottleneck CONFIRMED**

- [ ] POST /auth/login consistently takes 150-400ms?
  → **Bcrypt bottleneck CONFIRMED**

- [ ] Memory usage grows over 5 minutes?
  → **Memory leak CONFIRMED**

- [ ] GET /tasks response time increases over time?
  → **Task count growing bottleneck CONFIRMED**

- [ ] Occasional "KeyError" or "RuntimeError" in logs?
  → **Concurrency issue CONFIRMED**

If any are confirmed, the analysis is accurate and we know exactly what to fix!

---

## Optimization Impact Prediction

After fixing bottlenecks in order:

```
Current State (JSON files):
├─ Can handle: 50-100 concurrent users
├─ Throughput: 30-40 RPS
└─ Response time: 50-150ms average

After PostgreSQL migration (Priority 1):
├─ Can handle: 200-300 concurrent users  (+100%)
├─ Throughput: 60-100 RPS  (+50-75%)
└─ Response time: 20-80ms average  (-50%)

After pagination (Priority 2):
├─ Can handle: 300-400 concurrent users
├─ Throughput: 100-150 RPS
└─ Response time: 15-60ms average

After caching (Priority 3):
├─ Can handle: 500+ concurrent users
├─ Throughput: 200+ RPS
└─ Response time: <50ms average

After connection pooling (Priority 4):
├─ Can handle: 1000+ concurrent users
├─ Throughput: 500+ RPS
└─ Response time: <30ms average
```

The improvements compound! Each optimization builds on the previous one.
