# Performance Testing Agent System - Implementation Guide

## Overview

This guide shows how to implement the performance testing agent system prompt as a reusable framework for multiple projects.

---

## Phase 1: Core Framework Setup

### Step 1: Directory Structure

```
performance_testing_agents/
├── README.md
├── requirements.txt
├── setup.py
│
├── src/
│   ├── __init__.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py              # Configuration management
│   │   ├── models.py              # Data models
│   │   ├── logger.py              # Logging setup
│   │   └── exceptions.py          # Custom exceptions
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base_agent.py          # Abstract base class
│   │   ├── test_planning_agent.py
│   │   ├── load_execution_agent.py
│   │   ├── analysis_agent.py
│   │   ├── bottleneck_agent.py
│   │   ├── optimization_agent.py
│   │   ├── report_generator_agent.py
│   │   └── monitoring_agent.py
│   │
│   ├── executors/
│   │   ├── __init__.py
│   │   ├── base_executor.py
│   │   ├── jmeter_executor.py     # JMeter integration
│   │   ├── loadrunner_executor.py # LoadRunner integration
│   │   └── metric_parser.py       # Unified metric parsing
│   │
│   ├── reporters/
│   │   ├── __init__.py
│   │   ├── base_reporter.py
│   │   ├── markdown_reporter.py
│   │   ├── html_reporter.py
│   │   ├── json_reporter.py
│   │   └── csv_reporter.py
│   │
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── metrics_calculator.py
│   │   ├── bottleneck_detector.py
│   │   ├── trend_analyzer.py
│   │   └── optimizer.py
│   │
│   └── orchestrator.py            # Main orchestrator
│
├── projects/
│   ├── project_template/
│   │   ├── config.yaml
│   │   ├── scenarios.yaml
│   │   ├── baselines.json
│   │   └── README.md
│   │
│   ├── ecommerce_example/
│   ├── microservices_example/
│   └── mobile_backend_example/
│
├── tests/
│   ├── test_agents.py
│   ├── test_executors.py
│   ├── test_reporters.py
│   └── test_analysis.py
│
└── examples/
    ├── basic_load_test.py
    ├── advanced_analysis.py
    └── cross_project_comparison.py
```

### Step 2: Core Dependencies

```txt
# requirements.txt
pyyaml>=6.0              # YAML configuration
pydantic>=1.10           # Data validation
jinja2>=3.0              # Report templating
requests>=2.28           # HTTP utilities
numpy>=1.23              # Statistical calculations
pandas>=1.5              # Data manipulation
matplotlib>=3.5          # Charting
plotly>=5.0              # Interactive plots
click>=8.1               # CLI interface
python-dotenv>=0.21      # Environment management
```

---

## Phase 2: Agent Implementation

### Step 1: Base Agent

```python
# src/agents/base_agent.py
from abc import ABC, abstractmethod
from typing import Dict, Any
from dataclasses import dataclass
from datetime import datetime

@dataclass
class AgentReport:
    """Standard report from any agent."""
    agent_name: str
    category: str
    timestamp: str
    execution_time: float
    status: str  # SUCCESS, FAILED, WARNING
    data: Dict[str, Any]
    recommendations: List[str]

class BasePerformanceAgent(ABC):
    """Abstract base for all performance agents."""

    def __init__(self, agent_name: str, category: str, config: Dict):
        self.agent_name = agent_name
        self.category = category
        self.config = config
        self.logger = self._setup_logger()

    @abstractmethod
    def execute(self) -> AgentReport:
        """Execute agent's tasks."""
        pass

    def validate_config(self) -> bool:
        """Validate required configuration."""
        required_keys = getattr(self, 'required_config_keys', [])
        return all(key in self.config for key in required_keys)

    def _setup_logger(self):
        """Setup logger for this agent."""
        # Implementation
        pass
```

### Step 2: Test Planning Agent

