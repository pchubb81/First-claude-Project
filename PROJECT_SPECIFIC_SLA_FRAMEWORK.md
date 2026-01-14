# Performance Testing Framework - Project-Specific SLA Configuration

## Objective

Enhance the performance testing agent system to support:
- **Project-specific customization** - Each project has its own requirements and thresholds
- **Metric-level SLAs** - Service Level Agreements defined at the individual metric level
- **SLA violation tracking** - Automatic detection and reporting of SLA breaches
- **Flexible thresholds** - Different severity levels (Critical, High, Medium, Low) with different consequences

---

## SLA Framework Architecture

### Multi-Layer SLA Model

```
Organization Level (Global)
    ├── Default SLA templates
    ├── Global performance standards
    └── Organizational constraints
            │
            ├── Project Level
            │   ├── Project-specific configuration
            │   ├── Custom SLA definitions
            │   └── Project constraints
            │       │
            │       ├── Endpoint Level
            │       │   ├── Endpoint-specific SLAs
            │       │   ├── Operation-type SLAs
            │       │   └── User-persona SLAs
            │       │       │
            │       │       └── Metric Level (GRANULAR)
            │           ├── Response Time SLA
            │           ├── Error Rate SLA
            │           ├── Throughput SLA
            │           ├── Memory Usage SLA
            │           ├── CPU Usage SLA
            │           ├── P95 Percentile SLA
            │           ├── P99 Percentile SLA
            │           └── Custom Metric SLA
```

---

## Project Configuration with Metric-Level SLAs

### Project Configuration Structure (YAML)

