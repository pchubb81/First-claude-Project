# Load Testing Scenario Design - Task Manager API

## Overview

This document explains how the load test is designed to realistically simulate user behavior and identify performance bottlenecks.

---

## The User Journey

Our load test simulates a typical Task Manager user:

### Phase 1: Setup (Happens Once)
```
┌──────────────────────────────────────┐
│ 1. Register with unique username     │
│    POST /auth/register               │
│    Status: 201 Created               │
└──────────────────────────────────────┘
              ↓
┌──────────────────────────────────────┐
│ 2. Login to get JWT token            │
│    POST /auth/login                  │
│    Response: {"access_token": "..."}│
└──────────────────────────────────────┘
              ↓
         Token stored in
         Authorization header
```

### Phase 2: Active Use (Loops Continuously)
```
Each simulated user repeatedly does:

1. Wait 1-3 seconds (user think time)
              ↓
2. Perform ONE of these tasks (based on weight):
   ├─ 36% chance: GET /tasks (list all tasks)
   ├─ 21% chance: POST /tasks (create new task)
   ├─ 14% chance: GET /tasks/{id} (view single task)
   ├─ 14% chance: PUT /tasks/{id} (update task)
   ├─ 7% chance: DELETE /tasks/{id} (delete task)
   └─ 7% chance: GET /health (check API health)
              ↓
         Receive response
              ↓
    Go back to step 1 (infinite loop)
```

---

## Task Weights Explained

### Why Weights Matter

Weights define **task probability**. They make the test realistic.

```
Actual Real-World Behavior:
├─ Users view their task list dozens of times per day
├─ Users create a few tasks daily
├─ Users update tasks frequently
├─ Users delete tasks rarely
└─ Users check API health almost never

Our Weight Distribution Mimics This:

Total Weight = 3 + 5 + 2 + 2 + 1 + 1 = 14

create_task (weight=3):
  Probability = 3/14 = 21.4%
  ↓
  Out of 100 operations, ~21 will be creating tasks

list_tasks (weight=5):
  Probability = 5/14 = 35.7%
  ↓
  Out of 100 operations, ~36 will be listing tasks

get_single_task (weight=2):
  Probability = 2/14 = 14.3%
  ↓
  Out of 100 operations, ~14 will be viewing one task

update_task (weight=2):
  Probability = 2/14 = 14.3%
  ↓
  Out of 100 operations, ~14 will be updating tasks

delete_task (weight=1):
  Probability = 1/14 = 7.1%
  ↓
  Out of 100 operations, ~7 will be deleting tasks

health_check (weight=1):
  Probability = 1/14 = 7.1%
  ↓
  Out of 100 operations, ~7 will be health checks
```

### Why This Distribution?

Based on typical app usage:

| Operation | Why | Realistic % |
|-----------|-----|------------|
| **List Tasks** | Users check their todo list constantly | 35-40% |
| **Create Task** | Users add new tasks regularly | 20-25% |
| **Update Task** | Users change task status/details | 10-15% |
| **View Task** | Users view task details | 10-15% |
| **Delete Task** | Users delete completed/unwanted tasks | 5-10% |
| **Health** | Background checks/monitoring | 5% |

---

## Concurrency & Load Simulation

### Test Command:
```bash
locust -f locustfile.py -H http://localhost:8000 -u 100 -r 10 -t 5m
```

What this means:

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `-f` | locustfile.py | Use this test file |
| `-H` | http://localhost:8000 | Target API at localhost:8000 |
| `-u` | 100 | Simulate 100 concurrent users |
| `-r` | 10 | Spawn 10 new users per second |
| `-t` | 5m | Run for 5 minutes total |

