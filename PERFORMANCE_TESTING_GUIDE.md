# Complete Performance Testing Guide

## Overview

This guide covers everything about load testing your Task Manager API with Locust.

---

## What You've Been Provided

### 1. **Locust Installation** ✅
- Installed via `pip install locust`
- Ready to use on Windows
- See: `LOCUST_INSTALLATION.md`

### 2. **Load Test Scenario** ✅
- Realistic user behavior simulation
- 100 concurrent users
- Weighted task distribution
- See: `locustfile.py`

### 3. **Scenario Design Documentation** ✅
- Explains why weights matter
- Explains task distribution
- Expected behaviors
- See: `LOAD_TEST_SCENARIO_DESIGN.md`

### 4. **Expected Bottlenecks Analysis** ✅
- Predicted performance issues
- Why they occur
- How to confirm them
- See: `EXPECTED_BOTTLENECKS.md`

### 5. **Running Instructions** ✅
- Step-by-step test execution
- Dashboard interpretation
- Troubleshooting
- See: `run_load_test.md`

---

## Quick Start (5 Minutes)

### Terminal 1: Start API
```bash
cd C:\claudeprojects\FirstProject
uvicorn main:app --reload
```

### Terminal 2: Run Load Test
```bash
cd C:\claudeprojects\FirstProject
locust -f locustfile.py -H http://localhost:8000 -u 100 -r 10 -t 5m
```

### Terminal 3: Monitor (Optional)
```bash
# Opens web dashboard automatically
# Visit: http://localhost:8089
```

The test will run for 5 minutes, showing real-time metrics.

---

## Understanding the Load Test

### What Happens:

```
TIME 0:00 → 0:10 (Ramp-up phase):
├─ 0:00 - 1 simulated user joins
├─ 0:01 - 11 users (spawning 10/sec)
├─ 0:02 - 21 users
├─ ...
├─ 0:10 - 100 users (full load reached)

TIME 0:10 → 5:00 (Full load phase):
├─ 100 concurrent users active
├─ Each doing realistic tasks:
│  ├─ 36% listing all tasks
│  ├─ 21% creating new tasks
│  ├─ 14% viewing single task
│  ├─ 14% updating tasks
│  ├─ 7% deleting tasks
│  └─ 7% health checks
├─ Each waits 1-3 seconds between actions
└─ Generating 30-40 requests/second

TIME 5:00: Test complete, results shown
```

### Expected Results:

```
Total Requests: ~8,000-10,000
├─ Health checks: ~800
├─ Auth operations: ~450
├─ Task creation: ~1,000
├─ Task listing: ~3,600
├─ Task updates: ~1,000
├─ Task deletions: ~500

Response Times:
├─ Health: 15ms average ✅
├─ Login: 150ms average ⚠️
├─ Create task: 120ms average ⚠️
├─ List tasks: 80-150ms average ⚠️
├─ Update task: 130ms average ⚠️
├─ Delete task: 90ms average ⚠️

Success Rate: >98%
Error Rate: <2%
```

---

## The 5 Bottlenecks You'll Find

### 1. File I/O Bottleneck 🔴 CRITICAL

**What it is:**
- Using JSON files instead of database
- Each operation reads/writes entire file
- File locking causes delays

**How to spot it:**
- POST /tasks response time: 100ms → grows to 500ms+
- Max response: 1000-2000ms (timeouts)
- Error rate increases from 0% → 2-5%

**Why it happens:**
```
10 users trying to save tasks simultaneously:
User 1: Lock file, save, release (100ms)
User 2: Wait for lock (50ms), save, release (150ms)
User 3: Wait for lock (100ms), save, release (200ms)
User 10: Wait for lock (450ms), save, release (550ms) ← Very slow!
```

**The fix:**
Migrate from JSON to PostgreSQL database
```
Impact: 3-5x faster
Effort: 1-2 hours
Result: Can handle 200-300 users instead of 100
```

---

### 2. Authentication Bottleneck 🔴 HIGH

**What it is:**
- Bcrypt password hashing is intentionally slow
- Designed to prevent cracking, but slows logins

**How to spot it:**
- POST /auth/login: 150-400ms (much slower than other ops)
- Consistent across all users
- CPU usage spikes during authentication

**Why it happens:**
```
Bcrypt hashing is slow-by-design:
- 10 iterations of complex crypto
- Takes 50-200ms per password
- With 100 concurrent users, CPU saturates
```

**The fix:**
Implement token caching and refresh tokens
```
Impact: 2-3x faster logins
Effort: 30-60 minutes
Result: Users login once, use token for days
```

---

### 3. Memory Growth Bottleneck 🟡 HIGH

**What it is:**
- All data loaded into Python memory
- No cleanup → memory grows continuously
- Can cause "out of memory" crashes

**How to spot it:**
- Memory usage grows from 50MB → 200MB over 5 min
- Graph always trending upward
- Python process gets slower over time