```yaml
# projects/ecommerce_platform/config.yaml
project:
  name: "E-Commerce Platform"
  type: "Web API + Mobile Backend"
  environment: "production"
  critical_for_business: true

  # Project metadata
  metadata:
    owner: "Platform Team"
    slack_channel: "#ecommerce-alerts"
    on_call_escalation: "platform-oncall@company.com"
    max_allowed_downtime_hours: 4
    max_allowed_degradation_hours: 8

# METRIC-LEVEL SLA DEFINITIONS
slas:
  # Global SLA for all endpoints (can be overridden per endpoint)
  default:
    response_time:
      unit: "milliseconds"
      warning_threshold: 500
      critical_threshold: 1000
      consequence: "notify_team"

    error_rate:
      unit: "percentage"
      warning_threshold: 0.5
      critical_threshold: 2.0
      consequence: "escalate_to_sre"

    throughput:
      unit: "requests_per_second"
      warning_threshold: 80  # min acceptable throughput
      critical_threshold: 50
      consequence: "page_oncall"

    p95_response_time:
      unit: "milliseconds"
      warning_threshold: 800
      critical_threshold: 2000
      consequence: "notify_team"

    p99_response_time:
      unit: "milliseconds"
      warning_threshold: 1500
      critical_threshold: 5000
      consequence: "escalate_to_sre"

    memory_usage:
      unit: "megabytes"
      warning_threshold: 500
      critical_threshold: 1000
      consequence: "notify_ops"

    cpu_usage:
      unit: "percentage"
      warning_threshold: 70
      critical_threshold: 90
      consequence: "notify_ops"

    connection_pool_utilization:
      unit: "percentage"
      warning_threshold: 75
      critical_threshold: 90
      consequence: "escalate_to_sre"

  # Endpoint-specific SLA overrides
  endpoints:

    # Critical endpoint - stricter requirements
    GET /api/v1/checkout/proceed:
      response_time:
        warning_threshold: 200
        critical_threshold: 500
        consequence: "page_oncall"  # Page on-call engineer
      error_rate:
        warning_threshold: 0.1
        critical_threshold: 0.5
        consequence: "page_oncall"
      p95_response_time:
        warning_threshold: 400
        critical_threshold: 1000
        consequence: "page_oncall"

    # High-traffic endpoint - focus on throughput
    GET /api/v1/products/search:
      response_time:
        warning_threshold: 300
        critical_threshold: 1000
        consequence: "notify_team"
      throughput:
        warning_threshold: 100  # Must handle 100 RPS
        critical_threshold: 50
        consequence: "escalate_to_sre"
      error_rate:
        warning_threshold: 0.1
        critical_threshold: 1.0
        consequence: "notify_team"

    # Background job endpoint - relaxed requirements
    POST /api/v1/reports/generate:
      response_time:
        warning_threshold: 5000
        critical_threshold: 30000
        consequence: "notify_team"
      error_rate:
        warning_threshold: 2.0
        critical_threshold: 5.0
        consequence: "notify_team"

  # Operation-type specific SLAs
  operation_types:
    read_operations:
      response_time:
        warning_threshold: 300
        critical_threshold: 800
        consequence: "notify_team"
      error_rate:
        warning_threshold: 0.1
        critical_threshold: 1.0
        consequence: "notify_team"

    write_operations:
      response_time:
        warning_threshold: 500
        critical_threshold: 2000
        consequence: "notify_team"
      error_rate:
        warning_threshold: 0.05
        critical_threshold: 0.5
        consequence: "escalate_to_sre"

    authentication:
      response_time:
        warning_threshold: 200
        critical_threshold: 1000
        consequence: "page_oncall"
      error_rate:
        warning_threshold: 0.01
        critical_threshold: 0.1
        consequence: "page_oncall"

  # User persona specific SLAs
  user_personas:
    regular_user:
      response_time:
        warning_threshold: 500
        critical_threshold: 2000
      error_rate:
        warning_threshold: 0.5
        critical_threshold: 2.0

    power_user:
      response_time:
        warning_threshold: 300
        critical_threshold: 1000
      error_rate:
        warning_threshold: 0.1
        critical_threshold: 1.0

    api_consumer:
      response_time:
        warning_threshold: 200
        critical_threshold: 500
      error_rate:
        warning_threshold: 0.01
        critical_threshold: 0.5

# Load Testing Configuration
load_testing:
  tool: "jmeter"
  profiles:
    light:
      users: 10
      ramp_up_time: 60
      duration: 300

    normal:
      users: 100
      ramp_up_time: 600
      duration: 1800

    stress:
      users: 500
      ramp_up_time: 1800
      duration: 3600

    extreme:
      users: 1000
      ramp_up_time: 600
      duration: 600

# Test Scenarios
test_scenarios:
  - name: "Normal Business Hours"
    user_distribution:
      regular_user: 70
      power_user: 20
      api_consumer: 10
    profile: "normal"

  - name: "Peak Hours (Black Friday)"
    user_distribution:
      regular_user: 60
      power_user: 30
      api_consumer: 10
    profile: "stress"

  - name: "API Heavy Usage"
    user_distribution:
      regular_user: 10
      power_user: 10
      api_consumer: 80
    profile: "normal"

# SLA Monitoring & Alerting
monitoring:
  sla_evaluation_interval: 60  # seconds
  alert_channels:
    warning:
      - type: "slack"
        channel: "#ecommerce-alerts"
        mention: ""
      - type: "datadog"
        tag: "ecommerce:warning"

    critical:
      - type: "slack"
        channel: "#ecommerce-critical"
        mention: "@platform-team"
      - type: "pagerduty"
        service: "ecommerce-platform"
      - type: "email"
        recipients: ["platform-oncall@company.com"]

  # Consequence actions
  consequences:
    notify_team:
      - send_slack_message: true
      - send_email: false
      - create_jira_ticket: false

    escalate_to_sre:
      - send_slack_message: true
      - send_email: true
      - create_jira_ticket: true
      - jira_priority: "HIGH"

    page_oncall:
      - send_slack_message: true
      - send_email: true
      - trigger_pagerduty: true
      - pagerduty_urgency: "high"

    notify_ops:
      - send_slack_message: true
      - slack_channel: "#ops-alerts"
      - send_email: true

# Historical Baselines
baselines:
  version: "1.0"
  last_updated: "2024-01-15"
  data_points:
    GET /api/v1/products/list:
      avg_response_time: 150
      p95_response_time: 250
      p99_response_time: 400
      error_rate: 0.1
      throughput: 200
    POST /api/v1/checkout/proceed:
      avg_response_time: 300
      p95_response_time: 500
      p99_response_time: 1000
      error_rate: 0.05
      throughput: 50

# Reporting Configuration
reporting:
  formats:
    - markdown
    - json
    - html
    - csv

  sla_report_includes:
    - sla_compliance_percentage
    - metric_level_violations
    - endpoint_level_violations
    - operation_type_violations
    - trend_analysis
    - breach_timeline
    - recommendations_for_improvement

  visualization:
    - sla_compliance_gauge
    - metric_violation_heatmap
    - endpoint_performance_comparison
    - historical_trend_charts
    - breach_severity_distribution
```

