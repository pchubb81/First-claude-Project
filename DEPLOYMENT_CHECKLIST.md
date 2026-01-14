# Pre-Deployment Checklist

Complete this checklist before deploying to production.

---

## 1. Infrastructure & Setup

### Files & Dependencies
- [ ] `main.py` exists and is well-structured
- [ ] `auth.py` contains authentication logic
- [ ] `models.py` contains data validation
- [ ] `requirements.txt` lists all dependencies with pinned versions
- [ ] All dependencies can be installed: `pip install -r requirements.txt`
- [ ] Virtual environment is set up and activated
- [ ] No `.pyc` files or `__pycache__` in repository

### Environment Configuration
- [ ] `.env` file exists with all required variables
- [ ] `.env.example` file exists as template
- [ ] `.gitignore` prevents `.env` from being committed
- [ ] All sensitive values are in environment, not hardcoded
- [ ] Environment variables are documented in `.env.example`

**Status:** [ ] PASS [ ] FAIL

---

## 2. Security Verification

### Secrets & Keys
- [ ] No hardcoded `SECRET_KEY` in source code
- [ ] `SECRET_KEY` loaded from environment variable
- [ ] `SECRET_KEY` is strong (32+ random characters)
- [ ] No API keys in source code
- [ ] No database passwords in source code
- [ ] Git history doesn't contain secrets (check: `git log -S "password" --all`)

### Authentication & Authorization
- [ ] JWT tokens are signed with strong key
- [ ] Token expiration is reasonable (15-30 minutes for access tokens)
- [ ] Refresh token mechanism exists (if using them)
- [ ] Password hashing uses bcrypt with proper rounds
- [ ] Password validation enforces: 12+ chars, uppercase, lowercase, digit, special char
- [ ] Users can only access their own data (authorization checks in place)

### API Security
- [ ] CORS is restricted to specific domains (not `["*"]`)
- [ ] CORS only allows necessary HTTP methods
- [ ] CORS only allows necessary headers
- [ ] SQL injection is prevented (using parameterized queries)
- [ ] XSS is prevented (input validation + sanitization)
- [ ] CSRF is prevented (proper CORS + SameSite cookies if using)
- [ ] Rate limiting is configured on auth endpoints
- [ ] Account lockout after failed login attempts is configured

### Security Headers
- [ ] `X-Frame-Options: DENY` is set (prevents clickjacking)
- [ ] `X-Content-Type-Options: nosniff` is set (prevents MIME sniffing)
- [ ] `X-XSS-Protection: 1; mode=block` is set (XSS protection)
- [ ] `Referrer-Policy: strict-origin-when-cross-origin` is set
- [ ] `Content-Security-Policy` is configured
- [ ] `Strict-Transport-Security` is set (HTTPS only)

### Database Security
- [ ] Using encrypted database (not plaintext files for prod)
- [ ] Database connection uses SSL/TLS
- [ ] Database user has minimal required permissions
- [ ] Database backups are encrypted
- [ ] Database password is strong and securely stored

**Status:** [ ] PASS [ ] FAIL

---

## 3. Code Quality

### Code Standards
- [ ] Code follows PEP 8 style guide
- [ ] Functions have docstrings explaining purpose
- [ ] Complex logic is commented
- [ ] No debugging code (print statements, breakpoints)
- [ ] No unused imports or variables
- [ ] Error handling is comprehensive
- [ ] No bare `except:` statements (always catch specific exceptions)

### Validation & Error Handling
- [ ] All user input is validated with Pydantic models
- [ ] HTTP error responses have appropriate status codes
- [ ] Error messages are helpful but don't leak sensitive info
- [ ] Exceptions are logged with context
- [ ] Database errors are handled gracefully
- [ ] Network timeouts are handled

### Performance
- [ ] No N+1 query problems
- [ ] Database queries are optimized (use indexes)
- [ ] Pagination is implemented for list endpoints
- [ ] Caching is used for frequently accessed data
- [ ] Async/await is used appropriately
- [ ] No blocking I/O in async functions
- [ ] Connection pooling is configured

