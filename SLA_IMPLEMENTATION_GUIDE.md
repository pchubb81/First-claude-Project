# SLA Implementation Guide - Integrating Metric-Level SLAs with Performance Testing Agents

## Overview

This guide shows how to integrate the metric-level SLA framework into the existing performance testing agent system, enabling granular service level agreement monitoring at the metric level per project.

---

## Phase 1: Extend Core Models

### Step 1: Update Data Models

```python
# src/core/models.py - ADDITIONS

from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable

class MetricType(Enum):
    """Types of metrics that can have SLAs."""
    RESPONSE_TIME = "response_time"
    ERROR_RATE = "error_rate"
    THROUGHPUT = "throughput"
    P95_RESPONSE_TIME = "p95_response_time"
    P99_RESPONSE_TIME = "p99_response_time"
    MEMORY_USAGE = "memory_usage"
    CPU_USAGE = "cpu_usage"
    CONNECTION_POOL_UTILIZATION = "connection_pool_utilization"
    CUSTOM = "custom"

class SLASeverity(Enum):
    """Severity levels for SLA violations."""
    WARNING = "warning"
    CRITICAL = "critical"

class SLAConsequence(Enum):
    """Actions to take when SLA is breached."""
    NOTIFY_TEAM = "notify_team"
    ESCALATE_TO_SRE = "escalate_to_sre"
    PAGE_ONCALL = "page_oncall"
    NOTIFY_OPS = "notify_ops"
    AUTO_SCALE = "auto_scale"
    AUTO_ROLLBACK = "auto_rollback"

@dataclass
class MetricSLA:
    """SLA definition for a specific metric."""
    metric_type: MetricType
    metric_name: str
    unit: str

    # Thresholds
    warning_threshold: float
    critical_threshold: float

    # Consequence configuration
    consequence_on_breach: SLAConsequence
    escalation_chain: List[SLAConsequence] = field(default_factory=list)

    # Metadata
    description: str = ""
    last_updated: str = ""

    def is_violated(
        self,
        current_value: float,
        severity_level: str = "critical"
    ) -> bool:
        """Check if metric violates SLA at given severity level."""
        threshold = (
            self.critical_threshold if severity_level == "critical"
            else self.warning_threshold
        )
        return current_value > threshold

    def get_breach_percentage(self, current_value: float) -> float:
        """Calculate how much the metric exceeds the threshold."""
        if current_value <= self.warning_threshold:
            return 0.0
        excess = current_value - self.warning_threshold
        return (excess / self.warning_threshold) * 100


@dataclass
class EndpointSLAConfig:
    """SLA configuration for a specific endpoint."""
    endpoint_path: str
    http_method: str
    metrics: Dict[str, MetricSLA]

    # Metadata
    criticality_level: str  # critical, high, medium, low
    business_impact: str = ""
    owner_team: str = ""
    on_call_service: str = ""


@dataclass
class SLAViolation:
    """Record of an SLA violation during test execution."""
    timestamp: str
    endpoint: str
    metric_name: str
    metric_type: MetricType

    # Values
    current_value: float
    warning_threshold: float
    critical_threshold: float

    # Severity
    severity: SLASeverity
    breach_percentage: float

    # Consequence
    triggered_consequence: SLAConsequence

    # Test context
    load_profile: str
    concurrent_users: int
    test_duration_seconds: int
    test_phase: str  # "ramp_up", "steady_state", "ramp_down"

    # Additional context
    error_description: str = ""
    correlating_metrics: Dict[str, float] = field(default_factory=dict)


@dataclass
class MetricEvaluationResult:
    """Result of evaluating a single metric against its SLA."""
    metric_name: str
    metric_type: MetricType

    # Values
    current_value: float
    warning_threshold: float
    critical_threshold: float

    # Status
    status: str  # "pass", "warning", "critical"
    severity: Optional[SLASeverity] = None
    breach_percentage: float = 0.0

    # Consequence
    triggered_consequence: Optional[SLAConsequence] = None

    # Trend
    trend: Optional[str] = None  # "improving", "degrading", "stable"


@dataclass
class SLAComplianceReport:
    """Comprehensive SLA compliance report for a test run."""
    project_name: str
    test_date: str
    test_profile: str

    # High-level metrics
    total_metrics_evaluated: int
    metrics_passed: int
    metrics_warning: int
    metrics_critical: int

    # Detailed violations
    critical_violations: List[SLAViolation]
    warning_violations: List[SLAViolation]

    # Per-endpoint summary
    endpoint_results: Dict[str, Dict[str, MetricEvaluationResult]]

    # Overall compliance
    sla_compliance_percentage: float

    # Comparisons
    baseline_comparison: Dict[str, float]
    trend_analysis: Dict[str, str]

    # Recommendations
    critical_recommendations: List[str]
    warning_recommendations: List[str]

    # Consequence actions that were triggered
    triggered_consequences: List[SLAConsequence]
```