---

## Metric-Level SLA Data Model

```python
# src/core/models.py

from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum

class SLASeverity(Enum):
    """SLA severity levels."""
    WARNING = "warning"
    CRITICAL = "critical"

class SLAConsequence(Enum):
    """Possible consequences of SLA breaches."""
    NOTIFY_TEAM = "notify_team"
    ESCALATE_TO_SRE = "escalate_to_sre"
    PAGE_ONCALL = "page_oncall"
    NOTIFY_OPS = "notify_ops"

@dataclass
class MetricSLA:
    """SLA definition for a specific metric."""
    metric_name: str  # e.g., "response_time", "error_rate"
    unit: str  # e.g., "milliseconds", "percentage"

    # Thresholds
    warning_threshold: float
    critical_threshold: float

    # Consequence
    consequence_on_breach: SLAConsequence

    # Additional metadata
    description: str = ""
    improvement_potential: Optional[str] = None

@dataclass
class EndpointSLA:
    """SLA collection for a specific endpoint."""
    endpoint_path: str
    http_method: str

    # Metric-specific SLAs
    metrics: Dict[str, MetricSLA]

    # Metadata
    criticality_level: str  # critical, high, medium, low
    business_impact: Optional[str] = None

@dataclass
class SLAViolation:
    """Record of an SLA violation."""
    timestamp: str
    endpoint: str
    metric_name: str
    current_value: float
    warning_threshold: float
    critical_threshold: float
    severity: SLASeverity
    consequence: SLAConsequence

    # Additional context
    load_profile: str
    user_count: int
    test_duration: int

@dataclass
class SLAComplianceReport:
    """Report on SLA compliance."""
    project_name: str
    test_date: str

    # Compliance metrics
    total_metrics_tested: int
    metrics_passed: int
    metrics_warning: int
    metrics_critical: int

    # Per-endpoint details
    endpoint_violations: Dict[str, List[SLAViolation]]

    # Overall compliance percentage
    sla_compliance_percentage: float

    # Recommendations
    recommendations: List[str]

    # Severity breakdown
    critical_violations: List[SLAViolation]
    warning_violations: List[SLAViolation]

@dataclass
class SLAEvaluationResult:
    """Result of evaluating a metric against its SLA."""
    metric_name: str
    current_value: float
    warning_threshold: float
    critical_threshold: float

    # Status
    status: str  # "pass", "warning", "critical"
    severity: Optional[SLASeverity] = None
    breach_percentage: float = 0.0  # How much over threshold

    # Consequence
    triggered_consequence: Optional[SLAConsequence] = None
```

---

## SLA Evaluation Algorithm

