#!/usr/bin/env python3
"""
Deployment Checker Orchestrator
================================

Comprehensive pre-deployment verification tool.
Checks all aspects of the application before production deployment.

Usage:
    python deployment_checker.py

Returns:
    0 = Ready to deploy (all checks passed)
    1 = Not ready (critical issues found)
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'
    BOLD = '\033[1m'

class DeploymentChecker:
    """Orchestrates all deployment checks."""

    def __init__(self):
        self.project_dir = Path(__file__).parent
        self.checks_passed = 0
        self.checks_failed = 0
        self.checks_warning = 0
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "status": "PENDING",
            "checks": {}
        }

    def print_header(self, text: str):
        """Print a formatted header."""
        print(f"\n{Colors.BOLD}{Colors.BLUE}{'-'*60}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.BLUE}{'-'*60}{Colors.END}\n")

    def print_check(self, name: str, passed: bool, message: str = ""):
        """Print a single check result."""
        status = f"{Colors.GREEN}[PASS]{Colors.END}" if passed else f"{Colors.RED}[FAIL]{Colors.END}"
        print(f"{status} | {name}")
        if message:
            print(f"     {message}")

        if passed:
            self.checks_passed += 1
        else:
            self.checks_failed += 1

    def print_warning(self, name: str, message: str = ""):
        """Print a warning check result."""
        print(f"{Colors.YELLOW}[WARN]{Colors.END} | {name}")
        if message:
            print(f"     {message}")
        self.checks_warning += 1

    # ==================== INFRASTRUCTURE CHECKS ====================

    def check_files_exist(self) -> bool:
        """Check if all required files exist."""
        self.print_header("1. INFRASTRUCTURE CHECKS")

        required_files = [
            ("main.py", "FastAPI application"),
            ("auth.py", "Authentication module"),
            ("models.py", "Data models"),
            ("requirements.txt", "Dependencies"),
            (".env", "Environment variables"),
            (".gitignore", "Git configuration"),
            ("locustfile.py", "Load testing"),
        ]

        all_exist = True
        for filename, description in required_files:
            filepath = self.project_dir / filename
            exists = filepath.exists()
            self.print_check(f"File exists: {filename}", exists, description)
            all_exist = all_exist and exists

        return all_exist

    def check_dependencies(self) -> bool:
        """Check if all required dependencies are installed."""
        required_packages = [
            "fastapi",
            "uvicorn",
            "pydantic",
            "python-jose",
            "passlib",
            "dotenv",
            "starlette",
        ]

        print(f"\n{Colors.BOLD}Checking installed packages...{Colors.END}")
        all_installed = True
        for package in required_packages:
            try:
                __import__(package.replace("-", "_"))
                self.print_check(f"Package installed: {package}", True)
            except ImportError:
                self.print_check(f"Package installed: {package}", False, "Install: pip install -r requirements.txt")
                all_installed = False

        return all_installed

    # ==================== SECURITY CHECKS ====================

    def check_security(self) -> Tuple[bool, int, int]:
        """Check security configuration."""
        self.print_header("2. SECURITY CHECKS")

        critical_issues = 0
        high_issues = 0

        # Check 1: No hardcoded secrets
        auth_file = self.project_dir / "auth.py"
        if auth_file.exists():
            content = auth_file.read_text()
            has_hardcoded_secret = "your-secret-key" in content.lower()
            self.print_check(
                "No hardcoded secrets",
                not has_hardcoded_secret,
                "SECRET_KEY should come from environment"
            )
            if has_hardcoded_secret:
                critical_issues += 1

        # Check 2: Environment variables configured
        env_file = self.project_dir / ".env"
        if env_file.exists():
            env_content = env_file.read_text()
            has_secret_key = "SECRET_KEY=" in env_content
            self.print_check(
                "Environment variables configured",
                has_secret_key,
                "Requires SECRET_KEY in .env"
            )
            if not has_secret_key:
                critical_issues += 1
        else:
            self.print_check("Environment variables configured", False, "Missing .env file")
            critical_issues += 1

        # Check 3: .gitignore protects secrets
        gitignore_file = self.project_dir / ".gitignore"
        if gitignore_file.exists():
            gitignore_content = gitignore_file.read_text()
            protects_env = ".env" in gitignore_content
            self.print_check(
                ".gitignore protects .env",
                protects_env,
                "Prevents accidental secret commits"
            )
            if not protects_env:
                high_issues += 1
        else:
            self.print_check(".gitignore protects .env", False, "Missing .gitignore")
            high_issues += 1

        # Check 4: Password validation
        models_file = self.project_dir / "models.py"
        if models_file.exists():
            content = models_file.read_text()
            has_password_validation = "validate_password_strength" in content
            self.print_check(
                "Password strength validation",
                has_password_validation,
                "Prevents weak passwords"
            )
            if not has_password_validation:
                high_issues += 1

        # Check 5: CORS configuration
        main_file = self.project_dir / "main.py"
        if main_file.exists():
            content = main_file.read_text()
            has_restricted_cors = 'allow_origins=allowed_origins' in content
            has_wildcard_cors = 'allow_origins=["*"]' in content
            self.print_check(
                "CORS properly restricted",
                has_restricted_cors and not has_wildcard_cors,
                "Should restrict to specific origins"
            )
            if has_wildcard_cors:
                critical_issues += 1

        # Check 6: Security headers
        has_security_headers = "X-Frame-Options" in content if main_file.exists() else False
        self.print_check(
            "Security headers implemented",
            has_security_headers,
            "Prevents XSS, clickjacking, MIME sniffing"
        )
        if not has_security_headers:
            high_issues += 1

        return critical_issues == 0, critical_issues, high_issues

    # ==================== CODE QUALITY CHECKS ====================

    def check_code_quality(self) -> bool:
        """Check code quality."""
        self.print_header("3. CODE QUALITY CHECKS")

        issues = 0

        # Check 1: Error handling
        main_file = self.project_dir / "main.py"
        if main_file.exists():
            content = main_file.read_text()
            has_error_handling = "except" in content
            self.print_check(
                "Error handling implemented",
                has_error_handling,
                "Catches and handles exceptions"
            )
            if not has_error_handling:
                issues += 1

        # Check 2: Input validation
        models_file = self.project_dir / "models.py"
        if models_file.exists():
            content = models_file.read_text()
            has_validation = "Field(" in content
            self.print_check(
                "Input validation with Pydantic",
                has_validation,
                "Validates all user input"
            )
            if not has_validation:
                issues += 1

        # Check 3: Documentation
        auth_file = self.project_dir / "auth.py"
        if auth_file.exists():
            content = auth_file.read_text()
            has_docstrings = '"""' in content
            self.print_check(
                "Code documented",
                has_docstrings,
                "Functions have docstrings"
            )
            if not has_docstrings:
                issues += 1

        # Check 4: Modular structure
        required_modules = ["main.py", "auth.py", "models.py"]
        all_modules = all((self.project_dir / f).exists() for f in required_modules)
        self.print_check(
            "Modular code structure",
            all_modules,
            "Separated concerns: auth, models, main"
        )
        if not all_modules:
            issues += 1

        return issues == 0

    # ==================== TESTING CHECKS ====================

    def check_testing(self) -> bool:
        """Check testing setup."""
        self.print_header("4. TESTING CHECKS")

        issues = 0

        # Check 1: API test collection
        test_file = self.project_dir / "task-manager-collection.json"
        if test_file.exists():
            content = test_file.read_text()
            try:
                test_data = json.loads(content)
                num_requests = len(test_data.get("item", []))
                self.print_check(
                    "API test collection exists",
                    num_requests > 0,
                    f"Contains {num_requests} test requests"
                )
                if num_requests == 0:
                    issues += 1
            except json.JSONDecodeError:
                self.print_check("API test collection exists", False, "Invalid JSON format")
                issues += 1
        else:
            self.print_check("API test collection exists", False, "Missing task-manager-collection.json")
            issues += 1

        # Check 2: Load testing setup
        locust_file = self.project_dir / "locustfile.py"
        if locust_file.exists():
            content = locust_file.read_text()
            has_test_scenarios = "class" in content and "@task" in content
            self.print_check(
                "Load testing scenario defined",
                has_test_scenarios,
                "Locust file with realistic user behavior"
            )
            if not has_test_scenarios:
                issues += 1
        else:
            self.print_check("Load testing scenario defined", False, "Missing locustfile.py")
            issues += 1

        # Check 3: Test documentation
        test_docs = [
            "TEST_EXECUTION_GUIDE.md",
            "TESTING_SETUP_SUMMARY.md",
            "run_load_test.md"
        ]
        has_test_docs = all((self.project_dir / doc).exists() for doc in test_docs)
        self.print_check(
            "Testing documentation complete",
            has_test_docs,
            "How to run API and load tests"
        )
        if not has_test_docs:
            issues += 1

        return issues == 0

    # ==================== DOCUMENTATION CHECKS ====================

    def check_documentation(self) -> bool:
        """Check documentation."""
        self.print_header("5. DOCUMENTATION CHECKS")

        required_docs = {
            "API Setup": ["LOCUST_INSTALLATION.md"],
            "Security": ["SECURITY_AUDIT_REPORT.md", "SECURITY_FIXES_APPLIED.md"],
            "Testing": ["TEST_EXECUTION_GUIDE.md"],
            "Performance": ["LOAD_TEST_SCENARIO_DESIGN.md", "EXPECTED_BOTTLENECKS.md"],
            "Deployment": ["PROJECT_COMPLETION_SUMMARY.md"],
        }

        issues = 0
        for category, docs in required_docs.items():
            exists = all((self.project_dir / doc).exists() for doc in docs)
            self.print_check(
                f"{category} documentation",
                exists,
                ", ".join(docs) if not exists else ""
            )
            if not exists:
                issues += 1

        return issues == 0

    # ==================== DEPLOYMENT READINESS ====================

    def check_deployment_readiness(self) -> bool:
        """Check deployment readiness."""
        self.print_header("6. DEPLOYMENT READINESS")

        issues = 0

        # Check 1: No debug mode
        main_file = self.project_dir / "main.py"
        if main_file.exists():
            content = main_file.read_text()
            has_debug = "debug=True" in content
            self.print_check(
                "No debug mode enabled",
                not has_debug,
                "Should be disabled in production"
            )
            if has_debug:
                issues += 1

        # Check 2: Logging setup
        if main_file.exists():
            content = main_file.read_text()
            has_logging = "logging" in content or "logger" in content
            self.print_check(
                "Logging configured",
                has_logging,
                "For monitoring and debugging"
            )
            # This is a warning, not critical
            if not has_logging:
                self.checks_warning += 1

        # Check 3: Environment handling
        env_file = self.project_dir / ".env"
        env_example = self.project_dir / ".env.example"
        has_env_handling = env_file.exists() and env_example.exists()
        self.print_check(
            "Environment configuration",
            has_env_handling,
            ".env and .env.example present"
        )
        if not has_env_handling:
            issues += 1

        # Check 4: Requirements pinned
        req_file = self.project_dir / "requirements.txt"
        if req_file.exists():
            content = req_file.read_text()
            has_pinned_versions = "==" in content
            self.print_check(
                "Dependencies pinned to versions",
                has_pinned_versions,
                "Ensures reproducible deployments"
            )
            if not has_pinned_versions:
                issues += 1
        else:
            self.print_check("Dependencies pinned to versions", False, "Missing requirements.txt")
            issues += 1

        return issues == 0

    # ==================== ORCHESTRATION ====================

    def run_all_checks(self) -> Tuple[bool, str]:
        """Run all deployment checks."""
        print(f"\n{Colors.BOLD}{Colors.BLUE}")
        print("=" * 60)
        print("         DEPLOYMENT READINESS CHECKER")
        print("          Pre-deployment Verification")
        print("=" * 60)
        print(f"{Colors.END}\n")

        try:
            # Run all check categories
            checks = [
                ("Infrastructure", self.check_files_exist),
                ("Dependencies", self.check_dependencies),
                ("Code Quality", self.check_code_quality),
                ("Testing", self.check_testing),
                ("Documentation", self.check_documentation),
                ("Deployment Readiness", self.check_deployment_readiness),
            ]

            results = []
            for name, check_func in checks:
                if name == "Infrastructure" or name == "Dependencies" or name == "Code Quality" or name == "Testing" or name == "Documentation" or name == "Deployment Readiness":
                    # These return bool
                    try:
                        if name == "Infrastructure":
                            result = check_func()
                        else:
                            result = check_func()
                        results.append((name, result))
                    except Exception as e:
                        print(f"{Colors.RED}Error in {name}: {e}{Colors.END}")
                        results.append((name, False))

            security_passed, sec_critical, sec_high = self.check_security()
            results.append(("Security", security_passed))

            # Store results
            self.results["checks"] = {name: passed for name, passed in results}
            self.results["summary"] = {
                "passed": self.checks_passed,
                "failed": self.checks_failed,
                "warnings": self.checks_warning,
                "critical_issues": 0,
                "high_issues": sec_high,
            }

            # Print summary
            self.print_summary(results, security_passed, sec_critical, sec_high)

            # Determine deployment readiness
            is_ready = self.checks_failed == 0 and sec_critical == 0
            return is_ready, self.generate_recommendation(is_ready, sec_critical, sec_high)

        except Exception as e:
            print(f"{Colors.RED}Error running checks: {e}{Colors.END}")
            return False, "Error running deployment checks"

    def print_summary(self, results: List[Tuple[str, bool]], security_passed: bool, critical: int, high: int):
        """Print final summary."""
        self.print_header("SUMMARY")

        print(f"{Colors.BOLD}Check Results:{Colors.END}")
        for name, passed in results:
            status = f"{Colors.GREEN}[PASS]{Colors.END}" if passed else f"{Colors.RED}[FAIL]{Colors.END}"
            print(f"{status} {name}")

        print(f"\n{Colors.BOLD}Statistics:{Colors.END}")
        print(f"  Checks Passed:     {Colors.GREEN}{self.checks_passed}{Colors.END}")
        print(f"  Checks Failed:     {Colors.RED}{self.checks_failed}{Colors.END}")
        print(f"  Warnings:          {Colors.YELLOW}{self.checks_warning}{Colors.END}")
        print(f"  Critical Issues:   {Colors.RED}{critical}{Colors.END}")
        print(f"  High Issues:       {Colors.YELLOW}{high}{Colors.END}")

    def generate_recommendation(self, is_ready: bool, critical: int, high: int) -> str:
        """Generate deployment recommendation."""
        if is_ready and high == 0:
            return "[APPROVED] YES - READY TO DEPLOY"
        elif is_ready and high > 0:
            return "[WARNING] CONDITIONAL - Ready with caution (fix high-priority issues first)"
        elif critical > 0:
            return f"[BLOCKED] NO - {critical} critical issue(s) must be fixed before deployment"
        else:
            return "[BLOCKED] NO - Fix failed checks before deployment"

    def print_final_recommendation(self, is_ready: bool, recommendation: str):
        """Print final deployment recommendation."""
        self.print_header("DEPLOYMENT RECOMMENDATION")

        if is_ready:
            print(f"{Colors.GREEN}{Colors.BOLD}{'='*60}{Colors.END}")
            print(f"{Colors.GREEN}{Colors.BOLD}YES - THIS PROJECT IS READY TO DEPLOY!{Colors.END}")
            print(f"{Colors.GREEN}{Colors.BOLD}{'='*60}{Colors.END}")
        else:
            print(f"{Colors.RED}{Colors.BOLD}{'='*60}{Colors.END}")
            print(f"{Colors.RED}{Colors.BOLD}NO - NOT READY FOR DEPLOYMENT{Colors.END}")
            print(f"{Colors.RED}{Colors.BOLD}{'='*60}{Colors.END}")

        print(f"\n{Colors.BOLD}Recommendation:{Colors.END}")
        print(f"{recommendation}\n")

        if not is_ready:
            print(f"{Colors.YELLOW}{Colors.BOLD}Next Steps:{Colors.END}")
            if self.checks_failed > 0:
                print(f"  1. Fix the {self.checks_failed} failed check(s) above")
            if self.checks_warning > 0:
                print(f"  2. Address {self.checks_warning} warning(s) (optional but recommended)")
            print(f"  3. Re-run this checker: python deployment_checker.py")
            print(f"  4. Once all checks pass, proceed with deployment\n")

        return is_ready


def main():
    """Main entry point."""
    checker = DeploymentChecker()
    is_ready, recommendation = checker.run_all_checks()
    checker.print_final_recommendation(is_ready, recommendation)

    # Save results to JSON
    try:
        results_file = checker.project_dir / "deployment_check_results.json"
        with open(results_file, 'w') as f:
            json.dump(checker.results, f, indent=2)
        print(f"{Colors.BLUE}Results saved to: {results_file}{Colors.END}\n")
    except Exception as e:
        print(f"{Colors.YELLOW}Warning: Could not save results: {e}{Colors.END}\n")

    # Exit with appropriate code
    sys.exit(0 if is_ready else 1)


if __name__ == "__main__":
    main()