---

## Phase 2: Create SLA Configuration Manager

### Step 1: SLA Config Loader

```python
# src/core/sla_config.py

import yaml
from typing import Dict, List
from pathlib import Path

class SLAConfigManager:
    """Load and manage SLA configurations from YAML."""

    def __init__(self, config_dir: str = "projects"):
        self.config_dir = Path(config_dir)

    def load_project_config(self, project_name: str) -> Dict:
        """Load project configuration with SLAs."""
        config_file = self.config_dir / project_name / "config.yaml"

        if not config_file.exists():
            raise FileNotFoundError(f"Config not found: {config_file}")

        with open(config_file, 'r') as f:
            return yaml.safe_load(f)

    def load_metric_slas(
        self,
        config: Dict,
        endpoint: Optional[str] = None
    ) -> Dict[str, MetricSLA]:
        """Load metric SLAs from configuration."""

        slas_config = config.get('slas', {})

        if endpoint and endpoint in slas_config.get('endpoints', {}):
            # Use endpoint-specific SLAs
            endpoint_slas = slas_config['endpoints'][endpoint]
            return self._build_metric_slas(endpoint_slas)

        # Fall back to default SLAs
        default_slas = slas_config.get('default', {})
        return self._build_metric_slas(default_slas)

    def load_endpoint_sla_config(
        self,
        config: Dict,
        endpoint: str,
        http_method: str
    ) -> EndpointSLAConfig:
        """Load complete SLA configuration for an endpoint."""

        metric_slas = self.load_metric_slas(config, endpoint)

        endpoint_metadata = (
            config.get('slas', {})
            .get('endpoints', {})
            .get(endpoint, {})
            .get('metadata', {})
        )

        return EndpointSLAConfig(
            endpoint_path=endpoint,
            http_method=http_method,
            metrics=metric_slas,
            criticality_level=endpoint_metadata.get('criticality', 'medium'),
            business_impact=endpoint_metadata.get('business_impact', ''),
            owner_team=endpoint_metadata.get('owner_team', ''),
            on_call_service=endpoint_metadata.get('on_call_service', '')
        )

    def _build_metric_slas(self, slas_dict: Dict) -> Dict[str, MetricSLA]:
        """Convert configuration dict to MetricSLA objects."""

        metric_slas = {}

        for metric_name, metric_config in slas_dict.items():
            if not isinstance(metric_config, dict):
                continue

            metric_slas[metric_name] = MetricSLA(
                metric_type=MetricType(metric_config.get('type', 'custom')),
                metric_name=metric_name,
                unit=metric_config.get('unit', ''),
                warning_threshold=metric_config.get('warning_threshold', float('inf')),
                critical_threshold=metric_config.get('critical_threshold', float('inf')),
                consequence_on_breach=SLAConsequence(
                    metric_config.get('consequence', 'notify_team')
                ),
                escalation_chain=[
                    SLAConsequence(c)
                    for c in metric_config.get('escalation_chain', [])
                ],
                description=metric_config.get('description', ''),
                last_updated=metric_config.get('last_updated', '')
            )

        return metric_slas

    def get_alert_configuration(self, config: Dict) -> Dict:
        """Get alert channel configuration."""
        return config.get('monitoring', {}).get('alert_channels', {})

    def get_consequence_actions(self, config: Dict) -> Dict:
        """Get consequence action configuration."""
        return config.get('monitoring', {}).get('consequences', {})
```

---

## Phase 3: Create SLA Evaluation Agent

### Step 1: SLA Evaluation Agent