```python
# src/analysis/sla_evaluator.py

class SLAEvaluator:
    """Evaluates metrics against project-specific SLAs."""

    def __init__(self, project_config: Dict):
        self.config = project_config
        self.slas = self._load_slas()
        self.violations = []

    def evaluate_test_results(
        self,
        test_results: TestResult
    ) -> SLAComplianceReport:
        """Evaluate all metrics against SLAs."""

        compliance_data = {
            'metrics_passed': 0,
            'metrics_warning': 0,
            'metrics_critical': 0,
            'violations': []
        }

        # Evaluate each endpoint
        for endpoint, metrics in test_results.endpoints.items():
            endpoint_violations = self._evaluate_endpoint(endpoint, metrics)

            for violation in endpoint_violations:
                if violation.severity == SLASeverity.WARNING:
                    compliance_data['metrics_warning'] += 1
                elif violation.severity == SLASeverity.CRITICAL:
                    compliance_data['metrics_critical'] += 1

                compliance_data['violations'].append(violation)

            if not endpoint_violations:
                compliance_data['metrics_passed'] += 1

        # Generate report
        report = self._generate_compliance_report(compliance_data)
        return report

    def _evaluate_endpoint(
        self,
        endpoint: str,
        metrics: EndpointMetrics
    ) -> List[SLAViolation]:
        """Evaluate all metrics for a single endpoint."""

        violations = []

        # Get endpoint-specific SLAs (or fall back to defaults)
        endpoint_sla = self._get_endpoint_sla(endpoint)

        # Check each metric
        for metric_name, sla_def in endpoint_sla.metrics.items():
            metric_value = getattr(metrics, metric_name, None)

            if metric_value is None:
                continue

            evaluation = self._evaluate_metric(
                metric_name,
                metric_value,
                sla_def
            )

            if evaluation.status != 'pass':
                violation = SLAViolation(
                    timestamp=datetime.now().isoformat(),
                    endpoint=endpoint,
                    metric_name=metric_name,
                    current_value=metric_value,
                    warning_threshold=sla_def.warning_threshold,
                    critical_threshold=sla_def.critical_threshold,
                    severity=evaluation.severity,
                    consequence=evaluation.triggered_consequence,
                    load_profile=self.config.get('current_profile', 'unknown'),
                    user_count=self.config.get('current_users', 0),
                    test_duration=self.config.get('test_duration', 0)
                )
                violations.append(violation)

        return violations

    def _evaluate_metric(
        self,
        metric_name: str,
        current_value: float,
        sla: MetricSLA
    ) -> SLAEvaluationResult:
        """Evaluate a single metric against its SLA."""

        result = SLAEvaluationResult(
            metric_name=metric_name,
            current_value=current_value,
            warning_threshold=sla.warning_threshold,
            critical_threshold=sla.critical_threshold
        )

        # Check critical threshold first
        if current_value > sla.critical_threshold:
            result.status = 'critical'
            result.severity = SLASeverity.CRITICAL
            result.triggered_consequence = sla.consequence_on_breach
            result.breach_percentage = (
                (current_value - sla.critical_threshold) /
                sla.critical_threshold * 100
            )

        # Check warning threshold
        elif current_value > sla.warning_threshold:
            result.status = 'warning'
            result.severity = SLASeverity.WARNING
            result.triggered_consequence = sla.consequence_on_breach
            result.breach_percentage = (
                (current_value - sla.warning_threshold) /
                sla.warning_threshold * 100
            )

        # Within SLA
        else:
            result.status = 'pass'

        return result

    def _get_endpoint_sla(self, endpoint: str) -> EndpointSLA:
        """Get SLA for endpoint (endpoint-specific or default)."""

        # First check for endpoint-specific SLA
        endpoint_slas = self.config.get('slas', {}).get('endpoints', {})

        if endpoint in endpoint_slas:
            return self._build_endpoint_sla(
                endpoint,
                endpoint_slas[endpoint]
            )

        # Fall back to default SLA
        default_sla = self.config.get('slas', {}).get('default', {})
        return self._build_endpoint_sla(endpoint, default_sla)

    def _build_endpoint_sla(
        self,
        endpoint: str,
        sla_config: Dict
    ) -> EndpointSLA:
        """Build EndpointSLA from configuration."""

        metrics = {}

        for metric_name, metric_config in sla_config.items():
            metrics[metric_name] = MetricSLA(
                metric_name=metric_name,
                unit=metric_config.get('unit', ''),
                warning_threshold=metric_config.get('warning_threshold', float('inf')),
                critical_threshold=metric_config.get('critical_threshold', float('inf')),
                consequence_on_breach=SLAConsequence(
                    metric_config.get('consequence', 'notify_team')
                ),
                description=metric_config.get('description', '')
            )

        return EndpointSLA(
            endpoint_path=endpoint,
            http_method=endpoint.split()[0] if ' ' in endpoint else 'GET',
            metrics=metrics,
            criticality_level=sla_config.get('criticality', 'medium')
        )
```

