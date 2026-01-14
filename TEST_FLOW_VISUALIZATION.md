# Test Execution Flow - Visual Guide

## Complete Test Flow Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                    START TEST SUITE                          │
│              (13 requests, 30+ assertions)                   │
└────────────────────────────────┬─────────────────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │ HEALTH CHECK            │
                    │ GET /health             │
                    │ No authentication       │
                    └────────────┬────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
         │        ✅ PASS        │ Store as reference   │
         │   Status: 200         │                       │
         │   Body: { status:     │                       │
         │           "healthy"}  │                       │
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                ┌────────────────▼────────────────┐
                │ AUTHENTICATION TESTS             │
                │ (User Registration & Login)      │
                └────────────────┬────────────────┘
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        │        REQUEST 1       │     REQUEST 2          │
        │   Register User        │   Register Duplicate   │
        │   POST /auth/register  │   (Error Case)         │
        │                        │   POST /auth/register  │
        │   Body:                │   Same username        │
        │   {                    │                        │
        │     "username":        │   Expected Response:   │
        │       "testuser",      │   Status: 400          │
        │     "password":        │   Error: "already      │
        │       "Secure..."      │   exists"              │
        │   }                    │                        │
        └────────────────┬───────┴────────────────┬───────┘
                         │                        │
              ┌──────────▼──────────┐  ┌─────────▼────────┐
              │ ✅ PASS             │  │ ✅ PASS          │
              │ Status: 201         │  │ Status: 400      │
              │ Capture user_id:    │  │ Error handling   │
              │ a1b2c3d4-...        │  │ validated        │
              │                     │  │                  │
              │ store as:           │  │                  │
              │ {{user_id}}         │  │                  │
              └──────────┬──────────┘  └────────┬─────────┘
                         │                      │
                         └──────────────────────┘
                                 │
        ┌────────────────────────▼────────────────────────┐
        │                        │                        │
        │        REQUEST 3       │     REQUEST 4          │
        │   Login User           │   Login Invalid        │
        │   POST /auth/login     │   Password             │
        │                        │   (Error Case)         │
        │   Body:                │   POST /auth/login     │
        │   {                    │   Wrong password       │
        │     "username":        │                        │
        │       "testuser",      │   Expected Response:   │
        │     "password":        │   Status: 401          │
        │       "Secure..."      │   Error: "Invalid"     │
        │   }                    │                        │
        └────────────────┬───────┴────────────────┬───────┘
                         │                        │
              ┌──────────▼──────────┐  ┌─────────▼────────┐
              │ ✅ PASS             │  │ ✅ PASS          │
              │ Status: 200         │  │ Status: 401      │
              │ Capture JWT token:  │  │ Error handling   │
              │ eyJhbGc...          │  │ validated        │
              │                     │  │                  │
              │ store as:           │  │                  │
              │ {{access_token}}    │  │                  │
              └──────────┬──────────┘  └────────┬─────────┘
                         │                      │
                         └──────────────────────┘
                                 │
                ┌────────────────▼────────────────┐
                │   TASK CRUD TESTS                │
                │ (Using captured token)           │
                │ (Now authenticated)              │
                └────────────────┬────────────────┘
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        │        REQUEST 5       │     REQUEST 6          │
        │   Create Task          │   Create Without       │
        │   POST /tasks          │   Auth (Error)         │
        │   (Authenticated)      │   POST /tasks          │
        │                        │   (No token)           │
        │   Header:              │                        │
        │   Authorization:       │   Expected Response:   │
        │   Bearer {{token}}     │   Status: 403          │
        │                        │   Error: "Not auth"    │
        │   Body:                │                        │
        │   {                    │                        │
        │     "title":           │                        │
        │       "Buy Groceries"  │                        │
        │   }                    │                        │
        └────────────────┬───────┴────────────────┬───────┘
                         │                        │
              ┌──────────▼──────────┐  ┌─────────▼────────┐
              │ ✅ PASS             │  │ ✅ PASS          │
              │ Status: 201         │  │ Status: 403      │
              │ Capture task_id:    │  │ Auth enforced    │
              │ task-uuid-...       │  │                  │
              │                     │  │                  │
              │ store as:           │  │                  │
              │ {{task_id}}         │  │                  │
              └──────────┬──────────┘  └────────┬─────────┘
                         │                      │
                         └──────────────────────┘
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        │        REQUEST 7       │     REQUEST 8          │
        │   List All Tasks       │   Get Single Task      │
        │   GET /tasks           │   GET /tasks/{id}      │
        │                        │                        │
        │   Uses token:          │   Uses token &         │
        │   Bearer {{token}}     │   captured task_id:    │
        │                        │   {{task_id}}          │
        │   Response: Array      │                        │
        │   [                    │   Response: Single     │
        │     {                  │   {                    │
        │       "id": "...",     │     "id": "...",       │
        │       "title": "...",  │     "title": "...",    │
        │       ...              │     ...                │
        │     }                  │   }                    │
        │   ]                    │                        │
        └────────────────┬───────┴────────────────┬───────┘
                         │                        │
              ┌──────────▼──────────┐  ┌─────────▼────────┐
              │ ✅ PASS             │  │ ✅ PASS          │
              │ Status: 200         │  │ Status: 200      │
              │ Array returned      │  │ Correct task     │
              │ 1+ tasks in list    │  │ All fields OK    │
              └──────────┬──────────┘  └────────┬─────────┘
                         │                      │
                         └──────────────────────┘
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        │        REQUEST 9       │     REQUEST 10         │
        │   Get Non-existent     │   Update Task Status   │
        │   Task (Error)         │   PUT /tasks/{id}      │
        │   GET /tasks/invalid   │                        │
        │                        │   Body:                │
        │   Expected Response:   │   {                    │
        │   Status: 404          │     "status":          │
        │   Error: "not found"   │       "in-progress"    │
        │                        │   }                    │
        │                        │                        │
        │                        │   Response:            │
        │                        │   {                    │
        │                        │     "status":          │
        │                        │       "in-progress",   │
        │                        │     "updated_at": ...  │
        │                        │   }                    │
        └────────────────┬───────┴────────────────┬───────┘
                         │                        │
              ┌──────────▼──────────┐  ┌─────────▼────────┐
              │ ✅ PASS             │  │ ✅ PASS          │
              │ Status: 404         │  │ Status: 200      │
              │ Error handling      │  │ Status changed   │
              │ validated           │  │ updated_at newer │
              └──────────┬──────────┘  └────────┬─────────┘
                         │                      │
                         └──────────────────────┘
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        │       REQUEST 11       │     REQUEST 12         │
        │   Update Task          │   Delete Task          │
        │   Fields               │   DELETE /tasks/{id}   │
        │   PUT /tasks/{id}      │                        │
        │                        │   Expected Response:   │
        │   Body:                │   Status: 204          │
        │   {                    │   No Content           │
        │     "title":           │                        │
        │       "Updated...",    │                        │
        │     "description":     │                        │
        │       "New..."         │                        │
        │   }                    │                        │
        │                        │                        │
        │   Response:            │                        │
        │   {                    │                        │
        │     "title":           │                        │
        │       "Updated...",    │                        │
        │     ...                │                        │
        │   }                    │                        │
        └────────────────┬───────┴────────────────┬───────┘
                         │                        │
              ┌──────────▼──────────┐  ┌─────────▼────────┐
              │ ✅ PASS             │  │ ✅ PASS          │
              │ Status: 200         │  │ Status: 204      │
              │ Fields updated      │  │ Task deleted     │
              │ Status unchanged    │  │ No content body  │
              └──────────┬──────────┘  └────────┬─────────┘
                         │                      │
                         └──────────────────────┘
                                 │
        ┌────────────────────────▼────────────────────────┐
        │                        │                        │
        │       REQUEST 13       │   (Final Validation)   │
        │   Delete Deleted       │                        │
        │   Task (Error)         │                        │
        │   DELETE /tasks/id     │                        │
        │                        │                        │
        │   Expected Response:   │                        │
        │   Status: 404          │                        │
        │   Error: "not found"   │                        │
        │   (already deleted)    │                        │
        └────────────────┬───────┴────────────────┬───────┘
                         │                        │
              ┌──────────▼──────────┐  ┌─────────▼────────┐
              │ ✅ PASS             │  │ ✅ Complete      │
              │ Status: 404         │  │ Validation of    │
              │ Error handling      │  │ deletion working │
              │ validated           │  │                  │
              └──────────┬──────────┘  └────────┬─────────┘
                         │                      │
                         └──────────────────────┘
                                 │
                ┌────────────────▼────────────────┐
                │     ALL TESTS COMPLETED         │
                └────────────────┬────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │  FINAL TEST REPORT      │
                    │                         │
                    │  ✅ Total Passed: 13/13 │
                    │  ❌ Total Failed: 0/13  │
                    │                         │
                    │  Total Assertions:      │
                    │  ✅ Passed: 30+         │
                    │  ❌ Failed: 0           │
                    │                         │
                    │  Duration: 2.3 seconds  │
                    │  Timestamp: 2026-01-14  │
                    │                         │
                    └─────────────────────────┘