```python
# src/agents/sla_evaluation_agent.py

class SLAEvaluationAgent(BasePerformanceAgent):
    """Evaluate metrics against project-specific SLAs."""

    required_config_keys = [
        'test_results',
        'project_config'
    ]

    def __init__(self, agent_name: str, category: str, config: Dict):
        super().__init__(agent_name, category, config)
        self.sla_manager = SLAConfigManager()
        self.evaluator = SLAEvaluator(config)

    def execute(self) -> AgentReport:
        """Evaluate test results against SLAs."""
        start_time = time.time()

        try:
            # Load project configuration
            project_name = self.config['project_name']
            project_config = self.sla_manager.load_project_config(project_name)

            # Get test results
            test_results = self.config['test_results']

            # Evaluate each endpoint
            compliance_report = self.evaluator.evaluate_all(
                test_results,
                project_config
            )

            # Identify chronic issues
            chronic_issues = self._identify_chronic_issues(
                compliance_report,
                project_config
            )

            # Generate recommendations
            recommendations = self._generate_recommendations(
                compliance_report,
                chronic_issues
            )

            execution_time = time.time() - start_time

            return AgentReport(
                agent_name=self.agent_name,
                category=self.category,
                timestamp=datetime.now().isoformat(),
                execution_time=execution_time,
                status="SUCCESS",
                data={
                    'compliance_report': compliance_report,
                    'chronic_issues': chronic_issues,
                    'metrics_evaluated': compliance_report.total_metrics_evaluated,
                    'compliance_percentage': compliance_report.sla_compliance_percentage
                },
                recommendations=recommendations
            )

        except Exception as e:
            self.logger.error(f"SLA evaluation failed: {e}")
            return self._create_error_report(e)

    def _identify_chronic_issues(
        self,
        report: SLAComplianceReport,
        project_config: Dict
    ) -> List[Dict]:
        """Identify metrics that consistently breach SLAs."""

        chronic = []

        # Group violations by endpoint
        violations_by_endpoint = {}
        for violation in (report.critical_violations + report.warning_violations):
            if violation.endpoint not in violations_by_endpoint:
                violations_by_endpoint[violation.endpoint] = []
            violations_by_endpoint[violation.endpoint].append(violation)

        # Identify endpoints with multiple violations
        for endpoint, violations in violations_by_endpoint.items():
            unique_metrics = len(set(v.metric_name for v in violations))

            if unique_metrics > 2:  # More than 2 different metrics violating
                chronic.append({
                    'endpoint': endpoint,
                    'violation_count': len(violations),
                    'affected_metrics': list(set(v.metric_name for v in violations)),
                    'severity': 'high',
                    'likely_root_cause': self._diagnose_root_cause(violations)
                })

        return chronic

    def _diagnose_root_cause(self, violations: List[SLAViolation]) -> str:
        """Diagnose likely root cause of multiple violations."""

        metric_types = [v.metric_type for v in violations]

        # Common patterns
        if MetricType.RESPONSE_TIME in metric_types and \
           MetricType.P95_RESPONSE_TIME in metric_types:
            return "Slow database queries or inadequate indexing"

        elif MetricType.ERROR_RATE in metric_types and \
             MetricType.THROUGHPUT in metric_types:
            return "Service degradation under load - possible resource exhaustion"

        elif MetricType.MEMORY_USAGE in metric_types:
            return "Memory leak or inefficient caching strategy"

        elif MetricType.CPU_USAGE in metric_types:
            return "Inefficient algorithms or missing parallelization"

        else:
            return "Unknown - requires further investigation"

    def _generate_recommendations(
        self,
        report: SLAComplianceReport,
        chronic_issues: List[Dict]
    ) -> List[str]:
        """Generate actionable recommendations."""

        recommendations = []

        # Critical violations recommendations
        for violation in report.critical_violations[:5]:  # Top 5
            recommendations.append(
                f"CRITICAL: {violation.endpoint} - {violation.metric_name} "
                f"exceeded threshold by {violation.breach_percentage:.1f}%. "
                f"Trigger {violation.triggered_consequence.value}"
            )

        # Chronic issues recommendations
        for issue in chronic_issues:
            recommendations.append(
                f"CHRONIC: {issue['endpoint']} consistently violates "
                f"{len(issue['affected_metrics'])} metrics. "
                f"Root cause likely: {issue['likely_root_cause']}"
            )

        return recommendations
```

### Step 2: SLA Evaluator