### Ramp-Up Phase:
```
Time 0:00 → 0:10: Users spawn gradually
├─ 0:00 - 1 user
├─ 0:01 - 11 users (10 new users/sec)
├─ 0:02 - 21 users
├─ ...
├─ 0:10 - 100 users (target reached)

Time 0:10 → 5:00: Full load (constant 100 users)
├─ Each making requests following task weights
├─ With 1-3 second wait between requests
├─ All using authenticated endpoints

Time 5:00: Test ends
```

### Why Gradual Ramp-Up?

```
Bad approach (instant 100 users):
[100 sudden requests at once]
→ API might crash
→ Useless data (not realistic)

Good approach (10 users/sec for 10 sec):
[10][10][10][10][10][10][10][10][10][10]
→ API gradually gets overloaded
→ Can see exact point where performance degrades
```

---

## What Gets Measured

### Response Time Metrics

Locust tracks response times for each endpoint:

```
/tasks [GET] - List all tasks
├─ Min:        15ms   (fastest response)
├─ Max:        250ms  (slowest response)
├─ Mean:       45ms   (average response)
├─ Median:     40ms   (50th percentile)
├─ 95th %ile:  80ms   (95% of requests faster than this)
├─ 99th %ile:  120ms  (99% of requests faster than this)
└─ Count:      5,234  (total requests)

/auth/login - User authentication
├─ Min:        50ms   (password hashing is expensive!)
├─ Max:        500ms
├─ Mean:       150ms  (slower due to bcrypt)
├─ Median:     140ms
├─ 95th %ile:  250ms
├─ 99th %ile:  350ms
└─ Count:      500

/tasks [POST] - Create task
├─ Min:        30ms
├─ Max:        300ms
├─ Mean:       80ms
└─ Count:      1,050
```

### Error Rates

```
Success vs Failure:
├─ Total Requests: 10,000
├─ Successful (2xx): 9,850 (98.5%)
├─ Failed (4xx/5xx): 150 (1.5%)
│  ├─ 400 Bad Request: 20
│  ├─ 401 Unauthorized: 10
│  ├─ 500 Server Error: 120
│  └─ Timeouts: 0
```

High error rates indicate:
- Authentication issues
- Validation problems
- Server overload
- Database bottlenecks

### Throughput

```
Requests Per Second (RPS):
├─ Peak RPS: 45 requests/second
├─ Average RPS: 35 requests/second
├─ Min RPS: 2 requests/second (during startup)

Interpretation:
- 100 concurrent users
- 1-3 second wait time between requests
- Average: (100 users / 2.5 sec wait) = 40 RPS ✓
```

---

## Expected Bottlenecks

Based on the code, we expect to find:

### 1. **Authentication Bottleneck** 🔴 CRITICAL
```
Why:
├─ Every user must login (registration + login)
├─ Password hashing (bcrypt) is intentionally slow
├─ JSON file I/O (slow compared to database)

Expected issue:
└─ Login requests will be slow (150-200ms)
```

### 2. **File I/O Bottleneck** 🔴 CRITICAL
```
Why:
├─ Using JSON files instead of database
├─ Every operation reads/writes files
├─ File locks cause serialization

Expected issue:
└─ Response times increase with concurrent users
```

### 3. **Memory/CPU Bottleneck** 🟡 HIGH
```
Why:
├─ Global dictionaries (users_db, tasks_db) in memory
├─ No database connection pooling
├─ No caching

Expected issue:
└─ High memory usage with many users
```

### 4. **Create Task Bottleneck** 🟡 HIGH
```
Why:
├─ 100 users creating tasks simultaneously
├─ File write operations not concurrent
├─ JSON serialization overhead

Expected issue:
└─ Slow create operations under load
```

### 5. **List Tasks Bottleneck** 🟡 MEDIUM
```
Why:
├─ Most frequent operation (36% of load)
├─ Filters data in Python (not database)
├─ Returns all tasks for user

Expected issue:
└─ Slow list operations as task count grows
```

---

## How to Interpret Results

