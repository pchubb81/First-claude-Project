# How to Run the Load Test

## Prerequisites

1. **Locust installed**: ✅ Already done
2. **API running**: Start with `uvicorn main:app --reload`
3. **Test file ready**: ✅ `locustfile.py` created

---

## Step-by-Step Instructions

### Terminal Window 1: Start the API

```bash
cd C:\claudeprojects\FirstProject
uvicorn main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### Terminal Window 2: Run the Load Test

```bash
cd C:\claudeprojects\FirstProject
locust -f locustfile.py -H http://localhost:8000 -u 100 -r 10 -t 5m
```

You should see:
```
[2024-01-14 12:00:00] INFO: Starting Locust 2.X.X
[2024-01-14 12:00:00] INFO: Run started at 12:00:00 UTC

 Name                                                          # reqs      # fails |    Avg     Min     Max  |  Mean  |    Median |     95%ile |     99%ile | Min resp.time | Max resp.time
----------------------------------------------------------
```

Then a live dashboard at: `http://localhost:8089`

---

## What Happens During the Test

### Minute 0-1: Ramp-Up Phase
```
0:00 - 1 user joins (0-1 requests/sec)
0:01 - 11 users total (slowly increasing)
0:02 - 21 users total
...
0:10 - 100 users total (full load reached)
```

### Minute 1-5: Full Load Phase
```
1:00 - 100 concurrent users active
      ├─ 35-40 requests/second
      ├─ Various response times
      ├─ Building up task list (1000s of tasks)
      └─ Seeing first performance degradation

3:00 - Peak load observed
      ├─ Response times at max
      ├─ May see first errors
      └─ Database becoming slow

5:00 - Test stops
```

---

## Expected Results

Based on our code analysis (JSON files, no optimization):

### Response Time Distribution

```
GET /health:
├─ Average:    15ms  ✅ Very fast
├─ 95th %ile:  25ms
└─ 99th %ile:  40ms

GET /tasks (list):
├─ Average:    80ms  ⚠️  Gets slower with more tasks
├─ 95th %ile:  200ms
└─ 99th %ile:  400ms

POST /auth/login:
├─ Average:    150ms 🔴 Bcrypt hashing is slow
├─ 95th %ile:  250ms
└─ 99th %ile:  350ms

POST /tasks (create):
├─ Average:    120ms 🔴 File I/O bottleneck
├─ 95th %ile:  300ms
└─ 99th %ile:  600ms

PUT /tasks/{id} (update):
├─ Average:    130ms 🔴 File I/O bottleneck
├─ 95th %ile:  320ms
└─ 99th %ile:  620ms
```

### Error Rates

```
Under 100 concurrent users:
├─ Total Requests: 8,500-10,000
├─ Successful: 8,300+ (98%+)
├─ Failed: <100 (< 2%)
│  └─ Usually timeouts or rate limits
```

### Peak Throughput

```
Requests Per Second:
├─ Start: 2-3 RPS (few users)
├─ Peak: 35-45 RPS (100 users with 1-3 sec wait)
├─ Trend: Flat (should stay constant)
```

---

## How to Read the Locust Web Dashboard

Open: `http://localhost:8089`

### Statistics Tab
Shows per-endpoint metrics:
- Number of requests made
- Min/max/avg response times
- Error count and percentage
- Requests per second

### Charts Tab
Shows graphs:
- Response time over time (should stay steady)
- Users over time (ramp-up curve then flat)
- Requests per second trend
- Failures over time (should be near 0)

### Failures Tab
Shows any errors that occurred:
- 500 Server Errors
- 400 Bad Requests
- Connection timeouts
- You want this to be empty!

---

## Interpreting Results

### If Average Response Times Are Good (< 100ms):
```
✅ Your API is performant!
- Can safely handle 100+ concurrent users
- No immediate bottlenecks found
- Ready for moderate production load
```

### If Response Times Increase Over Time:
```
⚠️  Memory leak or database issue
- List tasks operation is getting slower
- Task list growing to thousands
- Need to implement pagination
- Need to optimize database queries
```

### If You See High Error Rates (>1%):
```
❌ API is overloaded
- May not handle 100 users
- Check server logs for errors
- Identify which endpoint is failing
- Optimize or scale up
```

### If Login is Much Slower Than Others (>300ms):
```
⚠️  Bcrypt hashing is bottleneck
- Normal behavior with password hashing
- Can improve with:
  - Caching auth tokens
  - Using refresh tokens
  - Increasing server resources
```

---

## Performance Optimization Plan

After identifying bottlenecks, optimize in this order:

### Priority 1: Database Migration
```
Current: JSON files
Target:  PostgreSQL
Impact:  3-5x faster, concurrent support
Time:    1-2 hours

Commands:
pip install sqlalchemy psycopg2-binary
# Migrate from JSON to PostgreSQL
```