```python
# src/agents/test_planning_agent.py
class TestPlanningAgent(BasePerformanceAgent):
    """Plans load tests based on project analysis."""

    required_config_keys = [
        'project_name',
        'endpoints',
        'target_performance',
        'load_profiles'
    ]

    def execute(self) -> AgentReport:
        """Execute test planning."""
        start_time = time.time()

        try:
            # Analyze project
            analysis = self._analyze_project()

            # Define scenarios
            scenarios = self._create_scenarios(analysis)

            # Calculate load profiles
            load_profiles = self._calculate_profiles()

            # Set targets
            targets = self._set_targets()

            execution_time = time.time() - start_time

            return AgentReport(
                agent_name=self.agent_name,
                category=self.category,
                timestamp=datetime.now().isoformat(),
                execution_time=execution_time,
                status="SUCCESS",
                data={
                    "analysis": analysis,
                    "scenarios": scenarios,
                    "load_profiles": load_profiles,
                    "targets": targets
                },
                recommendations=self._generate_recommendations()
            )

        except Exception as e:
            return self._create_error_report(e)

    def _analyze_project(self) -> Dict:
        """Analyze project endpoints and patterns."""
        return {
            "total_endpoints": len(self.config['endpoints']),
            "endpoints": self.config['endpoints'],
            "estimated_peak_load": self._estimate_peak_load(),
            "user_behaviors": self._analyze_behaviors()
        }

    def _create_scenarios(self, analysis: Dict) -> List[Dict]:
        """Create realistic test scenarios."""
        scenarios = []
        for endpoint in analysis['endpoints']:
            scenarios.append({
                "name": f"Scenario_{endpoint}",
                "endpoint": endpoint,
                "method": self._get_http_method(endpoint),
                "payload": self._generate_payload(endpoint),
                "weight": self._calculate_weight(endpoint)
            })
        return scenarios

    def _calculate_profiles(self) -> Dict:
        """Calculate load profiles from config."""
        profiles = {}
        for name, profile_config in self.config.get('load_profiles', {}).items():
            profiles[name] = {
                "users": profile_config.get('users'),
                "ramp_up_time": profile_config.get('ramp_up_time'),
                "duration": profile_config.get('duration'),
                "spawn_rate": profile_config.get('spawn_rate')
            }
        return profiles
```

### Step 3: Load Execution Agent

```python
# src/agents/load_execution_agent.py
class LoadExecutionAgent(BasePerformanceAgent):
    """Executes load tests using configured tool."""

    required_config_keys = ['load_testing_tool', 'test_endpoint']

    def execute(self) -> AgentReport:
        """Execute load tests."""
        start_time = time.time()

        try:
            # Select executor
            executor = self._get_executor()

            # Create test
            test_file = executor.create_test(
                scenarios=self.config['scenarios'],
                profiles=self.config['load_profiles']
            )

            # Run test
            results_file = executor.execute_test(test_file)

            # Parse results
            results = executor.parse_results(results_file)

            execution_time = time.time() - start_time

            return AgentReport(
                agent_name=self.agent_name,
                category=self.category,
                timestamp=datetime.now().isoformat(),
                execution_time=execution_time,
                status="SUCCESS",
                data={"results": results},
                recommendations=self._generate_recommendations(results)
            )

        except Exception as e:
            return self._create_error_report(e)

    def _get_executor(self):
        """Get appropriate executor for configured tool."""
        tool = self.config['load_testing_tool']

        if tool == 'jmeter':
            return JMeterExecutor(self.config)
        elif tool == 'loadrunner':
            return LoadRunnerExecutor(self.config)
        else:
            raise ValueError(f"Unknown tool: {tool}")
```

---

## Phase 3: Tool Executors

### JMeter Executor

```python
# src/executors/jmeter_executor.py
class JMeterExecutor:
    """Execute tests using Apache JMeter."""

    def __init__(self, config: Dict):
        self.jmeter_home = os.getenv('JMETER_HOME')
        self.config = config
        self.logger = logging.getLogger(__name__)

    def create_test(self, scenarios: List[Dict], profiles: Dict) -> str:
        """Create JMeter test plan."""
        tree = etree.Element('jmeterTestPlan')

        # Build from scenarios and profiles
        self._build_jmx_tree(tree, scenarios, profiles)

        # Save to file
        test_file = f"test_{uuid.uuid4()}.jmx"
        etree.ElementTree(tree).write(test_file)

        return test_file

    def execute_test(self, jmx_file: str) -> str:
        """Execute JMeter test."""
        results_file = f"results_{uuid.uuid4()}.jtl"

        cmd = [
            os.path.join(self.jmeter_home, 'bin', 'jmeter'),
            '-n',
            '-t', jmx_file,
            '-l', results_file,
            '-j', 'jmeter.log'
        ]

        subprocess.run(cmd, check=True)
        return results_file

    def parse_results(self, results_file: str) -> Dict:
        """Parse JMeter results."""
        results = pd.read_csv(results_file)

        return {
            "total_requests": len(results),
            "failed_requests": len(results[results['success'] == 'false']),
            "endpoints": self._parse_endpoints(results),
            "timestamps": results['timeStamp'].to_list()
        }
```

### LoadRunner Executor