### Good Performance:
```
Response Times:
├─ Average: < 100ms
├─ 95th percentile: < 200ms
├─ 99th percentile: < 500ms
└─ Error rate: < 0.1%

Verdict: ✅ Can handle 100 concurrent users comfortably
```

### Acceptable Performance:
```
Response Times:
├─ Average: 100-300ms
├─ 95th percentile: 200-500ms
├─ 99th percentile: 500-1000ms
└─ Error rate: < 1%

Verdict: ⚠️  Can handle 100 users but degrading
```

### Poor Performance:
```
Response Times:
├─ Average: > 500ms
├─ 95th percentile: > 1000ms
├─ 99th percentile: > 2000ms
└─ Error rate: > 5%

Verdict: ❌ Cannot handle 100 concurrent users
```

---

## Running the Test

### Step 1: Start the API
```bash
uvicorn main:app --reload
```

### Step 2: Run Locust
```bash
locust -f locustfile.py -H http://localhost:8000 -u 100 -r 10 -t 5m
```

### Step 3: View Results
Web UI opens at: `http://localhost:8089`

Dashboard shows:
- Real-time user count
- Current RPS
- Response time trends
- Error rates
- Per-endpoint statistics

### Step 4: Stop Test
Press Ctrl+C or click Stop in web UI

---

## Optimization Opportunities

After identifying bottlenecks, we can optimize:

### For File I/O Bottleneck:
```
Current: JSON files
↓
Solution: PostgreSQL database
├─ Concurrent read/write support
├─ Indexing for fast queries
├─ Connection pooling
└─ Expected: 3-5x faster
```

### For Authentication Bottleneck:
```
Current: Every login is bcrypt hashing
↓
Solution: Token caching + refresh tokens
├─ Cache valid tokens
├─ Longer-lived refresh tokens
├─ Less frequent bcrypt operations
└─ Expected: 2-3x faster
```

### For List Tasks Bottleneck:
```
Current: Filter in Python
↓
Solution: Database query + pagination
├─ Limit results (e.g., 50 tasks per page)
├─ Indexing on user_id
├─ Faster filtering at database level
└─ Expected: 5-10x faster
```

### For Memory Bottleneck:
```
Current: All data in memory
↓
Solution: Implement caching
├─ Redis for frequently accessed data
├─ Cache user tasks (expires after 5 min)
├─ Cache user preferences
└─ Expected: Reduce memory by 50%+
```

---

## Running Different Load Scenarios

### Light Load (Test if API works):
```bash
locust -f locustfile.py -H http://localhost:8000 -u 10 -r 2 -t 1m
# 10 users, 2/sec spawn, 1 minute
```

### Moderate Load (Typical usage):
```bash
locust -f locustfile.py -H http://localhost:8000 -u 50 -r 5 -t 5m
# 50 users, 5/sec spawn, 5 minutes
```

### High Load (Stress test):
```bash
locust -f locustfile.py -H http://localhost:8000 -u 200 -r 20 -t 10m
# 200 users, 20/sec spawn, 10 minutes
```

### Sustained Load (Endurance test):
```bash
locust -f locustfile.py -H http://localhost:8000 -u 100 -r 10 -t 30m
# 100 users for 30 minutes (find memory leaks, connection issues)
```

---

## Key Takeaways

1. **Weights make tests realistic** - They mimic actual user behavior patterns
2. **Gradual ramp-up is important** - Shows where performance degrades
3. **Measure multiple metrics** - Response time, errors, throughput
4. **Identify bottlenecks early** - Before production failure
5. **Test realistic scenarios** - Not just random requests
6. **Optimize based on data** - Use results to guide improvements

---

## Next Steps

1. Run the load test: `locust -f locustfile.py -H http://localhost:8000 -u 100 -r 10 -t 5m`
2. Monitor the web dashboard (http://localhost:8089)
3. Let it run for 5 minutes
4. Analyze the results
5. Identify bottlenecks
6. Create an optimization plan