```python
# src/analysis/sla_evaluator.py

class SLAEvaluator:
    """Core SLA evaluation logic."""

    def __init__(self, config: Dict):
        self.config = config
        self.sla_manager = SLAConfigManager()
        self.logger = logging.getLogger(__name__)

    def evaluate_all(
        self,
        test_results: TestResult,
        project_config: Dict
    ) -> SLAComplianceReport:
        """Evaluate all metrics in test results against SLAs."""

        critical_violations = []
        warning_violations = []
        total_evaluated = 0
        passed_count = 0

        endpoint_results = {}

        # Evaluate each endpoint
        for endpoint, metrics in test_results.endpoints.items():
            endpoint_evaluations = self._evaluate_endpoint(
                endpoint,
                metrics,
                project_config
            )

            endpoint_results[endpoint] = endpoint_evaluations

            # Count results
            for metric_name, evaluation in endpoint_evaluations.items():
                total_evaluated += 1

                if evaluation.status == "pass":
                    passed_count += 1
                elif evaluation.status == "critical":
                    violation = SLAViolation(
                        timestamp=datetime.now().isoformat(),
                        endpoint=endpoint,
                        metric_name=metric_name,
                        metric_type=evaluation.metric_type,
                        current_value=evaluation.current_value,
                        warning_threshold=evaluation.warning_threshold,
                        critical_threshold=evaluation.critical_threshold,
                        severity=SLASeverity.CRITICAL,
                        breach_percentage=evaluation.breach_percentage,
                        triggered_consequence=evaluation.triggered_consequence,
                        load_profile=self.config.get('load_profile', 'unknown'),
                        concurrent_users=test_results.concurrent_users,
                        test_duration_seconds=test_results.duration
                    )
                    critical_violations.append(violation)
                else:  # warning
                    violation = SLAViolation(
                        timestamp=datetime.now().isoformat(),
                        endpoint=endpoint,
                        metric_name=metric_name,
                        metric_type=evaluation.metric_type,
                        current_value=evaluation.current_value,
                        warning_threshold=evaluation.warning_threshold,
                        critical_threshold=evaluation.critical_threshold,
                        severity=SLASeverity.WARNING,
                        breach_percentage=evaluation.breach_percentage,
                        triggered_consequence=evaluation.triggered_consequence,
                        load_profile=self.config.get('load_profile', 'unknown'),
                        concurrent_users=test_results.concurrent_users,
                        test_duration_seconds=test_results.duration
                    )
                    warning_violations.append(violation)

        # Calculate compliance percentage
        compliance_pct = (passed_count / total_evaluated * 100) if total_evaluated > 0 else 100

        # Build report
        report = SLAComplianceReport(
            project_name=project_config['project']['name'],
            test_date=datetime.now().isoformat(),
            test_profile=self.config.get('load_profile', 'unknown'),
            total_metrics_evaluated=total_evaluated,
            metrics_passed=passed_count,
            metrics_warning=len(warning_violations),
            metrics_critical=len(critical_violations),
            critical_violations=critical_violations,
            warning_violations=warning_violations,
            endpoint_results=endpoint_results,
            sla_compliance_percentage=compliance_pct,
            baseline_comparison={},
            trend_analysis={},
            critical_recommendations=[],
            warning_recommendations=[],
            triggered_consequences=list(set(
                v.triggered_consequence for v in (critical_violations + warning_violations)
            ))
        )

        return report

    def _evaluate_endpoint(
        self,
        endpoint: str,
        metrics: EndpointMetrics,
        project_config: Dict
    ) -> Dict[str, MetricEvaluationResult]:
        """Evaluate all metrics for an endpoint."""

        # Load SLA configuration for this endpoint
        endpoint_sla_config = self.sla_manager.load_endpoint_sla_config(
            project_config,
            endpoint,
            metrics.method
        )

        evaluations = {}

        # Evaluate each metric
        for metric_name, sla in endpoint_sla_config.metrics.items():
            metric_value = getattr(metrics, metric_name, None)

            if metric_value is None:
                continue

            evaluation = self._evaluate_metric(metric_value, sla, metric_name)
            evaluations[metric_name] = evaluation

        return evaluations

    def _evaluate_metric(
        self,
        current_value: float,
        sla: MetricSLA,
        metric_name: str
    ) -> MetricEvaluationResult:
        """Evaluate a single metric against its SLA."""

        evaluation = MetricEvaluationResult(
            metric_name=metric_name,
            metric_type=sla.metric_type,
            current_value=current_value,
            warning_threshold=sla.warning_threshold,
            critical_threshold=sla.critical_threshold
        )

        # Check critical threshold first
        if current_value > sla.critical_threshold:
            evaluation.status = 'critical'
            evaluation.severity = SLASeverity.CRITICAL
            evaluation.triggered_consequence = sla.consequence_on_breach
            evaluation.breach_percentage = sla.get_breach_percentage(current_value)

        # Check warning threshold
        elif current_value > sla.warning_threshold:
            evaluation.status = 'warning'
            evaluation.severity = SLASeverity.WARNING
            evaluation.triggered_consequence = sla.consequence_on_breach
            evaluation.breach_percentage = sla.get_breach_percentage(current_value)

        # Within SLA
        else:
            evaluation.status = 'pass'
            evaluation.severity = None
            evaluation.triggered_consequence = None

        return evaluation
```