```python
# src/executors/loadrunner_executor.py
class LoadRunnerExecutor:
    """Execute tests using OpenText LoadRunner."""

    def __init__(self, config: Dict):
        self.lr_path = config.get('loadrunner_path')
        self.config = config
        self.logger = logging.getLogger(__name__)

    def create_test(self, scenarios: List[Dict], profiles: Dict) -> str:
        """Create LoadRunner scenario."""
        scenario_path = f"scenario_{uuid.uuid4()}"
        os.makedirs(scenario_path, exist_ok=True)

        # Generate LoadRunner script
        self._generate_script(scenario_path, scenarios, profiles)

        return scenario_path

    def execute_test(self, scenario_path: str) -> str:
        """Execute LoadRunner test."""
        results_dir = f"results_{uuid.uuid4()}"

        cmd = [
            self.lr_path,
            'run',
            '-ScenarioPath', scenario_path,
            '-ResultsPath', results_dir
        ]

        subprocess.run(cmd, check=True)
        return results_dir

    def parse_results(self, results_dir: str) -> Dict:
        """Parse LoadRunner results."""
        # Parse LoadRunner result files
        results = self._load_results(results_dir)

        return {
            "total_requests": results.get('TotalRequests', 0),
            "failed_requests": results.get('FailedRequests', 0),
            "endpoints": results.get('EndpointMetrics', {}),
            "resource_usage": results.get('ResourceUsage', {})
        }
```

---

## Phase 4: Analysis & Reporting

### Analysis Agent

```python
# src/agents/analysis_agent.py
class AnalysisAgent(BasePerformanceAgent):
    """Analyze test results and generate metrics."""

    def execute(self) -> AgentReport:
        """Analyze results."""
        results = self.config['test_results']

        # Calculate statistics
        stats = self._calculate_statistics(results)

        # Compare to baselines
        comparison = self._compare_to_baseline(stats)

        # Generate insights
        insights = self._generate_insights(stats, comparison)

        return AgentReport(
            agent_name=self.agent_name,
            category=self.category,
            timestamp=datetime.now().isoformat(),
            execution_time=time.time(),
            status="SUCCESS",
            data={
                "statistics": stats,
                "comparison": comparison,
                "insights": insights
            },
            recommendations=self._generate_recommendations(insights)
        )

    def _calculate_statistics(self, results: Dict) -> Dict:
        """Calculate performance statistics."""
        stats = {}

        for endpoint, metrics in results.get('endpoints', {}).items():
            response_times = metrics.get('response_times', [])

            stats[endpoint] = {
                "avg_response_time": np.mean(response_times),
                "min_response_time": np.min(response_times),
                "max_response_time": np.max(response_times),
                "p50": np.percentile(response_times, 50),
                "p95": np.percentile(response_times, 95),
                "p99": np.percentile(response_times, 99),
                "error_rate": self._calculate_error_rate(metrics),
                "throughput": self._calculate_throughput(metrics)
            }

        return stats
```

### Report Generator

```python
# src/reporters/base_reporter.py
class BaseReporter(ABC):
    """Base class for report generators."""

    def __init__(self, config: Dict):
        self.config = config
        self.template_dir = "templates"

    @abstractmethod
    def generate(self, report_data: Dict) -> str:
        """Generate report and return file path."""
        pass

# src/reporters/markdown_reporter.py
class MarkdownReporter(BaseReporter):
    """Generate Markdown reports."""

    def generate(self, report_data: Dict) -> str:
        """Generate markdown report."""
        template = self._load_template('report.md.jinja2')

        content = template.render(
            project_name=report_data['project_name'],
            test_date=report_data['timestamp'],
            statistics=report_data['statistics'],
            bottlenecks=report_data['bottlenecks'],
            recommendations=report_data['recommendations'],
            optimization_phases=report_data['optimization_phases']
        )

        output_file = f"report_{uuid.uuid4()}.md"
        with open(output_file, 'w') as f:
            f.write(content)

        return output_file

# src/reporters/html_reporter.py
class HTMLReporter(BaseReporter):
    """Generate interactive HTML reports."""

    def generate(self, report_data: Dict) -> str:
        """Generate HTML report with interactive elements."""
        # Similar to MarkdownReporter but generates HTML
        # with charts, tables, and visualizations
        pass
```

---

## Phase 5: Orchestrator

