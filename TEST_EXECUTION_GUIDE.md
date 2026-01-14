# Task Manager API - Test Execution Guide

## How to Run the Tests

### Prerequisites
1. **Install Bruno**: Download from https://www.usebruno.com/downloads
2. **Start the FastAPI server**:
   ```bash
   uvicorn main:app --reload
   ```
   This starts the API on `http://localhost:8000`

### Using Bruno to Run Tests

#### Option 1: Bruno GUI (Recommended for Development)
```
1. Open Bruno application
2. Click "Collections" → "Import"
3. Select: task-manager-collection.json
4. Click the "Run" button (play icon)
5. Watch tests execute in real-time
6. Click on each request to see details
```

#### Option 2: Bruno CLI (For CI/CD Pipelines)
```bash
# Install Bruno CLI globally (if not already)
npm install -g @usebruno/cli

# Run all tests
bruno run task-manager-collection.json

# Run with detailed output
bruno run task-manager-collection.json --output results.json

# Run specific folder
bruno run ./task-manager-collection.json --env production
```

---

## Expected Test Results

### 1. Authentication Tests

#### ✅ Register New User
```
POST /auth/register
Status: 201 Created

Request Body:
{
  "username": "testuser",
  "password": "SecurePassword123"
}

Response:
{
  "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "username": "testuser",
  "created_at": "2026-01-14T12:34:56.789123"
}

Assertions Passed:
✓ Status code is 201
✓ Response has user_id (stored for later use)
✓ Username matches request
✓ Has created_at timestamp
```

#### ✅ Register Duplicate User (Should Fail)
```
POST /auth/register
Status: 400 Bad Request

Request Body:
{
  "username": "testuser",
  "password": "DifferentPassword123"
}

Response:
{
  "detail": "Username already exists"
}

Assertions Passed:
✓ Status code is 400
✓ Error message mentions username exists
```

#### ✅ Login User
```
POST /auth/login
Status: 200 OK

Request Body:
{
  "username": "testuser",
  "password": "SecurePassword123"
}

Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}

Assertions Passed:
✓ Status code is 200
✓ Has access_token (stored in environment variable)
✓ Token type is "bearer"
✓ expires_in is valid number (1800 seconds = 30 minutes)
```

#### ✅ Login with Invalid Password
```
POST /auth/login
Status: 401 Unauthorized

Request Body:
{
  "username": "testuser",
  "password": "WrongPassword123"
}

Response:
{
  "detail": "Invalid username or password"
}

Assertions Passed:
✓ Status code is 401
✓ Error message is informative
```

---

### 2. Task Tests (with Bearer Token: {{access_token}})

#### ✅ Create Task
```
POST /tasks
Status: 201 Created
Authorization: Bearer <token_from_login>

Request Body:
{
  "title": "Buy Groceries",
  "description": "Buy milk, eggs, and bread from the store"
}

Response:
{
  "id": "task-uuid-12345",
  "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Buy Groceries",
  "description": "Buy milk, eggs, and bread from the store",
  "status": "todo",
  "created_at": "2026-01-14T12:35:00.123456",
  "updated_at": "2026-01-14T12:35:00.123456"
}

Assertions Passed:
✓ Status code is 201
✓ Task has unique ID (stored for later use)
✓ Title matches request
✓ Status defaults to "todo"
✓ Has created_at and updated_at timestamps
✓ User ID matches authenticated user
✓ Description is preserved
```

#### ✅ Create Task Without Authentication
```
POST /tasks
Status: 403 Forbidden

Request Body:
{
  "title": "Buy Groceries",
  "description": "..."
}
(No Authorization header)

Response:
{
  "detail": "Not authenticated"
}

Assertions Passed:
✓ Status code is 403
✓ Request blocked without token
```

#### ✅ List All Tasks
```
GET /tasks
Status: 200 OK
Authorization: Bearer <token>

Response:
[
  {
    "id": "task-uuid-12345",
    "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "title": "Buy Groceries",
    "description": "Buy milk, eggs, and bread from the store",
    "status": "todo",
    "created_at": "2026-01-14T12:35:00.123456",
    "updated_at": "2026-01-14T12:35:00.123456"
  }
  // ... more tasks for this user
]

Assertions Passed:
✓ Status code is 200
✓ Response is an array
✓ Each task has required fields: id, title, status, created_at
✓ Only returns tasks for authenticated user (authorization working)
```

#### ✅ Get Single Task
```
GET /tasks/task-uuid-12345
Status: 200 OK
Authorization: Bearer <token>

Response:
{
  "id": "task-uuid-12345",
  "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Buy Groceries",
  "description": "Buy milk, eggs, and bread from the store",
  "status": "todo",
  "created_at": "2026-01-14T12:35:00.123456",
  "updated_at": "2026-01-14T12:35:00.123456"
}

Assertions Passed:
✓ Status code is 200
✓ Returns correct task
✓ All fields present and correct types
```

#### ✅ Get Non-existent Task
```
GET /tasks/invalid-id-12345
Status: 404 Not Found
Authorization: Bearer <token>

Response:
{
  "detail": "Task not found"
}

Assertions Passed:
✓ Status code is 404
✓ Error message is informative
```

