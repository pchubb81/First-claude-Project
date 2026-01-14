# Locust Installation & Setup Guide for Windows

## Option 1: Using pip (Easiest)

Locust requires Python 3.7+. Since you have Python installed, use pip:

```bash
pip install locust
```

Verify installation:
```bash
locust --version
```

Expected output: `Locust X.X.X`

---

## Option 2: Using Windows Package Managers

### Using Chocolatey (if installed)
```bash
choco install locust
```

### Using Scoop (if installed)
```bash
scoop install locust
```

---

## What Gets Installed

When you run `pip install locust`, you get:
- **locust**: The main CLI tool for running load tests
- **Python libraries**: Flask, gevent, requests, etc.
- **Web UI**: A dashboard to monitor tests in real-time
- **CLI mode**: Command-line interface for automated testing

---

## Verify Installation

```bash
# Check if locust command works
locust --help

# Should show options like:
# Usage: locust [OPTIONS]
#   -f, --locustfile TEXT
#   -u, --users INTEGER
#   -r, --spawn-rate INTEGER
#   -t, --run-time TEXT
#   -H, --host TEXT
```

---

## Quick Start Test

Create a simple test file `locustfile.py`:

```python
from locust import HttpUser, task, between

class SimpleUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def health_check(self):
        self.client.get("/health")

# Run with:
# locust -f locustfile.py -H http://localhost:8000
```

---

## System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Python | 3.7 | 3.9+ |
| RAM | 1GB | 4GB+ |
| Disk | 100MB | 500MB |
| Network | Stable | High bandwidth |

---

## Troubleshooting

### "locust: command not found"
- Make sure pip install completed successfully
- Try: `python -m locust --version`

### "Connection refused"
- Make sure your API is running: `uvicorn main:app --reload`
- Verify host is correct: `-H http://localhost:8000`

### Performance issues (high CPU/memory)
- Reduce number of users: `-u 50` instead of `-u 1000`
- Increase spawn rate: `-r 5` (spawn 5 users per second)
- Run on machine with more resources
