# Performance Testing & Reporting Agent System Prompt

## Objective

Design a **multi-agent orchestration system** for performance testing and comprehensive reporting that:
- Works across multiple projects
- Supports industry-standard load testing tools (JMeter, OpenText LoadRunner)
- Provides automated test scenario generation
- Generates multi-format reports
- Identifies performance bottlenecks
- Creates optimization recommendations

---

## System Architecture

### Multi-Agent Pattern

```
┌─────────────────────────────────────────────────────────┐
│         PERFORMANCE TESTING ORCHESTRATOR               │
│                                                         │
│  Coordinates all agents and generates recommendations  │
└──────────────────────┬──────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┬───────────┬──────────┐
        │              │              │           │          │
        ▼              ▼              ▼           ▼          ▼
   Test Planning  Load Execution  Analysis   Bottleneck  Report
   Agent          Agent           Agent      Agent       Generator
```

### 7 Specialized Agents

1. **Test Planning Agent**
   - Analyze project architecture
   - Define test scenarios
   - Calculate user load profiles
   - Generate load distribution patterns
   - Create baseline performance expectations

2. **Load Execution Agent**
   - Prepare JMeter/LoadRunner test files
   - Configure load test parameters
   - Execute load tests
   - Monitor execution
   - Collect raw metrics

3. **Analysis Agent**
   - Parse test results
   - Calculate statistics (avg, p95, p99, min, max)
   - Compare against baselines
   - Identify anomalies
   - Generate analysis reports

4. **Bottleneck Detection Agent**
   - Analyze response time patterns
   - Identify slow endpoints
   - Detect resource constraints
   - Correlate errors with load
   - Suggest root causes

5. **Optimization Agent**
   - Create optimization phases
   - Estimate improvement potential
   - Generate roadmap
   - Prioritize improvements
   - Calculate ROI for each phase

6. **Report Generator Agent**
   - Format data for multiple outputs
   - Create Markdown reports
   - Generate JSON exports
   - Build HTML dashboards
   - Create executive summaries

7. **Monitoring & Alert Agent**
   - Set performance thresholds
   - Configure alert conditions
   - Monitor production metrics
   - Compare vs. test results
   - Generate trend reports

---

## Configuration System

### Centralized Config (config.py)

```python
# Load Testing Tools
SUPPORTED_TOOLS = {
    "jmeter": {
        "executor": "ApacheJMeter_core",
        "result_format": "csv",
        "plugins": ["plugins-manager"]
    },
    "loadrunner": {
        "executor": "MicFocus_LoadRunner",
        "result_format": "json",
        "protocols": ["HTTP", "HTTPS", "WebSocket"]
    }
}

# Performance Targets by Operation Type
PERFORMANCE_TARGETS = {
    "read_operations": {
        "avg_response_time": 100,      # ms
        "p95_response_time": 200,      # ms
        "error_rate": 0.5               # %
    },
    "write_operations": {
        "avg_response_time": 500,
        "p95_response_time": 1000,
        "error_rate": 0.1
    },
    "authentication": {
        "avg_response_time": 300,
        "p95_response_time": 500,
        "error_rate": 0.05
    }
}

# Load Profiles
LOAD_PROFILES = {
    "light": {
        "users": 10,
        "ramp_up_time": 60,
        "duration": 300,
        "spawn_rate": 2
    },
    "normal": {
        "users": 100,
        "ramp_up_time": 600,
        "duration": 1800,
        "spawn_rate": 10
    },
    "heavy": {
        "users": 500,
        "ramp_up_time": 1800,
        "duration": 3600,
        "spawn_rate": 10
    },
    "stress": {
        "users": 1000,
        "ramp_up_time": 600,
        "duration": 600,
        "spawn_rate": 100
    }
}

# Bottleneck Severity Thresholds
BOTTLENECK_THRESHOLDS = {
    "CRITICAL": {
        "response_time_increase": 500,      # ms
        "error_rate_increase": 5.0,         # %
        "throughput_decrease": 50           # %
    },
    "HIGH": {
        "response_time_increase": 300,
        "error_rate_increase": 2.0,
        "throughput_decrease": 30
    },
    "MEDIUM": {
        "response_time_increase": 150,
        "error_rate_increase": 1.0,
        "throughput_decrease": 15
    },
    "LOW": {
        "response_time_increase": 50,
        "error_rate_increase": 0.5,
        "throughput_decrease": 5
    }
}
```