### Code Structure
- [ ] Code is modular and organized
- [ ] Concerns are separated (auth, models, endpoints)
- [ ] Configuration is centralized
- [ ] Magic numbers are replaced with named constants
- [ ] DRY principle is followed (no code duplication)

**Status:** [ ] PASS [ ] FAIL

---

## 4. Testing

### API Testing
- [ ] Test collection covers all endpoints (happy path)
- [ ] Test collection covers error cases
- [ ] Tests validate response status codes
- [ ] Tests validate response data format
- [ ] Tests validate authorization (users can't access others' data)
- [ ] Authentication flow is tested (register → login → access token)
- [ ] Tests can be run with Bruno, Postman, or CLI

### Load Testing
- [ ] Load test scenario is realistic (matches actual user behavior)
- [ ] Load test defines user wait times (1-3 seconds)
- [ ] Load test specifies number of users to simulate
- [ ] Load test duration is sufficient (5+ minutes)
- [ ] API can handle 100+ concurrent users without errors
- [ ] Response times under load are acceptable (<200ms P95)
- [ ] Error rate under load is <1%

### Test Coverage
- [ ] All endpoints have tests
- [ ] All authentication flows are tested
- [ ] All error scenarios are tested
- [ ] Tests can be run automatically (CI/CD)
- [ ] Test results are documented

**Status:** [ ] PASS [ ] FAIL

---

## 5. Documentation

### Setup Documentation
- [ ] README explains how to install dependencies
- [ ] README explains how to run the application
- [ ] README explains how to configure environment variables
- [ ] Installation steps are tested and work

### API Documentation
- [ ] All endpoints are documented
- [ ] Request/response formats are documented
- [ ] Error responses are documented
- [ ] Authentication requirements are documented
- [ ] Rate limits are documented

### Testing Documentation
- [ ] How to run API tests is documented
- [ ] How to run load tests is documented
- [ ] Test results are documented
- [ ] How to interpret test results is explained

### Deployment Documentation
- [ ] Deployment steps are documented
- [ ] Rollback procedure is documented
- [ ] How to monitor the application is documented
- [ ] How to handle common issues is documented
- [ ] Emergency contacts are documented

### Security Documentation
- [ ] Security architecture is documented
- [ ] How secrets are managed is documented
- [ ] How to report security issues is documented
- [ ] Security best practices are documented

**Status:** [ ] PASS [ ] FAIL

---

## 6. Monitoring & Observability

### Logging
- [ ] Application logs all important events
- [ ] Application logs errors with context
- [ ] Application logs security events (login, failures)
- [ ] Logs include timestamps
- [ ] Logs include request IDs for tracing
- [ ] Logs don't include sensitive data (passwords, tokens)
- [ ] Log level can be configured via environment variable

### Monitoring & Alerts
- [ ] Application metrics are collected (response time, errors, etc.)
- [ ] Alerts are configured for critical issues
- [ ] Health check endpoint exists (`GET /health`)
- [ ] Health check endpoint returns meaningful data
- [ ] Disk space monitoring is set up
- [ ] CPU usage monitoring is set up
- [ ] Memory usage monitoring is set up

### Backup & Disaster Recovery
- [ ] Database backups are automated
- [ ] Backups are encrypted
- [ ] Backup retention policy is documented
- [ ] Restore procedure is tested
- [ ] Recovery time objective (RTO) is defined
- [ ] Recovery point objective (RPO) is defined

**Status:** [ ] PASS [ ] FAIL

---

## 7. Deployment Readiness

### Pre-Deployment
- [ ] All secrets are configured in production environment
- [ ] Database is created and migrated in production
- [ ] SSL/TLS certificate is installed
- [ ] Firewall rules are configured
- [ ] Load balancer is configured (if using)
- [ ] Domain name is pointing to correct IP
- [ ] DNS records are updated

### Deployment Process
- [ ] Deployment steps are documented
- [ ] Deployment can be automated (CI/CD)
- [ ] Rollback procedure is tested
- [ ] Deployment doesn't require downtime (or downtime is announced)
- [ ] Deployment logs are saved
- [ ] Version is tracked (git tag for release)