**Why it happens:**
```
Each new task added to tasks_db dictionary:
tasks_db[new_id] = {
    "title": "Task 1",
    "description": "...",
    "status": "todo",
    ...
}

Over 5 minutes: 5000+ tasks created
All stored in RAM → 500MB+ memory!
Never cleaned up → Memory leak.
```

**The fix:**
Use proper database with automatic memory management
```
Impact: Memory stays constant
Effort: Same as bottleneck #1 (database migration)
Result: Can run indefinitely without memory issues
```

---

### 4. Pagination Bottleneck 🟡 MEDIUM

**What it is:**
- GET /tasks returns ALL tasks for user
- With 5000 tasks, must iterate all
- No indexing or query optimization

**How to spot it:**
- GET /tasks response time: 50ms → grows to 200ms
- Slower than single task lookup
- Slowness increases as test progresses

**Why it happens:**
```
Current code:
for task in tasks_db.values():        # Iterate ALL 5000 tasks
    if task["user_id"] == user_id:    # Check each one
        results.append(task)          # Filter in Python

Better approach (database):
SELECT * FROM tasks WHERE user_id = ? LIMIT 50
└─ Database uses index → 5-10ms instead of 100ms
```

**The fix:**
Implement pagination and use database indexes
```
Impact: 5-10x faster list operations
Effort: 30 minutes
Result: Handle 50% more concurrent users
```

---

### 5. Concurrency Bottleneck 🟡 MEDIUM

**What it is:**
- Global Python dictionaries not thread-safe
- Race conditions under concurrent load
- Occasional errors or corrupted data

**How to spot it:**
- Errors like "KeyError" or "RuntimeError: dict changed size"
- Error rate increases under high load
- Low frequency but happens consistently

**Why it happens:**
```
User 1: data = tasks_db.copy()          # Start reading
User 2: tasks_db[new_id] = new_task     # Writes while User 1 reads
User 1: for task in data.values()       # Data changed! Error!
```

**The fix:**
Use database with transaction support
```
Impact: Eliminates race conditions
Effort: Same as bottleneck #1 (database migration)
Result: Data integrity guaranteed
```

---

## Quick Reference: What to Check

### During the Test (Watch Dashboard):

```
✓ Users count: Should ramp from 0 → 100
✓ RPS (Requests/sec): Should stay at 35-45
✓ Response times: Should stay relatively flat
✗ Errors increasing: Bad sign
✗ Response times growing: Bottleneck found
```

### After the Test (Read Statistics):

```
Check each endpoint:
├─ GET /health
│  └─ Should be <20ms average
├─ POST /auth/login
│  └─ Should be 100-200ms (bcrypt is slow)
├─ POST /auth/register
│  └─ Should be <150ms
├─ GET /tasks
│  └─ Should be <100ms (might grow)
├─ POST /tasks
│  └─ Should be <150ms (might grow)
├─ GET /tasks/{id}
│  └─ Should be <50ms
├─ PUT /tasks/{id}
│  └─ Should be <150ms
└─ DELETE /tasks/{id}
   └─ Should be <120ms
```

---

## Performance Targets

### Acceptable Performance:
```
Endpoint              Avg     P95      P99     Error%
─────────────────────────────────────────────────────
GET /health          <20ms   <30ms    <50ms   <0.1%
GET /tasks/{id}      <30ms   <60ms    <100ms  <0.1%
DELETE /tasks        <100ms  <200ms   <400ms  <0.5%
GET /tasks           <100ms  <200ms   <400ms  <1%
PUT /tasks           <120ms  <300ms   <600ms  <1%
POST /tasks          <120ms  <300ms   <600ms  <1%
POST /auth/register  <120ms  <200ms   <300ms  <0.5%
POST /auth/login     <150ms  <300ms   <500ms  <0.5%
```

### Performance Issues:
```
If you see:
├─ Response time >500ms for any endpoint
├─ Error rate >2%
├─ Max response time >2000ms
└─ Memory growing linearly
→ You've found a bottleneck!
```

---

## Optimization Roadmap

### Phase 1: Database Migration (CRITICAL)
**Priority:** Fix before production
**Timeline:** 1-2 hours
**Impact:** 3-5x faster, fixes 3 bottlenecks

```bash
# Steps:
1. Install PostgreSQL
2. Create database
3. Create SQLAlchemy models
4. Migrate from JSON to database
5. Rerun load test
6. Observe 3-5x improvement
```

### Phase 2: Add Pagination (HIGH)
**Priority:** Within 1 week
**Timeline:** 30 minutes
**Impact:** 5-10x faster list operations

```python
@app.get("/tasks")
async def list_tasks(
    skip: int = 0,
    limit: int = 50,
    current_user: TokenData = Depends(verify_token)
):
    # Return only 50 tasks at a time
    tasks = db.query(Task)\
        .filter(Task.user_id == current_user.user_id)\
        .offset(skip)\
        .limit(limit)\
        .all()
    return tasks
```

