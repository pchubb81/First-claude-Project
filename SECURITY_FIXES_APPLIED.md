# Security Fixes Applied to Task Manager API

## Overview
Applied **4 critical security fixes** to address vulnerabilities found in the comprehensive security audit.

---

## Critical Issue #1: Hardcoded Secret Key ✅ FIXED

### What Was Wrong:
The JWT secret key was hardcoded in `auth.py`:
```python
SECRET_KEY = "your-secret-key-change-in-production"  # VULNERABLE!
```

Anyone with access to the source code could forge authentication tokens for any user.

### How It Was Fixed:
1. **Removed hardcoded key** from auth.py
2. **Created .env file** for local development with a securely generated key
3. **Created .env.example** as template for deployment
4. **Added validation** to ensure SECRET_KEY is set and at least 32 characters
5. **Configured .gitignore** to prevent .env from being committed to git

### Files Changed:
- `auth.py` - Now loads SECRET_KEY from environment variable
- `.env` - Created with development secret key (randomly generated)
- `.env.example` - Template showing what variables are needed
- `.gitignore` - Prevents .env from being committed

### How to Use:
```bash
# The .env file is already set up for local development
# Just run your API:
uvicorn main:app --reload

# For production, set environment variables:
export SECRET_KEY="your-production-key-here"
```

### Generating a Production Key:
```python
python -c "import secrets; print(secrets.token_urlsafe(32))"
# Output: a-random-32-character-key-here
```

---

## Critical Issue #2: Open CORS Configuration ✅ FIXED

### What Was Wrong:
CORS was set to allow ALL origins:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows ANY website
    allow_credentials=True,  # But also sends authentication
)
```

Any malicious website could make API requests on behalf of logged-in users.

### How It Was Fixed:
1. **Restricted origins** to specific domains via environment variable
2. **Limited HTTP methods** to only necessary ones (GET, POST, PUT, DELETE)
3. **Limited headers** to only necessary ones (Content-Type, Authorization)
4. **Default configuration** for local development (localhost:3000, etc.)

### Files Changed:
- `main.py` - CORS now loads from ALLOWED_ORIGINS environment variable
- `.env` - Includes ALLOWED_ORIGINS configuration

### Updated Code:
```python
# Loads allowed origins from environment
allowed_origins = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:5173,http://127.0.0.1:3000"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,  # Only specific domains
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],  # Only needed methods
    allow_headers=["Content-Type", "Authorization"],  # Only needed headers
)
```

### For Production:
Set your frontend domain:
```bash
export ALLOWED_ORIGINS="https://yourdomain.com,https://www.yourdomain.com"
```

---

## Critical Issue #3: No Password Strength Requirements ✅ FIXED

### What Was Wrong:
Users could register with weak passwords like "12345678" or "password":
```python
password: str = Field(..., min_length=8, max_length=128)  # No strength requirements
```

Even with bcrypt hashing, weak passwords can be cracked through offline brute force.

### How It Was Fixed:
1. **Increased minimum length** from 8 to 12 characters
2. **Required uppercase letter** (A-Z)
3. **Required lowercase letter** (a-z)
4. **Required digit** (0-9)
5. **Required special character** (!@#$%^&*)
6. **Blocked common passwords** (password, qwerty, letmein, etc.)

### Files Changed:
- `models.py` - Added password strength validation

### Updated Code:
```python
class UserRegisterRequest(BaseModel):
    """User registration request."""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=12, max_length=128)

    @field_validator('password')
    @classmethod
    def validate_password_strength(cls, v):
        """Validate password meets security requirements."""
        # Check length
        if len(v) < 12:
            raise ValueError('Password must be at least 12 characters long')

        # Check for uppercase
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')

        # Check for lowercase
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')

        # Check for digit
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain at least one digit')

        # Check for special character
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')

        # Check against common passwords
        common_passwords = {'password', 'qwerty', 'letmein', ...}
        if v.lower() in common_passwords:
            raise ValueError('This password is too common. Please choose a stronger password.')

        return v
```

### Example Valid Passwords:
- ✅ `MySecurePass123!`
- ✅ `CorrectHorseBatteryStaple2024@`
- ❌ `password` (too simple)
- ❌ `Pass123` (too short)
- ❌ `PASSWORD123!` (no lowercase)

---

## Critical Issue #4: Missing Security Headers ✅ FIXED

### What Was Wrong:
The API didn't send security headers, leaving it vulnerable to:
- **XSS attacks** (JavaScript injection)
- **Clickjacking** (framing the site in an iframe)
- **MIME sniffing** (browsers interpreting content as different types)

### How It Was Fixed:
1. **Added SecurityHeadersMiddleware** to all responses
2. **Set X-Frame-Options = DENY** - Prevents clickjacking
3. **Set X-Content-Type-Options = nosniff** - Prevents MIME sniffing
4. **Set X-XSS-Protection** - Enables browser XSS protection
5. **Set Referrer-Policy** - Prevents leaking referrer information
6. **Set Content-Security-Policy** - Restricts where content can be loaded from
7. **Set Strict-Transport-Security** - Forces HTTPS in production

### Files Changed:
- `main.py` - Added SecurityHeadersMiddleware

### What These Headers Do:

| Header | What It Does |
|--------|-------------|
| `X-Frame-Options: DENY` | Website cannot be framed in an iframe (prevents clickjacking) |
| `X-Content-Type-Options: nosniff` | Browser must respect the Content-Type header (prevents MIME sniffing) |
| `X-XSS-Protection: 1; mode=block` | Enables XSS protection in older browsers |
| `Referrer-Policy: strict-origin-when-cross-origin` | Don't leak referrer to third-party sites |
| `Content-Security-Policy: default-src 'self'` | Only load content from the same origin |
| `Strict-Transport-Security: max-age=31536000` | Always use HTTPS for 1 year (production only) |

---

## Additional Security Improvements Applied

### Token Expiration Reduced:
- **Before:** 30 minutes
- **After:** 15 minutes
- **Why:** Limits the window of time a stolen token remains valid

Updated in `auth.py`:
```python
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))
```

### Login Input Validation Added:
- Username format validation (alphanumeric, underscore, hyphen, dots only)
- Password field constraints in login request

Updated in `models.py`:
```python
class UserLoginRequest(BaseModel):
    """User login request."""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=1, max_length=128)

    @field_validator('username')
    @classmethod
    def validate_username_format(cls, v):
        """Validate username contains only allowed characters."""
        if not re.match(r'^[a-zA-Z0-9._-]+$', v):
            raise ValueError('Username can only contain letters, numbers, underscore, hyphen, and dots')
        return v