### Post-Deployment
- [ ] Application starts without errors
- [ ] All endpoints are accessible
- [ ] Health check passes
- [ ] Load test is run against production
- [ ] Performance meets expectations
- [ ] Error rate is acceptable
- [ ] Logs are being generated
- [ ] Monitoring is active

**Status:** [ ] PASS [ ] FAIL

---

## 8. Compliance & Legal

### Data Protection
- [ ] GDPR compliance (if applicable)
- [ ] CCPA compliance (if applicable)
- [ ] Privacy policy is in place
- [ ] Terms of service are in place
- [ ] Data retention policy is documented
- [ ] Right to deletion is implemented

### Audit & Compliance
- [ ] Security audit has been completed
- [ ] Audit findings have been addressed
- [ ] Compliance checklist has been completed
- [ ] Code review has been completed
- [ ] Security review has been completed

**Status:** [ ] PASS [ ] FAIL

---

## 9. Final Verification

### Automated Checks
- [ ] Run: `python deployment_checker.py`
- [ ] All checks pass
- [ ] No critical issues
- [ ] No unresolved warnings

### Manual Verification
- [ ] Manually test all user flows in production
- [ ] Verify all data is persisting correctly
- [ ] Verify backups are working
- [ ] Verify monitoring is working
- [ ] Verify alerts are working

### Sign-Off
- [ ] Development team approves deployment
- [ ] QA team approves deployment
- [ ] Operations team approves deployment
- [ ] Product owner approves deployment
- [ ] Security team approves deployment

**Status:** [ ] PASS [ ] FAIL

---

## Deployment Decision

### Final Status

**Total Checklist Items:** 100+

**Items Completed:** _____ / 100+

**Critical Issues:** _____

**High Priority Issues:** _____

**Medium Priority Issues:** _____

**Low Priority Issues:** _____

### Deployment Readiness

```
IF critical_issues == 0 AND all_critical_tests_pass:
    → ✅ SAFE TO DEPLOY
ELSE IF critical_issues < 3 AND documented_mitigation:
    → ⚠️  DEPLOY WITH CAUTION
ELSE:
    → ❌ DO NOT DEPLOY
```

### Sign-Off

- **Prepared by:** __________________ **Date:** __________
- **Reviewed by:** __________________ **Date:** __________
- **Approved by:** __________________ **Date:** __________

### Deployment Details

- **Deployment Date/Time:** __________
- **Environment:** [ ] Staging [ ] Production
- **Version:** __________
- **Notes:** _________________________________________________________________

---

## Post-Deployment

### Immediate (First Hour)
- [ ] Monitor error rates
- [ ] Monitor response times
- [ ] Monitor resource usage
- [ ] Check application logs
- [ ] Verify all endpoints work
- [ ] Run smoke tests

### Short-Term (First Day)
- [ ] Monitor for issues
- [ ] Check user feedback
- [ ] Verify data integrity
- [ ] Confirm backups are working
- [ ] Review metrics

### Follow-Up (First Week)
- [ ] Analyze performance metrics
- [ ] Implement any needed fixes
- [ ] Document lessons learned
- [ ] Update runbooks
- [ ] Schedule post-mortem (if issues found)

---

## Rollback Plan

In case of critical issues:

1. **Immediate Action (< 5 min)**
   - Notify stakeholders
   - Start rollback process
   - Document issue

2. **Rollback (< 15 min)**
   - Revert code to previous version
   - Restore database from backup
   - Run health checks

3. **Verification (< 10 min)**
   - Verify system is stable
   - Confirm data integrity
   - Check monitoring

4. **Communication (< 10 min)**
   - Notify users of incident
   - Provide status updates
   - Schedule postmortem

**Rollback Runbook:** [Link to runbook]

---

## Questions?

- **Deployment Questions:** Contact DevOps team
- **Security Questions:** Contact Security team
- **Technical Questions:** Contact Development team
- **Escalation:** Contact Engineering Manager

**On-Call Contact:** __________________ **Phone:** __________

---

**Important:** This checklist is a living document. Update it based on lessons learned from each deployment.

Last Updated: [DATE]
Version: 1.0