---

## Phase 4: Consequence Executor

### Step 1: Consequence Automation

```python
# src/monitoring/consequence_executor.py

class ConsequenceExecutor:
    """Execute actions when SLA consequences are triggered."""

    def __init__(self, config: Dict):
        self.config = config
        self.alert_manager = AlertManager(config)
        self.logger = logging.getLogger(__name__)

    def execute_consequences(self, violations: List[SLAViolation]):
        """Execute consequence actions for all violations."""

        executed_consequences = set()

        for violation in violations:
            consequence = violation.triggered_consequence

            if consequence in executed_consequences:
                continue  # Already executed once

            self._execute_consequence(violation)
            executed_consequences.add(consequence)

    def _execute_consequence(self, violation: SLAViolation):
        """Execute single consequence."""

        consequence = violation.triggered_consequence

        self.logger.info(
            f"Executing consequence: {consequence.value} "
            f"for {violation.endpoint} - {violation.metric_name}"
        )

        if consequence == SLAConsequence.NOTIFY_TEAM:
            self._notify_team(violation)

        elif consequence == SLAConsequence.ESCALATE_TO_SRE:
            self._escalate_to_sre(violation)

        elif consequence == SLAConsequence.PAGE_ONCALL:
            self._page_oncall(violation)

        elif consequence == SLAConsequence.NOTIFY_OPS:
            self._notify_ops(violation)

        elif consequence == SLAConsequence.AUTO_SCALE:
            self._trigger_autoscale(violation)

        elif consequence == SLAConsequence.AUTO_ROLLBACK:
            self._trigger_rollback(violation)

    def _notify_team(self, violation: SLAViolation):
        """Send notification to team Slack channel."""
        message = (
            f"⚠️ SLA Warning: {violation.endpoint}\n"
            f"Metric: {violation.metric_name}\n"
            f"Current: {violation.current_value:.2f} {violation.metric_name}\n"
            f"Threshold: {violation.warning_threshold:.2f}\n"
            f"Breach: {violation.breach_percentage:.1f}%"
        )
        self.alert_manager.send_slack_notification(
            channel="#performance-alerts",
            message=message,
            priority="warning"
        )

    def _escalate_to_sre(self, violation: SLAViolation):
        """Create Jira ticket and notify SRE team."""
        # Create Jira ticket
        ticket_data = {
            'project': 'OPS',
            'issue_type': 'Bug',
            'summary': f"SLA Violation: {violation.endpoint} - {violation.metric_name}",
            'description': self._build_violation_description(violation),
            'priority': 'High',
            'assignee': 'sre-team'
        }
        self.alert_manager.create_jira_ticket(ticket_data)

        # Send Slack notification
        self.alert_manager.send_slack_notification(
            channel="#sre-alerts",
            message=f"🚨 SLA Escalation: {violation.endpoint}",
            priority="high"
        )

    def _page_oncall(self, violation: SLAViolation):
        """Trigger PagerDuty incident for on-call engineer."""
        incident_data = {
            'title': f"CRITICAL: {violation.endpoint} SLA Breach",
            'severity': 'critical',
            'service_key': self.config.get('pagerduty_service_key'),
            'description': self._build_violation_description(violation),
            'urgency': 'high'
        }
        self.alert_manager.trigger_pagerduty_incident(incident_data)

        # Also send email
        self.alert_manager.send_email(
            recipients=[self.config.get('oncall_email')],
            subject=f"CRITICAL: {violation.endpoint} SLA Breach",
            body=self._build_violation_description(violation)
        )

    def _notify_ops(self, violation: SLAViolation):
        """Send notification to operations team."""
        self.alert_manager.send_slack_notification(
            channel="#ops-alerts",
            message=f"Operations Alert: {violation.endpoint} - {violation.metric_name}",
            priority="medium"
        )

    def _trigger_autoscale(self, violation: SLAViolation):
        """Trigger automatic scaling in infrastructure."""
        self.logger.info(f"Triggering autoscaling for {violation.endpoint}")
        # Implementation depends on infrastructure platform
        # Could be AWS ASG, Kubernetes HPA, etc.

    def _trigger_rollback(self, violation: SLAViolation):
        """Trigger automatic rollback of recent deployment."""
        self.logger.info(f"Triggering rollback due to {violation.endpoint} SLA breach")
        # Implementation depends on deployment system

    def _build_violation_description(self, violation: SLAViolation) -> str:
        """Build detailed description of violation."""
        return f"""
SLA Violation Report
====================

Endpoint: {violation.endpoint}
Metric: {violation.metric_name}
Severity: {violation.severity.value}

Current Value: {violation.current_value:.2f}
Warning Threshold: {violation.warning_threshold:.2f}
Critical Threshold: {violation.critical_threshold:.2f}
Breach Percentage: {violation.breach_percentage:.1f}%

Test Context:
- Load Profile: {violation.load_profile}
- Concurrent Users: {violation.concurrent_users}
- Test Duration: {violation.test_duration_seconds}s
- Timestamp: {violation.timestamp}

Triggered Consequence: {violation.triggered_consequence.value}
"""
```