```

---

## Request-by-Request Execution

### Phase 1: Health Check (1 request)
```
REQUEST 1: GET /health
├─ No authentication needed
├─ Response: {"status": "healthy"}
└─ ✅ Validates API is running
```

---

### Phase 2: Authentication (4 requests)
```
REQUEST 2: POST /auth/register
├─ Create new user: testuser
├─ Capture: user_id (for later use)
└─ ✅ Response: 201 Created

REQUEST 3: POST /auth/register (duplicate)
├─ Attempt to create same username
├─ Verify: Error handling
└─ ✅ Response: 400 Bad Request

REQUEST 4: POST /auth/login
├─ Login with correct credentials
├─ Capture: access_token (JWT)
└─ ✅ Response: 200 OK

REQUEST 5: POST /auth/login (invalid)
├─ Attempt to login with wrong password
├─ Verify: Error handling
└─ ✅ Response: 401 Unauthorized
```

### Environment After Auth Phase:
```
{{access_token}} = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
{{user_id}}      = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
```

---

### Phase 3: Task Creation & Error Handling (3 requests)
```
REQUEST 6: POST /tasks (with auth)
├─ Header: Authorization: Bearer {{access_token}}
├─ Body: {"title": "Buy Groceries", "description": "..."}
├─ Response: {"id": "task-uuid-...", "status": "todo", ...}
├─ Capture: task_id (for later use)
└─ ✅ Response: 201 Created