```

---

## Summary of Files Modified

| File | Changes |
|------|---------|
| `auth.py` | Load SECRET_KEY from environment, reduce token expiration to 15 min |
| `main.py` | Load CORS origins from environment, add security headers middleware |
| `models.py` | Add password strength validation, username format validation |
| `.env` | Created with development secret key and CORS origins |
| `.env.example` | Created as template for deployment |
| `.gitignore` | Created to prevent .env files from being committed |

---

## Testing the Security Fixes

### Test 1: Password Strength Validation
```bash
# Try to register with weak password
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "weak"}'

# Response:
# {
#   "detail": "Password must be at least 12 characters long"
# }

# Try with strong password
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "MySecurePass123!"}'

# Response: 201 Created (success)
```

### Test 2: Security Headers
```bash
# Check if security headers are present
curl -I http://localhost:8000/health

# Response headers should include:
# X-Frame-Options: DENY
# X-Content-Type-Options: nosniff
# X-XSS-Protection: 1; mode=block
# Referrer-Policy: strict-origin-when-cross-origin
# Content-Security-Policy: default-src 'self'; ...
```

### Test 3: CORS Restriction
```bash
# Try request from unauthorized origin
curl -X GET http://localhost:8000/tasks \
  -H "Origin: https://attacker.com" \
  -H "Authorization: Bearer <token>"

# Response: CORS error (request blocked)
```

---

## What Still Needs to Be Done

### HIGH PRIORITY (Before Production):
1. **Rate Limiting** - Implement on authentication endpoints to prevent brute force
2. **Proper Database** - Migrate from JSON files to PostgreSQL with encryption
3. **HTTPS Configuration** - Deploy with SSL/TLS certificate
4. **Account Lockout** - Lock accounts after multiple failed login attempts
5. **Security Logging** - Log security events for audit trail

### MEDIUM PRIORITY:
1. **Input Sanitization** - Sanitize user input for XSS prevention
2. **Error Handling** - Improve error messages and logging
3. **Monitoring** - Set up alerts for security events

### LOW PRIORITY:
1. **Deployment Checklist** - Create detailed deployment security guide
2. **Dependency Updates** - Regular security updates for dependencies
3. **API Documentation** - Document security requirements in API docs

---

## How to Deploy Safely

### Before Deploying to Production:

1. **Set Environment Variables:**
   ```bash
   export SECRET_KEY="<generate-new-secure-key>"
   export ENVIRONMENT="production"
   export ALLOWED_ORIGINS="https://yourdomain.com"
   export ALGORITHM="HS256"
   export ACCESS_TOKEN_EXPIRE_MINUTES="15"
   ```

2. **Verify Configuration:**
   ```bash
   # Test that API starts without hardcoded secrets
   uvicorn main:app
   ```

3. **Test Security Headers:**
   ```bash
   curl -I https://your-api.com/health
   # Verify all security headers are present
   ```

4. **Test CORS:**
   ```bash
   # Verify CORS only allows your domain
   curl -X GET https://your-api.com/tasks \
     -H "Origin: https://yourdomain.com" \
     -H "Authorization: Bearer <token>"
   ```

5. **Test Password Validation:**
   ```bash
   # Verify weak passwords are rejected
   curl -X POST https://your-api.com/auth/register \
     -H "Content-Type: application/json" \
     -d '{"username": "test", "password": "weak"}'
   ```

---

## Security Checklist ✅

- [x] Removed hardcoded secrets
- [x] Restricted CORS to specific origins
- [x] Added password strength requirements
- [x] Added security headers
- [x] Reduced token expiration time
- [x] Added input validation
- [ ] Implement rate limiting on auth endpoints
- [ ] Migrate to proper database with encryption
- [ ] Configure HTTPS/TLS
- [ ] Implement account lockout
- [ ] Add security logging
- [ ] Set up monitoring and alerts

---

## Questions?

For more details on any of these fixes, see the comprehensive security audit report in the project documentation.

The 4 critical vulnerabilities have been addressed. The API is now significantly more secure and ready for further hardening before production deployment.