### Priority 2: Add Pagination
```
Current: Return all tasks for user
Target:  Return 50 tasks at a time
Impact:  5-10x faster list operations
Time:    30 minutes

Code:
@app.get("/tasks?skip=0&limit=50")
async def list_tasks(skip: int = 0, limit: int = 50):
    # Return sliced results
```

### Priority 3: Add Caching
```
Current: Every request hits database
Target:  Cache frequently accessed data
Impact:  10-100x faster reads
Time:    1 hour

Tool: Redis
Benefits:
- Cache user tasks (5 min expiration)
- Cache user preferences
- Reduce database load by 70%+
```

### Priority 4: Connection Pooling
```
Current: New DB connection per request
Target:  Reuse connections
Impact:  2-3x faster
Time:    30 minutes

Code:
from sqlalchemy.pool import QueuePool
engine = create_engine(..., poolclass=QueuePool)
```

### Priority 5: Async Operations
```
Current: Blocking I/O in request handlers
Target:  Async database queries
Impact:  Better concurrency
Time:    2-3 hours

Tool: async SQLAlchemy driver
Benefits:
- Handle more concurrent requests
- Better resource utilization
```

---

## Stress Test Variations

After running the 100-user test, try:

### Test 1: Double the Load
```bash
locust -f locustfile.py -H http://localhost:8000 -u 200 -r 20 -t 5m
```
See where it breaks with 200 users.

### Test 2: Longer Duration
```bash
locust -f locustfile.py -H http://localhost:8000 -u 100 -r 10 -t 30m
```
Find memory leaks or connection issues over 30 minutes.

### Test 3: Slower Ramp-Up
```bash
locust -f locustfile.py -H http://localhost:8000 -u 100 -r 2 -t 15m
```
Gentler ramp-up to see performance at different load levels.

### Test 4: Spike Test
```bash
# Run normally, then suddenly stop and restart
# Simulate users logging off and back on
```

---

## Troubleshooting

### API crashes during test
```
Problem: "Connection refused"
Causes:
├─ API server crashed
├─ Out of memory
├─ Too many file descriptors open
├─ Database locked

Solution:
├─ Check server logs
├─ Reduce user count (-u 50)
├─ Increase wait time between requests
└─ Restart API
```

### High latency from the start
```
Problem: Even first user is slow
Causes:
├─ Slow machine
├─ Other processes using CPU
├─ Database not optimized
├─ Network issues

Solution:
├─ Close other applications
├─ Run test on dedicated machine
├─ Check system resources (CPU, RAM)
└─ Optimize database queries
```

### Requests work in test but fail in production
```
Problem: Different performance characteristics
Causes:
├─ Production data is larger
├─ More concurrent users
├─ Different server hardware
├─ Network latency

Solution:
├─ Use production-size datasets in testing
├─ Test with higher user counts
├─ Monitor production metrics
└─ Set up alerting for performance degradation
```

---

## Expected Output Example

When running the test, you'll see (in web UI):

```
┌─────────────────────────────────────────────────────────┐
│ Locust Web Interface                                    │
├─────────────────────────────────────────────────────────┤
│ Status: Running                                         │
│ Users: 100 (ramp-up complete)                          │
│ Spawn rate: 10 users/second                            │
│ Requests/second: 38                                    │
│ Failure rate: 0.3%                                     │
├─────────────────────────────────────────────────────────┤
│ Statistics:                                            │
│ ┌──────────────┬──────┬────┬────┬─────┬────┬──────┐   │
│ │ Name         │ #req │ Avg│Min │Max  │Fail│%Fail │   │
│ ├──────────────┼──────┼────┼────┼─────┼────┼──────┤   │
│ │/health       │ 850  │ 15 │ 8  │ 45  │  0 │ 0%   │   │
│ │/auth/login   │ 450  │150 │140 │ 300 │  1 │ 0%   │   │
│ │/tasks[GET]   │3600  │ 80 │ 20 │ 400 │ 10 │ 0.3% │   │
│ │/tasks[POST]  │ 950  │120 │100 │ 600 │  5 │ 0.5% │   │
│ │/tasks[PUT]   │ 950  │130 │110 │ 620 │  5 │ 0.5% │   │
│ │/tasks[DELETE]│ 450  │ 90 │ 80 │ 300 │  0 │ 0%   │   │
│ └──────────────┴──────┴────┴────┴─────┴────┴──────┘   │
└─────────────────────────────────────────────────────────┘
```

---

## Next Steps

1. **Start API**: `uvicorn main:app --reload`
2. **Run test**: `locust -f locustfile.py -H http://localhost:8000 -u 100 -r 10 -t 5m`
3. **Monitor**: Open http://localhost:8089
4. **Analyze**: Review statistics at end
5. **Optimize**: Use results to guide improvements
6. **Retest**: Confirm optimizations worked

The data you get will tell you exactly where your bottlenecks are and how to fix them!