### Shared Data Models

```python
# Test Execution Result
TestResult:
  - execution_id: str
  - timestamp: datetime
  - tool: str (jmeter|loadrunner)
  - duration: int (seconds)
  - total_requests: int
  - failed_requests: int
  - endpoints: Dict[str, EndpointMetrics]
  - errors: List[ErrorEntry]
  - resource_usage: ResourceMetrics

# Endpoint Metrics
EndpointMetrics:
  - endpoint: str
  - method: str (GET|POST|PUT|DELETE)
  - requests_count: int
  - avg_response_time: float (ms)
  - min_response_time: float
  - max_response_time: float
  - p50_response_time: float
  - p95_response_time: float
  - p99_response_time: float
  - error_count: int
  - error_rate: float (%)
  - throughput: float (req/s)

# Bottleneck Finding
BottleneckFinding:
  - endpoint: str
  - severity: str (CRITICAL|HIGH|MEDIUM|LOW)
  - finding_type: str (SlowResponse|HighErrorRate|HighMemory|etc)
  - current_value: float
  - threshold_value: float
  - description: str
  - root_cause_hypothesis: str
  - recommended_action: str

# Performance Report
PerformanceReport:
  - project_name: str
  - test_date: datetime
  - baseline_version: str
  - test_results: TestResult
  - bottlenecks: List[BottleneckFinding]
  - optimization_phases: List[OptimizationPhase]
  - pass_rate: float (%)
  - deployment_recommendation: str
```

---

## Agent Implementation Pattern

### Base Agent Class

```python
class BasePerformanceAgent(ABC):
    """Abstract base for all performance testing agents."""

    def __init__(self, agent_name: str, category: str):
        self.agent_name = agent_name
        self.category = category
        self.config = load_config()
        self.report = AgentReport()

    @abstractmethod
    def execute(self) -> AgentReport:
        """Execute agent's specific tasks."""
        pass

    def validate_configuration(self) -> bool:
        """Validate required configuration."""
        pass

    def log_execution(self, message: str, level: str = "INFO"):
        """Log execution details."""
        pass
```

### Specific Agent Example: Test Planning Agent

```python
class TestPlanningAgent(BasePerformanceAgent):
    """Plans load tests based on project characteristics."""

    def execute(self) -> AgentReport:
        # 1. Analyze project
        project_analysis = self._analyze_project()

        # 2. Define user personas
        user_personas = self._define_user_personas()

        # 3. Create test scenarios
        scenarios = self._create_scenarios(user_personas)

        # 4. Calculate load profiles
        load_profiles = self._calculate_load_profiles()

        # 5. Set performance targets
        targets = self._set_performance_targets()

        return self.report

    def _analyze_project(self):
        """Analyze project architecture and requirements."""
        analysis = {
            "endpoints": self._enumerate_endpoints(),
            "traffic_patterns": self._analyze_traffic(),
            "user_sessions": self._analyze_user_behavior(),
            "peak_load_estimates": self._estimate_peak_load()
        }
        return analysis

    def _define_user_personas(self):
        """Create realistic user personas."""
        return [
            {
                "name": "Regular User",
                "percentage": 70,
                "actions": ["list", "create", "update"],
                "think_time": (2, 5)
            },
            {
                "name": "Power User",
                "percentage": 20,
                "actions": ["list", "create", "update", "delete", "search"],
                "think_time": (1, 3)
            },
            {
                "name": "API Consumer",
                "percentage": 10,
                "actions": ["batch_read", "batch_write"],
                "think_time": (0, 1)
            }
        ]
```

---

## Multi-Format Report Generation

### Report Types Generated

```
1. Markdown Report (.md)
   - Executive summary
   - Test scenario details
   - Performance metrics tables
   - Bottleneck analysis
   - Optimization roadmap
   - Recommendations

2. JSON Export (.json)
   - Machine-readable format
   - Full metrics data
   - Historical comparison
   - Programmatic access
   - CI/CD integration

3. HTML Dashboard (.html)
   - Interactive visualization
   - Charts and graphs
   - Real-time metrics
   - Drill-down capabilities
   - Performance trends

4. CSV Export (.csv)
   - Per-endpoint metrics
   - Historical data
   - Excel compatibility
   - Easy trending
```