REQUEST 7: POST /tasks (without auth)
├─ No Authorization header
├─ Verify: Authentication is enforced
└─ ✅ Response: 403 Forbidden

REQUEST 8: GET /health
├─ Reference validation
└─ ✅ Still healthy
```

### Environment After Creation Phase:
```
{{access_token}} = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
{{user_id}}      = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
{{task_id}}      = "task-uuid-12345"
```

---

### Phase 4: Read Operations (2 requests)
```
REQUEST 9: GET /tasks
├─ Header: Authorization: Bearer {{access_token}}
├─ Returns: Array of all user's tasks
└─ ✅ Response: 200 OK

REQUEST 10: GET /tasks/{{task_id}}
├─ Header: Authorization: Bearer {{access_token}}
├─ Returns: Single task object
└─ ✅ Response: 200 OK
```

---

### Phase 5: Update Operations (3 requests)
```
REQUEST 11: GET /tasks/invalid-id
├─ Verify: 404 handling for non-existent task
└─ ✅ Response: 404 Not Found

REQUEST 12: PUT /tasks/{{task_id}}
├─ Header: Authorization: Bearer {{access_token}}
├─ Body: {"status": "in-progress"}
├─ Returns: Updated task with new status
└─ ✅ Response: 200 OK

REQUEST 13: PUT /tasks/{{task_id}}
├─ Header: Authorization: Bearer {{access_token}}
├─ Body: {"title": "Updated...", "description": "..."}
├─ Returns: Updated task with new fields
└─ ✅ Response: 200 OK
```

---

### Phase 6: Delete Operations (2 requests)
```
REQUEST 14: DELETE /tasks/{{task_id}}
├─ Header: Authorization: Bearer {{access_token}}
├─ Deletes the task
└─ ✅ Response: 204 No Content