---

## SLA Violation Reporting

### SLA Compliance Report Generation

```python
# src/reporters/sla_reporter.py

class SLAReporter:
    """Generate SLA-focused reports."""

    def generate_sla_markdown_report(
        self,
        compliance_report: SLAComplianceReport
    ) -> str:
        """Generate Markdown SLA compliance report."""

        content = f"""
# SLA Compliance Report
**Project**: {compliance_report.project_name}
**Date**: {compliance_report.test_date}

## Executive Summary

- **Overall Compliance**: {compliance_report.sla_compliance_percentage:.1f}%
- **Metrics Passed**: {compliance_report.metrics_passed}/{compliance_report.total_metrics_tested}
- **Warning Violations**: {len(compliance_report.warning_violations)}
- **Critical Violations**: {len(compliance_report.critical_violations)}

### Compliance Gauge
```
{self._build_compliance_gauge(compliance_report.sla_compliance_percentage)}
```

## Violation Summary

### Critical Violations ({len(compliance_report.critical_violations)})

| Endpoint | Metric | Current | Threshold | Breach % | Consequence |
|----------|--------|---------|-----------|----------|-------------|
"""

        for violation in compliance_report.critical_violations:
            content += f"""| {violation.endpoint} | {violation.metric_name} | {violation.current_value:.2f} | {violation.critical_threshold:.2f} | {(violation.current_value / violation.critical_threshold - 1) * 100:.1f}% | {violation.consequence.value} |
"""

        content += f"""

### Warning Violations ({len(compliance_report.warning_violations)})

| Endpoint | Metric | Current | Threshold | Breach % |
|----------|--------|---------|-----------|----------|
"""

        for violation in compliance_report.warning_violations:
            content += f"""| {violation.endpoint} | {violation.metric_name} | {violation.current_value:.2f} | {violation.warning_threshold:.2f} | {(violation.current_value / violation.warning_threshold - 1) * 100:.1f}% |
"""

        content += f"""

## Per-Endpoint Compliance

| Endpoint | Violations | Status |
|----------|-----------|--------|
"""

        for endpoint, violations in compliance_report.endpoint_violations.items():
            status = "[PASS]" if not violations else "[FAIL]"
            content += f"| {endpoint} | {len(violations)} | {status} |\n"

        content += f"""

## Recommendations

"""
        for rec in compliance_report.recommendations:
            content += f"- {rec}\n"

        return content

    def generate_sla_html_report(
        self,
        compliance_report: SLAComplianceReport
    ) -> str:
        """Generate interactive HTML SLA report."""

        html = f"""
        <html>
            <head>
                <title>SLA Compliance Report - {compliance_report.project_name}</title>
                <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            </head>
            <body>
                <h1>SLA Compliance Report</h1>
                <div id="compliance-gauge"></div>
                <div id="violation-chart"></div>
                <div id="endpoint-table"></div>

                <script>
                    // Compliance gauge
                    var gaugeData = {{
                        value: {compliance_report.sla_compliance_percentage},
                        type: "indicator",
                        mode: "gauge+number+delta",
                        gauge: {{min: 0, max: 100, axis: {{range: [0, 100]}}}}
                    }};
                    Plotly.newPlot('compliance-gauge', [gaugeData]);

                    // Violation breakdown
                    var violationData = {{
                        values: [
                            {compliance_report.metrics_passed},
                            {len(compliance_report.warning_violations)},
                            {len(compliance_report.critical_violations)}
                        ],
                        labels: ["Passed", "Warnings", "Critical"],
                        type: "pie"
                    }};
                    Plotly.newPlot('violation-chart', [violationData]);
                </script>
            </body>
        </html>
        """

        return html
```