### Sample Report Structure

```markdown
# Performance Test Report
## Project: [PROJECT_NAME]
## Date: [TIMESTAMP]

### Executive Summary
- Overall Pass Rate: [X%]
- Performance Verdict: [PASS/FAIL/CONDITIONAL]
- Bottlenecks Found: [N]
- Optimization Phases: [N]

### Test Scenario
- Load Profile: 100 concurrent users
- Test Duration: 5 minutes
- Total Requests: [N]
- User Distribution: [details]

### Results by Endpoint
| Endpoint | Avg | P95 | P99 | Errors | Status |
|----------|-----|-----|-----|--------|--------|
| GET /api/data | 45ms | 89ms | 150ms | 0 | ✅ PASS |
| POST /api/data | 120ms | 250ms | 400ms | 2 | ⚠️ SLOW |

### Bottleneck Analysis
1. [CRITICAL] Write Operations - Database bottleneck
   - Solution: Add connection pooling
   - Expected: 3-5x improvement

### Recommendations
[Detailed recommendations and roadmap]
```

---

## Execution Workflow

```
1. INITIALIZATION
   ├─ Load configuration
   ├─ Validate tools (JMeter/LoadRunner)
   └─ Initialize all agents

2. PLANNING PHASE
   └─ Test Planning Agent
       ├─ Analyze project
       ├─ Define scenarios
       ├─ Calculate load profiles
       └─ Set targets

3. TEST PREPARATION PHASE
   └─ Load Execution Agent
       ├─ Create test files
       ├─ Configure parameters
       └─ Validate setup

4. EXECUTION PHASE
   ├─ Run load tests
   ├─ Monitor execution
   └─ Collect metrics

5. ANALYSIS PHASE
   ├─ Analysis Agent
   │   ├─ Parse results
   │   ├─ Calculate statistics
   │   └─ Compare baselines
   ├─ Bottleneck Agent
   │   ├─ Identify issues
   │   └─ Root cause analysis
   └─ Optimization Agent
       ├─ Create phases
       ├─ Estimate improvements
       └─ Generate roadmap

6. REPORTING PHASE
   ├─ Report Generator
   │   ├─ Markdown report
   │   ├─ JSON export
   │   ├─ HTML dashboard
   │   └─ CSV data
   └─ Monitoring Agent
       ├─ Set alerts
       ├─ Configure monitoring
       └─ Compare to production

7. FINALIZATION
   ├─ Generate summary
   ├─ Create recommendations
   └─ Archive results
```

---

## Load Testing Tool Integration

### JMeter Integration

```python
class JMeterExecutor:
    """Execute tests using Apache JMeter."""

    def __init__(self, config: Dict):
        self.jmeter_path = config.get("jmeter_bin")
        self.threads = config.get("threads")
        self.ramp_up = config.get("ramp_up_time")
        self.duration = config.get("duration")

    def create_test_plan(self, scenarios: List[Dict]) -> str:
        """Create JMeter test plan from scenarios."""
        # Generate JMX file
        jmx_content = self._build_jmx(scenarios)
        return self._save_jmx(jmx_content)

    def execute_test(self, jmx_file: str) -> str:
        """Execute JMeter test and return results file."""
        cmd = [
            self.jmeter_path,
            "-n",  # non-GUI mode
            "-t", jmx_file,
            "-l", "results.jtl",
            "-j", "jmeter.log"
        ]
        subprocess.run(cmd)
        return "results.jtl"

    def parse_results(self, results_file: str) -> TestResult:
        """Parse JMeter results into standard format."""
        # Parse CSV/JTL results
        return TestResult(...)
```

### LoadRunner Integration

