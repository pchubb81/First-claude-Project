"""
Load Testing Scenario for Task Manager API

This Locust file defines realistic user behavior:
1. Register a unique account
2. Login and get JWT token
3. Create tasks
4. Read tasks
5. Update tasks
6. Delete tasks
7. Repeat in realistic patterns

Run with:
  locust -f locustfile.py -H http://localhost:8000 -u 100 -r 10 -t 5m

This spawns 100 users, 10 per second, for 5 minutes
"""

import random
import string
from locust import HttpUser, task, between, events
from datetime import datetime

# Track metrics for reporting
class TaskManagerUser(HttpUser):
    """
    Simulates a realistic Task Manager user.

    User lifecycle:
    1. Register with unique username
    2. Login to get JWT token
    3. Perform realistic operations (create, read, update, delete tasks)
    4. Disconnect
    """

    # Wait time between requests (realistic user think time)
    # Users don't make requests instantly - they think between actions
    wait_time = between(1, 3)  # 1-3 seconds between requests

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.token = None
        self.username = None
        self.task_ids = []

    def on_start(self):
        """
        Called when a simulated user starts.
        This is the initialization/setup phase.
        """
        print(f"[{datetime.now().strftime('%H:%M:%S')}] User starting...")
        self.register()
        self.login()

    def on_stop(self):
        """Called when a simulated user stops."""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] User stopping...")

    # ==================== AUTHENTICATION ====================

    def register(self):
        """
        Register a new user with a unique username.
        Each user gets a unique username like: user_1234567890_abc123
        """
        # Generate unique username
        self.username = f"user_{random.randint(100000, 999999)}_{self.generate_random_string(5)}"
        password = "SecurePassword123!"  # All users use same strong password for simplicity

        response = self.client.post(
            "/auth/register",
            json={
                "username": self.username,
                "password": password
            },
            name="/auth/register"  # Group all register requests together
        )

        if response.status_code == 201:
            print(f"✓ Registered: {self.username}")
        else:
            print(f"✗ Registration failed for {self.username}: {response.status_code}")

    def login(self):
        """
        Login user and store JWT token for subsequent requests.
        This token is used in the Authorization header.
        """
        response = self.client.post(
            "/auth/login",
            json={
                "username": self.username,
                "password": "SecurePassword123!"
            },
            name="/auth/login"
        )

        if response.status_code == 200:
            self.token = response.json()["access_token"]
            print(f"✓ Logged in: {self.username}")
        else:
            print(f"✗ Login failed: {response.status_code}")

    def get_headers(self):
        """Get headers with JWT token for authenticated requests."""
        return {"Authorization": f"Bearer {self.token}"}

    # ==================== TASK OPERATIONS ====================

    @task(weight=3)
    def create_task(self):
        """
        Create a new task.
        Weight=3 means this task is 3x more likely than others.

        Why weight=3? Users create tasks frequently (more common operation)
        """
        title = f"Task {random.randint(1, 1000)}"
        description = f"Description for {title}. This is a test task."

        response = self.client.post(
            "/tasks",
            json={
                "title": title,
                "description": description
            },
            headers=self.get_headers(),
            name="/tasks [POST]"  # Group POST /tasks together
        )

        if response.status_code == 201:
            task_id = response.json().get("id")
            self.task_ids.append(task_id)
            # print(f"✓ Created task: {task_id[:8]}...")
        else:
            print(f"✗ Task creation failed: {response.status_code}")

    @task(weight=5)
    def list_tasks(self):
        """
        List all tasks for the user.
        Weight=5 means this is VERY common (users frequently view their task list)
        """
        response = self.client.get(
            "/tasks",
            headers=self.get_headers(),
            name="/tasks [GET]"
        )

        if response.status_code == 200:
            tasks = response.json()
            # print(f"✓ Listed {len(tasks)} tasks")
        else:
            print(f"✗ List tasks failed: {response.status_code}")

    @task(weight=2)
    def get_single_task(self):
        """
        Get a specific task by ID.
        Weight=2 (common, but less than listing all)
        """
        if not self.task_ids:
            return  # No tasks created yet

        task_id = random.choice(self.task_ids)

        response = self.client.get(
            f"/tasks/{task_id}",
            headers=self.get_headers(),
            name="/tasks/{id} [GET]"
        )

        if response.status_code != 200:
            print(f"✗ Get task failed: {response.status_code}")

    @task(weight=2)
    def update_task(self):
        """
        Update a task (change title, description, or status).
        Weight=2 (common operation)
        """
        if not self.task_ids:
            return

        task_id = random.choice(self.task_ids)
        statuses = ["todo", "in-progress", "done"]

        response = self.client.put(
            f"/tasks/{task_id}",
            json={
                "title": f"Updated Task {random.randint(1, 100)}",
                "status": random.choice(statuses)
            },
            headers=self.get_headers(),
            name="/tasks/{id} [PUT]"
        )

        if response.status_code != 200:
            print(f"✗ Update task failed: {response.status_code}")

    @task(weight=1)
    def delete_task(self):
        """
        Delete a task.
        Weight=1 (less common operation)
        """
        if not self.task_ids:
            return

        task_id = self.task_ids.pop()  # Remove from our list

        response = self.client.delete(
            f"/tasks/{task_id}",
            headers=self.get_headers(),
            name="/tasks/{id} [DELETE]"
        )

        if response.status_code != 204:
            print(f"✗ Delete task failed: {response.status_code}")

    @task(weight=1)
    def health_check(self):
        """
        Occasionally check if API is healthy.
        Weight=1 (rare operation)
        """
        response = self.client.get(
            "/health",
            name="/health"
        )

        if response.status_code != 200:
            print(f"✗ Health check failed: {response.status_code}")

    # ==================== HELPER METHODS ====================

    @staticmethod
    def generate_random_string(length=5):
        """Generate random string for username uniqueness."""
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))


# ==================== LOAD TEST SCENARIO EXPLANATION ====================

"""
LOAD TEST TASK WEIGHTS & RATIOS:

This test simulates realistic user behavior:

Weight Distribution (total weight = 14):
├─ create_task (3):        21% of operations
├─ list_tasks (5):         36% of operations  ← Most common!
├─ get_single_task (2):    14% of operations
├─ update_task (2):        14% of operations
├─ delete_task (1):        7% of operations
├─ health_check (1):       7% of operations

Real-world user behavior:
- Users check their task list frequently (36% of time)
- Users create new tasks regularly (21% of time)
- Users update existing tasks (14% of time)
- Users view individual tasks (14% of time)
- Users occasionally delete tasks (7% of time)
- Occasional health checks (7% of time)

This distribution matches typical app usage patterns.

WAIT TIME:
- between(1, 3) seconds = users take 1-3 seconds between actions
- Realistic (humans don't click instantly)
- Allows API to recover between requests

USER LIFECYCLE:
1. on_start() → Register new account → Login (get token)
2. Loop → Perform realistic tasks with wait time
3. on_stop() → User disconnects

CONCURRENT USERS:
If we run with -u 100:
- 100 simulated users doing this simultaneously
- Each with their own unique account
- Making requests following the weight distribution
- With 1-3 second think time between actions

This stresses the API realistically!
"""