---

## Project-Specific Configuration Examples

### Example 1: E-Commerce Platform (Stricter SLAs)

```yaml
project:
  name: "E-Commerce Platform"
  criticality: "critical"

slas:
  default:
    response_time:
      warning_threshold: 300
      critical_threshold: 1000
      consequence: "escalate_to_sre"
    error_rate:
      warning_threshold: 0.1
      critical_threshold: 1.0
      consequence: "page_oncall"
    p95_response_time:
      warning_threshold: 600
      critical_threshold: 2000
      consequence: "escalate_to_sre"
```

### Example 2: Internal Admin Tool (Relaxed SLAs)

```yaml
project:
  name: "Admin Dashboard"
  criticality: "medium"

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
```

### Example 3: High-Frequency API (Throughput-Focused)

```yaml
project:
  name: "Analytics API"
  criticality: "high"

slas:
  default:
    throughput:
      warning_threshold: 500  # RPS
      critical_threshold: 200  # RPS
      consequence: "escalate_to_sre"
    response_time:
      warning_threshold: 100
      critical_threshold: 500
      consequence: "escalate_to_sre"
    error_rate:
      warning_threshold: 0.5
      critical_threshold: 2.0
      consequence: "notify_team"
```

---

## Metric-Level SLA Matrix

### Response Time SLA

```
Metric: response_time (milliseconds)
├── Criticality Levels:
│   ├── Critical Endpoints: warn @ 200ms, fail @ 500ms
│   ├── High-Traffic Endpoints: warn @ 300ms, fail @ 1000ms
│   └── Background Jobs: warn @ 5000ms, fail @ 30000ms
├── Consequences:
│   ├── Warning → notify_team, create_metric
│   └── Critical → page_oncall, auto_rollback
└── Recovery Actions:
    ├── Enable connection pooling
    ├── Add caching layer
    ├── Optimize database queries
    └── Scale horizontally
```

### Error Rate SLA

```
Metric: error_rate (percentage)
├── Criticality Levels:
│   ├── Authentication: warn @ 0.01%, fail @ 0.1%
│   ├── Payment: warn @ 0.05%, fail @ 0.5%
│   └── General API: warn @ 0.5%, fail @ 2.0%
├── Consequences:
│   ├── Warning → notify_team, create_ticket
│   └── Critical → page_oncall, scale_up
└── Recovery Actions:
    ├── Review error logs
    ├── Scale application
    ├── Check downstream services
    └── Increase retry logic
```

### Throughput SLA

```
Metric: throughput (requests/second)
├── Criticality Levels:
│   ├── Peak Traffic Endpoints: min 100 RPS
│   ├── Standard Endpoints: min 50 RPS
│   └── Internal Endpoints: min 10 RPS
├── Consequences:
│   ├── Warning → notify_ops, monitor_closely
│   └── Critical → page_oncall, add_capacity
└── Recovery Actions:
    ├── Add load balancers
    ├── Scale database
    ├── Enable caching
    └── Optimize algorithms
```

---

## SLA Monitoring in Production