```python
# src/orchestrator.py
class PerformanceTestingOrchestrator:
    """Orchestrates complete performance testing workflow."""

    def __init__(self, config_file: str):
        self.config = self._load_config(config_file)
        self.agents = self._initialize_agents()
        self.results = {}

    def run_complete_cycle(self) -> Dict:
        """Execute complete testing and reporting cycle."""

        # 1. Planning Phase
        print("[1/7] Running Test Planning...")
        planning_report = self.agents['planning'].execute()
        self.results['planning'] = planning_report

        # 2. Execution Phase
        print("[2/7] Executing Load Tests...")
        execution_report = self.agents['execution'].execute()
        self.results['execution'] = execution_report

        # 3. Analysis Phase
        print("[3/7] Analyzing Results...")
        analysis_report = self.agents['analysis'].execute()
        self.results['analysis'] = analysis_report

        # 4. Bottleneck Detection
        print("[4/7] Detecting Bottlenecks...")
        bottleneck_report = self.agents['bottleneck'].execute()
        self.results['bottlenecks'] = bottleneck_report

        # 5. Optimization Planning
        print("[5/7] Creating Optimization Roadmap...")
        optimization_report = self.agents['optimization'].execute()
        self.results['optimization'] = optimization_report

        # 6. Report Generation
        print("[6/7] Generating Reports...")
        self._generate_all_reports()

        # 7. Monitoring Setup
        print("[7/7] Configuring Monitoring...")
        self.agents['monitoring'].execute()

        return self._finalize_results()

    def _initialize_agents(self) -> Dict:
        """Initialize all agents."""
        return {
            'planning': TestPlanningAgent('Test Planning', 'Planning', self.config),
            'execution': LoadExecutionAgent('Load Execution', 'Execution', self.config),
            'analysis': AnalysisAgent('Analysis', 'Analysis', self.config),
            'bottleneck': BottleneckAgent('Bottleneck Detection', 'Detection', self.config),
            'optimization': OptimizationAgent('Optimization', 'Optimization', self.config),
            'reporter': ReportGeneratorAgent('Report Generation', 'Reporting', self.config),
            'monitoring': MonitoringAgent('Monitoring', 'Monitoring', self.config)
        }

    def _generate_all_reports(self):
        """Generate reports in all formats."""
        report_data = self._compile_report_data()

        reporters = [
            MarkdownReporter(self.config),
            HTMLReporter(self.config),
            JSONReporter(self.config),
            CSVReporter(self.config)
        ]

        for reporter in reporters:
            file_path = reporter.generate(report_data)
            print(f"Generated: {file_path}")

    def _compile_report_data(self) -> Dict:
        """Compile all results into reportable format."""
        return {
            'project_name': self.config.get('project_name'),
            'timestamp': datetime.now().isoformat(),
            'statistics': self.results['analysis'].data['statistics'],
            'bottlenecks': self.results['bottlenecks'].data['findings'],
            'optimization_phases': self.results['optimization'].data['phases'],
            'recommendations': self._aggregate_recommendations()
        }
```

---

## Usage Examples

### Example 1: Basic Load Test

```bash
# Run a basic load test for a project
python -m performance_testing_agents run \
    --project ecommerce \
    --config projects/ecommerce/config.yaml \
    --profile normal
```

### Example 2: Compare Multiple Projects

```python
# Compare performance across projects
from orchestrator import PerformanceTestingOrchestrator

projects = ['ecommerce', 'microservices', 'mobile_backend']

for project in projects:
    orch = PerformanceTestingOrchestrator(f'projects/{project}/config.yaml')
    orch.run_complete_cycle()

# Generate comparison report
generate_cross_project_comparison(projects)
```

### Example 3: Regression Testing

```python
# Test for performance regressions
from analysis.trend_analyzer import TrendAnalyzer

analyzer = TrendAnalyzer('projects/ecommerce')
trends = analyzer.analyze_historical_data()

if analyzer.detect_regression(trends):
    print("⚠️ Performance regression detected!")
    recommendations = analyzer.get_recommendations()
```

---

## CLI Interface

```bash
# List available projects
performance-agent list-projects

# Run test cycle
performance-agent run --project ecommerce --profile stress

# Generate report
performance-agent report --project ecommerce --format html,markdown,json

# Compare projects
performance-agent compare --projects ecommerce,microservices

# View trends
performance-agent trends --project ecommerce --days 30

# Configure monitoring
performance-agent setup-monitoring --project ecommerce
```

---

## Integration with CI/CD

```yaml
# .github/workflows/performance-test.yml
name: Performance Testing

on: [push, pull_request]

jobs:
  performance-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2

      - name: Install dependencies
        run: pip install -r performance_testing_agents/requirements.txt

      - name: Run performance tests
        run: |
          python -m performance_testing_agents run \
            --project myapp \
            --config projects/myapp/config.yaml

      - name: Upload report
        uses: actions/upload-artifact@v2
        with:
          name: performance-report
          path: report_*.html

      - name: Check for regressions
        run: |
          python -m performance_testing_agents check-regression \
            --project myapp
```

---

## Key Takeaways

✅ **Reusable Framework**: One codebase, many projects
✅ **Tool Agnostic**: Supports JMeter, LoadRunner, extensible
✅ **Standardized Metrics**: Consistent across projects
✅ **Multi-Format Reports**: HTML, JSON, Markdown, CSV
✅ **CI/CD Ready**: Easy pipeline integration
✅ **Extensible**: Add new agents or tools easily
✅ **Production Monitoring**: Built-in alerting

---

This framework can be deployed as a package and reused across your entire organization for consistent, comprehensive performance testing!