---

## Phase 5: Enhanced Orchestrator with SLA Integration

### Step 1: Update Orchestrator

```python
# src/orchestrator.py - UPDATE

class PerformanceTestingOrchestrator:
    """Orchestrator with integrated SLA evaluation."""

    def __init__(self, config_file: str):
        self.config = self._load_config(config_file)
        self.agents = self._initialize_agents()
        self.results = {}

    def _initialize_agents(self) -> Dict:
        """Initialize all agents including SLA evaluation."""
        agents = {
            'planning': TestPlanningAgent(...),
            'execution': LoadExecutionAgent(...),
            'analysis': AnalysisAgent(...),
            'bottleneck': BottleneckAgent(...),
            'sla_evaluation': SLAEvaluationAgent(  # NEW
                'SLA Evaluation',
                'Evaluation',
                self.config
            ),
            'optimization': OptimizationAgent(...),
            'reporter': ReportGeneratorAgent(...),
            'monitoring': MonitoringAgent(...)
        }
        return agents

    def run_complete_cycle(self) -> Dict:
        """Execute complete cycle with SLA evaluation."""

        print("[1/8] Running Test Planning...")
        planning_report = self.agents['planning'].execute()

        print("[2/8] Executing Load Tests...")
        execution_report = self.agents['execution'].execute()

        print("[3/8] Analyzing Results...")
        analysis_report = self.agents['analysis'].execute()

        print("[4/8] Evaluating Against SLAs...")  # NEW
        sla_report = self.agents['sla_evaluation'].execute()
        self.results['sla_evaluation'] = sla_report

        # Execute consequences if needed
        if hasattr(sla_report.data, 'violations'):
            consequence_executor = ConsequenceExecutor(self.config)
            consequence_executor.execute_consequences(
                sla_report.data.violations
            )

        print("[5/8] Detecting Bottlenecks...")
        bottleneck_report = self.agents['bottleneck'].execute()

        print("[6/8] Creating Optimization Roadmap...")
        optimization_report = self.agents['optimization'].execute()

        print("[7/8] Generating Reports...")
        self._generate_all_reports()

        print("[8/8] Configuring Monitoring...")
        self.agents['monitoring'].execute()

        return self._finalize_results()

    def _generate_all_reports(self):
        """Generate reports including SLA-specific report."""
        report_data = self._compile_report_data()

        # Standard reports
        reporters = [
            MarkdownReporter(self.config),
            HTMLReporter(self.config),
            JSONReporter(self.config),
            CSVReporter(self.config)
        ]

        # Add SLA-specific report
        if 'sla_evaluation' in self.results:
            reporters.append(SLAReporter(self.config))

        for reporter in reporters:
            file_path = reporter.generate(report_data)
            print(f"Generated: {file_path}")
```