```python
# src/monitoring/sla_monitor.py

class ProductionSLAMonitor:
    """Monitor SLAs in production environment."""

    def __init__(self, project_config: Dict):
        self.config = project_config
        self.sla_evaluator = SLAEvaluator(project_config)
        self.alert_manager = AlertManager(project_config)

    def continuous_sla_check(self):
        """Run continuous SLA monitoring."""

        check_interval = self.config.get(
            'monitoring', {}
        ).get('sla_evaluation_interval', 60)

        while True:
            try:
                # Collect current metrics
                metrics = self._collect_metrics()

                # Evaluate against SLAs
                violations = self.sla_evaluator.evaluate_metrics(metrics)

                # Trigger alerts for violations
                for violation in violations:
                    self.alert_manager.trigger_alert(violation)

                # Log compliance
                self._log_compliance_data(violations)

            except Exception as e:
                self.logger.error(f"SLA check failed: {e}")

            time.sleep(check_interval)

    def _trigger_consequences(self, violation: SLAViolation):
        """Execute consequence actions for SLA breach."""

        consequence = violation.consequence

        if consequence == SLAConsequence.NOTIFY_TEAM:
            self._send_slack_notification(violation)

        elif consequence == SLAConsequence.ESCALATE_TO_SRE:
            self._create_jira_ticket(violation)
            self._send_slack_notification(violation)

        elif consequence == SLAConsequence.PAGE_ONCALL:
            self._trigger_pagerduty(violation)
            self._send_email_alert(violation)

        elif consequence == SLAConsequence.NOTIFY_OPS:
            self._send_ops_notification(violation)
```

---

## SLA Compliance Metrics

```python
# Key SLA Metrics to Track

class SLAMetrics:
    """Calculate SLA compliance metrics."""

    @staticmethod
    def calculate_compliance_percentage(
        total_metrics: int,
        passed_metrics: int
    ) -> float:
        """Overall SLA compliance percentage."""
        return (passed_metrics / total_metrics) * 100 if total_metrics > 0 else 0

    @staticmethod
    def calculate_violation_severity_score(
        violations: List[SLAViolation]
    ) -> float:
        """Score based on violation severity and count."""
        score = 0
        for violation in violations:
            if violation.severity == SLASeverity.CRITICAL:
                score += 10
            else:  # WARNING
                score += 5
        return score

    @staticmethod
    def calculate_mean_time_to_sla_recovery(
        violation_timeline: List[SLAViolation]
    ) -> float:
        """Average time to recover from SLA breach."""
        # Implementation depends on availability of recovery timestamps
        pass

    @staticmethod
    def identify_chronic_violations(
        historical_data: Dict
    ) -> List[Dict]:
        """Identify metrics that consistently breach SLAs."""
        chronic = []
        for endpoint, violations in historical_data.items():
            if len(violations) > threshold:
                chronic.append({
                    'endpoint': endpoint,
                    'violation_count': len(violations),
                    'last_violation': violations[-1]
                })
        return chronic
```

---

## Implementation Checklist

- [ ] Create project configuration schema (YAML)
- [ ] Implement MetricSLA, EndpointSLA data models
- [ ] Build SLAEvaluator class
- [ ] Create SLA violation detection algorithm
- [ ] Implement SLA consequence executor
- [ ] Build SLA compliance report generator
- [ ] Create metric-level monitoring
- [ ] Setup alert channels (Slack, PagerDuty, Jira)
- [ ] Implement trend analysis for chronic violations
- [ ] Create SLA dashboard visualization
- [ ] Setup SLA historical tracking
- [ ] Add SLA forecasting based on trends
- [ ] Create per-project example configurations
- [ ] Document SLA best practices by project type

---

## Key Benefits of Metric-Level SLAs

✅ **Granular Control** - Define expectations at the metric level
✅ **Project-Specific** - Different projects, different SLAs
✅ **Flexible Consequences** - Different actions for different violation severities
✅ **Automatic Escalation** - SLAs trigger appropriate consequences
✅ **Historical Tracking** - Monitor SLA compliance over time
✅ **Chronic Issue Detection** - Identify persistent problems
✅ **Business Aligned** - SLAs match business criticality
✅ **Production Ready** - Monitor and alert in real-time

---

**This framework enables sophisticated, multi-layer SLA management at the metric level, allowing organizations to define and enforce service quality standards specific to each project's requirements and business criticality.**