REQUEST 15: DELETE /tasks/{{task_id}}
├─ Attempt to delete already-deleted task
├─ Verify: 404 handling after deletion
└─ ✅ Response: 404 Not Found
```

---

## Key Points in Test Flow

### 1. **Sequential Execution**
Tests run in order, each depending on previous results:
- Login captures token
- Create task captures ID
- Update/delete use captured ID

### 2. **Automatic Variable Capture**
```javascript
// When this assertion runs:
pm.environment.set('access_token', jsonData.access_token);

// The token becomes available in next requests:
Authorization: Bearer {{access_token}}
```

### 3. **Error Handling Validation**
Each feature tested for both success and failure:
- Register success → Register duplicate (error)
- Login success → Login wrong password (error)
- Create success → Create without auth (error)
- Get task success → Get non-existent (error)
- Delete success → Delete again (error)

### 4. **Assertion Chains**
Multiple checks per request:
```javascript
pm.test('Status code is 201', ...)        // ✓
pm.test('Has id field', ...)              // ✓
pm.test('Status defaults to todo', ...)   // ✓
pm.test('Has timestamps', ...)            // ✓
pm.test('User ID matches', ...)           // ✓
```

---

## How Bruno Reports Results

### Success Output:
```
✅ Register New User                               [200ms]
   ✓ Status code is 201
   ✓ Response has user_id
   ✓ Response has username
   ✓ Response has created_at timestamp

✅ Login User                                      [150ms]
   ✓ Status code is 200
   ✓ Response has access_token
   ✓ Response has token type bearer
   ✓ Response has expires_in

✅ Create Task                                     [180ms]
   ✓ Status code is 201
   ✓ Response has task id
   ✓ Task title is correct
   ✓ Task status is todo
   ✓ Has created_at and updated_at timestamps
   ✓ User ID matches authenticated user

...
```

### Failure Output Example:
```
❌ Login User                                      [120ms]
   ✓ Status code is 200
   ✗ Response has access_token
     Expected property "access_token" to exist
     Got: { "error": "Invalid credentials", ... }
   ✗ Response has token type bearer
     Skipped due to previous failure

Next request "Create Task" SKIPPED
  Dependency not met (access_token not captured)
```

---

## Performance Metrics

### Typical Execution:
```
Request 1 (Health):              ~50ms
Request 2 (Register):            ~100ms
Request 3 (Register dup):        ~80ms
Request 4 (Login):               ~120ms
Request 5 (Login invalid):       ~110ms
Request 6 (Create task):         ~150ms
Request 7 (Create no auth):      ~90ms
Request 8 (List tasks):          ~80ms
Request 9 (Get task):            ~75ms
Request 10 (Get non-existent):   ~70ms
Request 11 (Update status):      ~100ms
Request 12 (Update fields):      ~100ms
Request 13 (Delete):             ~85ms
Request 14 (Delete again):       ~70ms
─────────────────────────────
Total Time:                      ~1,365ms (~1.4 seconds)

With assertions & overhead:      ~2.3 seconds total
```

---

This is exactly what happens when you click "Run" in Bruno! 🚀