---

## Phase 6: SLA Report Generators

### Step 1: SLA Markdown Reporter

```python
# src/reporters/sla_markdown_reporter.py

class SLAMarkdownReporter(BaseReporter):
    """Generate SLA-focused Markdown reports."""

    def generate(self, report_data: Dict) -> str:
        """Generate SLA compliance Markdown report."""

        compliance = report_data['compliance_report']

        content = f"""
# SLA Compliance Report
**Project**: {compliance.project_name}
**Date**: {compliance.test_date}
**Profile**: {compliance.test_profile}

## Executive Summary

### Overall Compliance: {compliance.sla_compliance_percentage:.1f}%

```
{'█' * int(compliance.sla_compliance_percentage / 10)}{'░' * (10 - int(compliance.sla_compliance_percentage / 10))} {compliance.sla_compliance_percentage:.0f}%
```

| Category | Count | Status |
|----------|-------|--------|
| Metrics Passed | {compliance.metrics_passed} | ✅ |
| Warnings | {compliance.metrics_warning} | ⚠️ |
| Critical | {compliance.metrics_critical} | 🚨 |

---

## Critical Violations ({len(compliance.critical_violations)})

"""
        for v in compliance.critical_violations:
            content += f"""
### {v.endpoint} - {v.metric_name}

- **Current Value**: {v.current_value:.2f}
- **Critical Threshold**: {v.critical_threshold:.2f}
- **Breach**: {v.breach_percentage:.1f}%
- **Consequence**: `{v.triggered_consequence.value}`

"""

        content += f"""

## Warning Violations ({len(compliance.warning_violations)})

| Endpoint | Metric | Current | Threshold | Breach |
|----------|--------|---------|-----------|--------|
"""

        for v in compliance.warning_violations:
            content += f"| {v.endpoint} | {v.metric_name} | {v.current_value:.2f} | {v.warning_threshold:.2f} | {v.breach_percentage:.1f}% |\n"

        content += f"""

## Per-Endpoint Summary

"""
        for endpoint, results in compliance.endpoint_results.items():
            passed = sum(1 for r in results.values() if r.status == 'pass')
            total = len(results)
            content += f"- **{endpoint}**: {passed}/{total} metrics passed\n"

        return content
```

### Step 2: SLA HTML Reporter

```python
# src/reporters/sla_html_reporter.py

class SLAHTMLReporter(BaseReporter):
    """Generate interactive SLA compliance HTML report."""

    def generate(self, report_data: Dict) -> str:
        """Generate SLA compliance HTML report."""

        compliance = report_data['compliance_report']

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>SLA Compliance Report - {compliance.project_name}</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .metric-card {{ border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 5px; }}
        .critical {{ background-color: #ffcccc; border-left: 4px solid #ff0000; }}
        .warning {{ background-color: #fff3cd; border-left: 4px solid #ffc107; }}
        .pass {{ background-color: #d4edda; border-left: 4px solid #28a745; }}
        h2 {{ color: #333; }}
        .compliance-gauge {{ display: inline-block; }}
    </style>
</head>
<body>
    <h1>SLA Compliance Report</h1>
    <p><strong>Project:</strong> {compliance.project_name}</p>
    <p><strong>Date:</strong> {compliance.test_date}</p>
    <p><strong>Profile:</strong> {compliance.test_profile}</p>

    <div id="compliance-gauge" class="compliance-gauge"></div>
    <div id="violation-pie"></div>
    <div id="endpoints-table"></div>

    <h2>Critical Violations</h2>
"""

        for v in compliance.critical_violations:
            html += f"""
    <div class="metric-card critical">
        <strong>{v.endpoint}</strong> - {v.metric_name}
        <br/>Current: {v.current_value:.2f} | Threshold: {v.critical_threshold:.2f} | Breach: {v.breach_percentage:.1f}%
        <br/>Action: {v.triggered_consequence.value}
    </div>
"""

        html += f"""

    <h2>Warning Violations</h2>
"""

        for v in compliance.warning_violations:
            html += f"""
    <div class="metric-card warning">
        <strong>{v.endpoint}</strong> - {v.metric_name}
        <br/>Current: {v.current_value:.2f} | Threshold: {v.warning_threshold:.2f}
    </div>
"""

        html += f"""

    <script>
        // Compliance gauge
        var gaugeData = [{{
            type: "indicator",
            mode: "gauge+number+delta",
            value: {compliance.sla_compliance_percentage},
            title: {{ text: "SLA Compliance" }},
            gauge: {{ axis: {{ range: [0, 100] }}, bar: {{ color: "darkblue" }} }}
        }}];

        var gaugeLayout = {{ title: "Overall Compliance" }};
        Plotly.newPlot('compliance-gauge', gaugeData, gaugeLayout);

        // Violation pie chart
        var pieData = [{{
            values: [{compliance.metrics_passed}, {compliance.metrics_warning}, {compliance.metrics_critical}],
            labels: ["Passed", "Warnings", "Critical"],
            type: "pie"
        }}];

        Plotly.newPlot('violation-pie', pieData);
    </script>
</body>
</html>
"""

        return html
```