```python
class LoadRunnerExecutor:
    """Execute tests using OpenText LoadRunner."""

    def __init__(self, config: Dict):
        self.lr_path = config.get("loadrunner_path")
        self.controller = config.get("controller_address")
        self.scenario_name = config.get("scenario")

    def create_scenario(self, scenarios: List[Dict]) -> str:
        """Create LoadRunner scenario."""
        # Generate LoadRunner scenario
        scenario_path = self._build_scenario(scenarios)
        return scenario_path

    def execute_test(self, scenario_path: str) -> str:
        """Execute LoadRunner test."""
        cmd = [
            self.lr_path,
            "run",
            "-ScenarioPath", scenario_path,
            "-ResultsPath", "lr_results"
        ]
        subprocess.run(cmd)
        return "lr_results"

    def parse_results(self, results_dir: str) -> TestResult:
        """Parse LoadRunner results."""
        # Parse LoadRunner results files
        return TestResult(...)
```

---

## Cross-Project Reusability

### Project Configuration Template

```yaml
# config.yaml - Per-Project Configuration
project:
  name: "Project Name"
  type: "API|Web|Mobile|Microservices"
  endpoints: "api/v1/*"

load_testing:
  tool: "jmeter"  # or "loadrunner"
  profiles:
    - name: "light"
      users: 10
      duration: 300
    - name: "normal"
      users: 100
      duration: 1800
    - name: "stress"
      users: 500
      duration: 600

performance_targets:
  read_operations:
    avg: 100ms
    p95: 200ms
  write_operations:
    avg: 500ms
    p95: 1000ms

reporting:
  formats: ["markdown", "json", "html", "csv"]
  include_trends: true
  include_optimization_roadmap: true
```

### Reusable Components

```
agents/
├── base_agent.py              # Reusable across projects
├── config.py                  # Per-project override
├── models.py                  # Reusable data structures
├── orchestrator.py            # Reusable orchestration
│
├── agents/
│   ├── test_planning_agent.py
│   ├── load_execution_agent.py
│   ├── analysis_agent.py
│   ├── bottleneck_detection_agent.py
│   ├── optimization_agent.py
│   ├── report_generator_agent.py
│   └── monitoring_alert_agent.py
│
├── reports/
│   ├── markdown_formatter.py
│   ├── json_exporter.py
│   ├── html_generator.py
│   └── csv_exporter.py
│
└── integrations/
    ├── jmeter_executor.py
    ├── loadrunner_executor.py
    └── metric_parser.py
```

---

## Performance Metrics Standardization

### Standard Metrics Collected

```
Per Endpoint:
- Response Time (avg, min, max, p50, p95, p99)
- Throughput (requests/second)
- Error Rate (%)
- Error Types (timeout, connection, validation, etc)

Per Test Run:
- Total Requests
- Successful Requests
- Failed Requests
- Total Duration
- Concurrent Users at Peak
- Peak RPS

Resource Metrics:
- Server CPU Usage (%)
- Memory Usage (MB)
- Network I/O (Mbps)
- Database Connections
- Cache Hit Rate

Business Metrics:
- Conversion Rate Impact
- User Satisfaction Score
- Cost per Request
```

---

## Bottleneck Detection Algorithm

```python
def detect_bottlenecks(
    test_results: TestResult,
    baselines: Dict[str, float]
) -> List[BottleneckFinding]:
    """Detect performance bottlenecks."""

    bottlenecks = []

    for endpoint, metrics in test_results.endpoints.items():
        baseline = baselines.get(endpoint, {})

        # Check response time degradation
        if metrics.avg_response_time > baseline.get("max_avg", 1000):
            severity = calculate_severity(
                current=metrics.avg_response_time,
                threshold=baseline.get("max_avg")
            )
            bottlenecks.append(BottleneckFinding(
                endpoint=endpoint,
                severity=severity,
                finding_type="SlowResponse",
                description=f"Avg response time {metrics.avg_response_time}ms"
            ))

        # Check error rate increase
        if metrics.error_rate > baseline.get("max_error_rate", 1):
            bottlenecks.append(BottleneckFinding(
                endpoint=endpoint,
                severity="HIGH",
                finding_type="HighErrorRate"
            ))

        # Check throughput degradation
        if metrics.throughput < baseline.get("min_throughput"):
            bottlenecks.append(BottleneckFinding(
                endpoint=endpoint,
                severity="MEDIUM",
                finding_type="LowThroughput"
            ))

    return sorted(bottlenecks, key=lambda x: SEVERITY_RANK[x.severity])
```

---

## Optimization Phase Generation