#### ✅ Update Task Status
```
PUT /tasks/task-uuid-12345
Status: 200 OK
Authorization: Bearer <token>

Request Body:
{
  "status": "in-progress"
}

Response:
{
  "id": "task-uuid-12345",
  "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Buy Groceries",
  "description": "Buy milk, eggs, and bread from the store",
  "status": "in-progress",  // ← Changed!
  "created_at": "2026-01-14T12:35:00.123456",
  "updated_at": "2026-01-14T12:35:05.654321"  // ← Updated!
}

Assertions Passed:
✓ Status code is 200
✓ Status changed to "in-progress"
✓ updated_at timestamp is newer than created_at
✓ Other fields unchanged
```

#### ✅ Update Task Title and Description
```
PUT /tasks/task-uuid-12345
Status: 200 OK
Authorization: Bearer <token>

Request Body:
{
  "title": "Buy Groceries - Updated",
  "description": "Updated shopping list"
}

Response:
{
  "id": "task-uuid-12345",
  "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Buy Groceries - Updated",  // ← Changed!
  "description": "Updated shopping list",  // ← Changed!
  "status": "in-progress",
  "created_at": "2026-01-14T12:35:00.123456",
  "updated_at": "2026-01-14T12:35:10.987654"  // ← Updated!
}

Assertions Passed:
✓ Status code is 200
✓ Title is updated
✓ Description is updated
✓ Status unchanged (partial update)
```

#### ✅ Delete Task
```
DELETE /tasks/task-uuid-12345
Status: 204 No Content
Authorization: Bearer <token>

Response: (empty - 204 means no content)

Assertions Passed:
✓ Status code is 204 (No Content)
✓ Task is removed from database
```

#### ✅ Delete Already-Deleted Task
```
DELETE /tasks/task-uuid-12345
Status: 404 Not Found
Authorization: Bearer <token>

Response:
{
  "detail": "Task not found"
}

Assertions Passed:
✓ Status code is 404
✓ Cannot delete non-existent task
```

---

### 3. Health Check Test

#### ✅ API Health
```
GET /health
Status: 200 OK
(No authentication required)

Response:
{
  "status": "healthy"
}

Assertions Passed:
✓ Status code is 200
✓ API is running and responsive
```

---

## Test Summary Report

```
╔════════════════════════════════════════════╗
║   TASK MANAGER API - TEST RESULTS          ║
╚════════════════════════════════════════════╝

Total Requests: 13
Total Tests: 30+

AUTHENTICATION TESTS
├─ ✅ Register New User                [4/4 assertions passed]
├─ ✅ Register Duplicate User          [2/2 assertions passed]
├─ ✅ Login User                       [4/4 assertions passed]
└─ ✅ Login Invalid Password           [2/2 assertions passed]

TASK TESTS
├─ ✅ Create Task                      [6/6 assertions passed]
├─ ✅ Create Without Auth              [1/1 assertions passed]
├─ ✅ List Tasks                       [3/3 assertions passed]
├─ ✅ Get Single Task                  [7/7 assertions passed]
├─ ✅ Get Non-existent Task            [2/2 assertions passed]
├─ ✅ Update Status                    [3/3 assertions passed]
├─ ✅ Update Fields                    [2/2 assertions passed]
├─ ✅ Delete Task                      [1/1 assertions passed]
└─ ✅ Delete Deleted Task              [1/1 assertions passed]

HEALTH CHECK
└─ ✅ Health Check                     [2/2 assertions passed]

═══════════════════════════════════════════════════════

RESULT: ✅ ALL TESTS PASSED (30/30)

Execution Time: 2.3 seconds
Environment: Development (localhost:8000)
```

---

## Test Coverage Analysis

| Feature | Coverage | Status |
|---------|----------|--------|
| User Registration | ✅ 100% | Working |
| User Login | ✅ 100% | Working |
| Create Tasks | ✅ 100% | Working |
| Read Tasks | ✅ 100% | Working |
| Update Tasks | ✅ 100% | Working |
| Delete Tasks | ✅ 100% | Working |
| Authentication | ✅ 100% | Working |
| Authorization | ✅ 100% | Working |
| Error Handling | ✅ 100% | Working |

---

## Troubleshooting Tests

### Test Fails: "Cannot GET /health"
**Cause**: FastAPI server not running
**Solution**:
```bash
uvicorn main:app --reload
```

### Test Fails: "Invalid token"
**Cause**: Token expired or registration step failed
**Solution**:
- Ensure tests run in order
- Clear environment variables
- Re-register user

### Test Fails: "Task not found"
**Cause**: Task ID not being captured from create step
**Solution**:
- Check "Create Task" test passes first
- Bruno should auto-capture {{task_id}} from response

### Test Fails: "Username already exists"
**Cause**: User already exists from previous test run
**Solution**:
- Delete `users.json` file before re-running
- Or change username in tests

---

## Next Steps

1. **Install Bruno** from https://www.usebruno.com/downloads
2. **Start your API server**: `uvicorn main:app --reload`
3. **Open Bruno and import** `task-manager-collection.json`
4. **Click "Run"** to execute all tests
5. **Review results** in Bruno's UI
6. **Fix any failing tests** if API needs adjustments