### Phase 3: Implement Caching (MEDIUM)
**Priority:** Within 2 weeks
**Timeline:** 1 hour
**Impact:** 10-100x faster for cached data

```python
# Use Redis for caching
import redis

cache = redis.Redis(host='localhost', port=6379)

# Cache user's task list for 5 minutes
cache_key = f"user:{user_id}:tasks"
if cache.exists(cache_key):
    tasks = json.loads(cache.get(cache_key))
else:
    tasks = db.query(Task).filter(...).all()
    cache.setex(cache_key, 300, json.dumps(tasks))
```

### Phase 4: Connection Pooling (MEDIUM)
**Priority:** Within 1 month
**Timeline:** 30 minutes
**Impact:** 2-3x faster database access

```python
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40
)
```

### Phase 5: Async Operations (LOW)
**Priority:** Optimization
**Timeline:** 2-3 hours
**Impact:** Better concurrency

```python
# Use async SQLAlchemy
from sqlalchemy.ext.asyncio import create_async_engine

engine = create_async_engine("postgresql+asyncpg://...")

@app.get("/tasks")
async def list_tasks(current_user: TokenData):
    async with AsyncSession(engine) as session:
        tasks = await session.execute(
            select(Task).where(Task.user_id == current_user.user_id)
        )
```

---

## Expected Improvements Timeline

```
Current (JSON files):
├─ Can handle: ~100 concurrent users
├─ Throughput: 35-40 RPS
└─ Response time: 50-150ms average

After Phase 1 (PostgreSQL):
├─ Can handle: 250-300 concurrent users (+150%)
├─ Throughput: 90-120 RPS (+150%)
└─ Response time: 20-80ms average (-50%)

After Phase 2 (Pagination):
├─ Can handle: 350-400 concurrent users
├─ Throughput: 140-180 RPS
└─ Response time: 15-60ms average

After Phase 3 (Caching):
├─ Can handle: 500-600 concurrent users
├─ Throughput: 250-350 RPS
└─ Response time: <50ms average

After Phase 4 (Connection Pooling):
├─ Can handle: 800-1000 concurrent users
├─ Throughput: 500+ RPS
└─ Response time: <30ms average
```

---

## How to Use This Information

### Step 1: Run the Test
```bash
locust -f locustfile.py -H http://localhost:8000 -u 100 -r 10 -t 5m
```

### Step 2: Review Results
- Check response times
- Look for errors
- Note which endpoints are slow

### Step 3: Confirm Bottleneck
- Does POST /tasks get slower over time?
  → File I/O bottleneck
- Is POST /auth/login much slower?
  → Authentication bottleneck
- Does memory grow?
  → Memory leak
- Does GET /tasks get slower?
  → Pagination needed
- Any occasional errors?
  → Concurrency issue

### Step 4: Follow Optimization Roadmap
- Start with Phase 1 (Database)
- Rerun test after each phase
- Confirm improvements

### Step 5: Retest and Celebrate
- Each optimization should show 2-5x improvement
- Update targets for next optimization
- Track progress

---

## Files for Reference

| File | Purpose |
|------|---------|
| `locustfile.py` | Load test scenario (run this) |
| `LOCUST_INSTALLATION.md` | Installation guide |
| `LOAD_TEST_SCENARIO_DESIGN.md` | Detailed scenario explanation |
| `EXPECTED_BOTTLENECKS.md` | What bottlenecks to expect |
| `run_load_test.md` | Step-by-step testing instructions |
| `PERFORMANCE_TESTING_GUIDE.md` | This file |

---

## Key Concepts Summary

| Concept | Meaning |
|---------|---------|
| **Concurrent Users** | Number of simulated users hitting API simultaneously |
| **RPS** | Requests Per Second (throughput) |
| **Response Time** | How long API takes to respond |
| **Percentile** | P95 = 95% of requests are faster than this |
| **Bottleneck** | Resource that's limiting performance |
| **Ramp-up** | Gradual increase in concurrent users |
| **Throughput** | Total requests processed per second |
| **Error Rate** | % of requests that fail |

---

## Next Steps

1. **Run the test** (5 minutes)
   ```bash
   locust -f locustfile.py -H http://localhost:8000 -u 100 -r 10 -t 5m
   ```

2. **Review results** (10 minutes)
   - Open http://localhost:8089
   - Check statistics tab
   - Note slow endpoints

3. **Confirm bottlenecks** (5 minutes)
   - Compare to expected bottlenecks
   - Check expected patterns

4. **Plan optimizations** (30 minutes)
   - Identify which phase to start with
   - Create database schema
   - Write migration code

5. **Implement** (1-2 hours for Phase 1)
   - Migrate to PostgreSQL
   - Update code
   - Test thoroughly

6. **Retest** (5 minutes)
   - Run load test again
   - Confirm improvements
   - Celebrate! 🎉

You now have a complete performance testing framework!