---

## Phase 7: Configuration Examples by Project Type

### Example 1: E-Commerce Platform

```yaml
# projects/ecommerce/config.yaml

project:
  name: "E-Commerce Platform"
  criticality: "critical"
  owner: "Platform Team"

slas:
  default:
    response_time:
      unit: "milliseconds"
      warning_threshold: 300
      critical_threshold: 1000
      consequence: "escalate_to_sre"
    error_rate:
      unit: "percentage"
      warning_threshold: 0.1
      critical_threshold: 1.0
      consequence: "page_oncall"
    p95_response_time:
      unit: "milliseconds"
      warning_threshold: 600
      critical_threshold: 2000
      consequence: "escalate_to_sre"

  endpoints:
    POST /api/v1/checkout/proceed:
      response_time:
        warning_threshold: 200
        critical_threshold: 500
        consequence: "page_oncall"
      error_rate:
        warning_threshold: 0.05
        critical_threshold: 0.5
        consequence: "page_oncall"

load_testing:
  tool: "jmeter"
  profiles:
    normal:
      users: 100
      duration: 1800

monitoring:
  alert_channels:
    critical:
      - type: "pagerduty"
      - type: "slack"
        mention: "@platform-team"
  consequences:
    page_oncall:
      - trigger_pagerduty: true
      - send_slack_message: true
```

### Example 2: Internal Admin Tool

```yaml
# projects/admin_dashboard/config.yaml

project:
  name: "Admin Dashboard"
  criticality: "medium"
  owner: "DevOps Team"

slas:
  default:
    response_time:
      warning_threshold: 2000
      critical_threshold: 5000
      consequence: "notify_team"
    error_rate:
      warning_threshold: 2.0
      critical_threshold: 5.0
      consequence: "notify_team"

load_testing:
  tool: "jmeter"
  profiles:
    normal:
      users: 20
      duration: 600

monitoring:
  alert_channels:
    warning:
      - type: "slack"
        channel: "#devops-alerts"
```

---

## Implementation Checklist

- [ ] Create SLA configuration schema (YAML)
- [ ] Implement metric-level SLA data models
- [ ] Build SLA configuration loader/manager
- [ ] Create SLAEvaluationAgent
- [ ] Implement SLA evaluation algorithm
- [ ] Build consequence executor
- [ ] Create SLA markdown reporter
- [ ] Create SLA HTML reporter
- [ ] Create SLA JSON exporter
- [ ] Integrate SLA evaluation into orchestrator
- [ ] Setup alert channels (Slack, PagerDuty, Jira, Email)
- [ ] Create example project configurations
- [ ] Implement SLA trend analysis
- [ ] Setup historical tracking database
- [ ] Create monitoring integration
- [ ] Document SLA best practices per project type

---

## Usage Example

```bash
# Run complete cycle with SLA evaluation
cd performance_testing_agents

# For E-Commerce project
python -m orchestrator run \
    --config projects/ecommerce/config.yaml \
    --profile stress

# For Admin Dashboard
python -m orchestrator run \
    --config projects/admin_dashboard/config.yaml \
    --profile normal
```

---

**This implementation enables sophisticated, metric-level SLA management integrated directly into the performance testing agent framework, providing granular control and automated consequence execution.**