```python
def create_optimization_roadmap(
    bottlenecks: List[BottleneckFinding]
) -> List[OptimizationPhase]:
    """Create optimization roadmap."""

    phases = []
    current_improvements = 0

    # Phase 1: Critical issues
    critical = [b for b in bottlenecks if b.severity == "CRITICAL"]
    if critical:
        phases.append(OptimizationPhase(
            number=1,
            title="Fix Critical Issues",
            issues=critical,
            estimated_improvement="30-50%",
            effort="High",
            expected_duration="1-2 weeks"
        ))
        current_improvements += 40

    # Phase 2: High issues
    high = [b for b in bottlenecks if b.severity == "HIGH"]
    if high:
        phases.append(OptimizationPhase(
            number=2,
            title="Address High Priority Items",
            issues=high,
            estimated_improvement="20-30%",
            effort="Medium",
            expected_duration="1 week"
        ))
        current_improvements += 25

    # Continue for MEDIUM and LOW...

    return phases
```

---

## Orchestrator Execution

```python
class PerformanceTestingOrchestrator:
    """Orchestrates performance testing workflow."""

    def __init__(self, config_file: str):
        self.config = load_config(config_file)
        self.agents = self._initialize_agents()
        self.report = PerformanceReport()

    def run_complete_test_cycle(self) -> PerformanceReport:
        """Execute complete performance testing cycle."""

        # 1. Planning
        planning_report = self.agents["planning"].execute()
        scenarios = planning_report.scenarios
        load_profiles = planning_report.load_profiles

        # 2. Preparation
        prep_report = self.agents["execution"].prepare_tests(scenarios)
        test_files = prep_report.test_files

        # 3. Execution
        exec_report = self.agents["execution"].execute_tests(test_files)
        results = exec_report.results

        # 4. Analysis
        analysis_report = self.agents["analysis"].analyze(results)

        # 5. Bottleneck Detection
        bottleneck_report = self.agents["bottleneck"].detect(results)
        bottlenecks = bottleneck_report.findings

        # 6. Optimization Planning
        opt_report = self.agents["optimization"].create_roadmap(bottlenecks)
        optimization_phases = opt_report.phases

        # 7. Report Generation
        for format in ["markdown", "json", "html", "csv"]:
            self.agents["report_gen"].generate(format, {
                "results": results,
                "analysis": analysis_report,
                "bottlenecks": bottlenecks,
                "optimization": optimization_phases
            })

        # 8. Monitoring Setup
        self.agents["monitoring"].setup_alerts(bottlenecks)

        return self.report
```

---

## Usage Across Projects

### Project 1: E-commerce Platform

```bash
python orchestrator.py --config ecommerce/config.yaml
# Generates: performance_report_ecommerce.html
```

### Project 2: Microservices API

```bash
python orchestrator.py --config microservices/config.yaml
# Generates: performance_report_microservices.html
```

### Project 3: Mobile Backend

```bash
python orchestrator.py --config mobile/config.yaml
# Generates: performance_report_mobile.html
```

---

## Key Benefits

✅ **Reusable Across Projects**
- Generic agent architecture
- Project-specific configurations
- Standardized metrics and reporting

✅ **Tool Agnostic**
- JMeter or LoadRunner
- Easy to add new tools
- Consistent result parsing

✅ **Comprehensive Reporting**
- Multiple output formats
- Interactive dashboards
- Executive summaries

✅ **Actionable Insights**
- Bottleneck identification
- Root cause analysis
- Optimization roadmap

✅ **Historical Tracking**
- Baseline comparisons
- Performance trends
- Regression detection

✅ **Production Integration**
- Monitoring integration
- Alert configuration
- CI/CD ready

---

## Implementation Checklist

- [ ] Design BasePerformanceAgent abstract class
- [ ] Create 7 specialized agents
- [ ] Build configuration system
- [ ] Implement data models
- [ ] Create JMeter executor
- [ ] Create LoadRunner executor
- [ ] Build report generators (MD, JSON, HTML, CSV)
- [ ] Implement orchestrator
- [ ] Create bottleneck detection algorithm
- [ ] Build optimization roadmap generator
- [ ] Setup monitoring/alert agent
- [ ] Create project templates
- [ ] Document per-project usage
- [ ] Create example projects
- [ ] Setup CI/CD integration

---

**This system can be deployed across any project requiring performance testing and comprehensive reporting with industry-standard tools.**
