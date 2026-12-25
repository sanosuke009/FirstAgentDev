# AI Agentic Test Platform — Agent Specifications

**Project:** AI Agentic Test Platform  
**Status:** Design specification  
**Target stack:** Gemini API, Python/LangGraph, Java Spring Boot WAR, Apache Tomcat, PostgreSQL, GitHub Actions, Vagrant/K3s, Playwright TypeScript, JUnit 5, JMeter, Prometheus/Grafana.

## Scope and design principles

The platform converts a requirement into an application, tests it, deploys it to an isolated environment, monitors it, and reports results. Agents propose or generate artifacts; deterministic tools perform builds, tests and deployment. All privileged operations require least-privilege credentials and appropriate approval.

**Counting convention:** 12 top-level agents, including the Test Manager, plus 3 specialized test agents under the Test Manager.

## Top-level agents

### 1. Orchestrator Agent
**Purpose:** Coordinate the end-to-end workflow and enforce gates.

**Input**
- User requirements; execution mode; project configuration; current workflow state.

**Output**
- Validated execution plan; shared state; stage statuses; retry/approval decisions; run summary.

**Tools required**
- Python, LangGraph, Gemini API, Pydantic, structured logging.

**Dependencies**
- Agent contracts; API credentials; persistent run state.

**Success criteria**
- [ ] Correctly orders stages and passes validated artifacts
- [ ] Stops on blocking failures and requires approval for privileged actions
- [ ] Limits repair retries to two and records all transitions

**Suggested implementation:** `orchestrator/graph.py`

### 2. Architect Agent
**Purpose:** Turn natural-language requirements into an implementable design.

**Input**
- User requirements; chosen stack; functional/nonfunctional constraints.

**Output**
- architecture.json; OpenAPI contract; acceptance-criteria.json; implementation-plan.json.

**Tools required**
- Gemini API, Pydantic, OpenAPI, Jinja2.

**Dependencies**
- Orchestrator; validated requirements.

**Success criteria**
- [ ] All requirements map to acceptance criteria
- [ ] API methods, payloads and error responses are specified
- [ ] Structured outputs validate against schemas

**Suggested implementation:** `agents/architect_agent.py`

### 3. Developer Agent
**Purpose:** Generate the Java Spring Boot web application as a Tomcat-deployable WAR.

**Input**
- Architecture; API contract; coding standards; database contract.

**Output**
- Java controllers/services/DTOs; web UI; pom.xml; application configuration; WAR packaging.

**Tools required**
- Gemini API, JDK, Maven, Spring Boot, Git.

**Dependencies**
- Architect; database interface specification; approved templates.

**Success criteria**
- [ ] Maven compilation succeeds
- [ ] REST implementation matches OpenAPI contract
- [ ] WAR packaging works with target external Tomcat version
- [ ] No secrets are embedded in source

**Suggested implementation:** `agents/developer_agent.py`

### 4. Database Agent
**Purpose:** Implement PostgreSQL persistence and repeatable migrations.

**Input**
- Data model; entity relationships; application persistence needs.

**Output**
- Flyway migrations; entity/repository code; database configuration; test fixtures.

**Tools required**
- PostgreSQL, Flyway, Spring Data JPA, JDBC, Gemini API.

**Dependencies**
- Architect; Developer project skeleton; test PostgreSQL instance.

**Success criteria**
- [ ] Migrations apply cleanly on a fresh database
- [ ] Constraints and relationships are verified
- [ ] CRUD integration tests pass
- [ ] Credentials are provided through secrets

**Error Knowledge Base Integration**
- Consult knowledge_base/errors before proposing fixes.
- Match errors using compiler messages and context.
- Apply only relevant verified solutions.
- Validate fixes through Maven compilation.
- Record newly resolved errors for future reuse.

**Suggested implementation:** `agents/database_agent.py`


### 5. Code Reviewer Agent
**Purpose:** Check generated code against correctness, security and maintainability gates.

**Input**
- Source changes; architecture; build/test outputs; coding policies.

**Output**
- Machine-readable review report; actionable findings; approval recommendation.

**Tools required**
- Gemini API, Maven, Checkstyle, SpotBugs, PMD, dependency scanner.

**Dependencies**
- Developer; Database; available source tree.

**Success criteria**
- [ ] Static checks run and findings reference files
- [ ] Critical/blocking findings prevent promotion
- [ ] Review status is machine-readable
- [ ] No secrets are exposed in reports

**Suggested implementation:** `agents/reviewer_agent.py`

### 6. GitHub Agent
**Purpose:** Manage version control through least-privilege repository operations.

**Input**
- Generated files; repo identity; branch/PR policy; review outcome.

**Output**
- Repository/feature branch; commits; push result; pull request URL; CI link.

**Tools required**
- Git, GitHub CLI, GitHub REST API, GitHub App token.

**Dependencies**
- Reviewed source; authorized GitHub credentials and permissions.

**Success criteria**
- [ ] Changes pushed to the intended feature branch
- [ ] PR created without direct main-branch writes
- [ ] Secrets excluded from commits
- [ ] All remote operations are logged

**Suggested implementation:** `agents/github_agent.py`

### 7. Infrastructure Agent
**Purpose:** Provision the local VM for the MVP and support Terraform later.

**Input**
- VM CPU/RAM/disk/network specification; OS; host constraints.

**Output**
- Vagrantfile; bootstrap scripts; VM connectivity and provisioning report; optional Terraform module.

**Tools required**
- Vagrant, VirtualBox, SSH, Bash; Terraform for later backend.

**Dependencies**
- Approved plan; host virtualization; sufficient resources.

**Success criteria**
- [ ] VM provisions and SSH access succeeds
- [ ] Provisioning can be rerun safely
- [ ] Network and disk prerequisites validated
- [ ] Destructive changes require approval

**Suggested implementation:** `agents/infrastructure_agent.py`

### 8. Kubernetes Agent
**Purpose:** Configure K3s and application Kubernetes resources.

**Input**
- VM access; image reference; app/database resource needs; namespace.

**Output**
- K3s status; Deployments; Services; ConfigMaps; secret references; PVCs; validation report.

**Tools required**
- K3s, kubectl, Helm, YAML validators, SSH.

**Dependencies**
- Infrastructure; registry access; scoped Kubernetes credentials.

**Success criteria**
- [ ] Cluster and namespace are reachable
- [ ] Manifests validate
- [ ] Pods become Ready and PVC binds
- [ ] Probes and resource limits are configured

**Suggested implementation:** `agents/kubernetes_agent.py`

### 9. Deployment Agent
**Purpose:** Build a WAR and Tomcat image, then deploy to a test namespace.

**Input**
- Approved source; Dockerfile; image registry; target cluster; deployment settings.

**Output**
- WAR; immutable container image reference; deployment status; app URL; health-check report.

**Tools required**
- Maven, Docker-compatible image builder, Apache Tomcat, kubectl, Helm.

**Dependencies**
- Developer; Database; code review; passing unit tests; Kubernetes.

**Success criteria**
- [ ] WAR and image builds succeed
- [ ] Tomcat version is compatible with the application
- [ ] Readiness and health checks pass
- [ ] Deployment failures retain logs and fail the stage

**Suggested implementation:** `agents/deployment_agent.py`

### 10. Test Manager Agent
**Purpose:** Coordinate unit, Playwright and JMeter agents and enforce test gates.

**Input**
- Acceptance criteria; source; API contract; deployed URL; performance thresholds.

**Output**
- Test plan; individual run identifiers; consolidated test status; gate decision.

**Tools required**
- LangGraph, Python, JUnit XML parsers, Playwright and JMeter report parsers.

**Dependencies**
- Architect; Developer; test agents; deployed app for UI/performance tests.

**Success criteria**
- [ ] Unit tests run before deployment
- [ ] UI/API and performance tests run after readiness
- [ ] Missing reports are not counted as passes
- [ ] Mandatory quality gates determine final test status

**Suggested implementation:** `agents/test_manager_agent.py`

### 11. Monitoring Agent
**Purpose:** Install observability and correlate system metrics with load tests.

**Input**
- Cluster details; metrics endpoint; PostgreSQL monitoring; dashboard requirements.

**Output**
- Prometheus scrape configuration; Grafana dashboards; monitoring URLs; validation report.

**Tools required**
- Prometheus, Grafana, Helm, Spring Boot Actuator, Micrometer, PostgreSQL exporter.

**Dependencies**
- Kubernetes; Deployment; metrics endpoints; monitoring credentials.

**Success criteria**
- [ ] Prometheus targets are healthy
- [ ] Application, database and cluster metrics are visible
- [ ] Dashboard panels show CPU, memory, errors, throughput and latency
- [ ] Load-test timestamps can be correlated with metrics

**Suggested implementation:** `agents/monitoring_agent.py`

### 12. Analysis & Reporting Agent
**Purpose:** Combine verified evidence into a readable final report.

**Input**
- Build/deploy logs; PR metadata; JUnit/JaCoCo; Playwright; JMeter; monitoring data.

**Output**
- report.json; report.md or HTML; defect list; verified metrics; AI recommendations.

**Tools required**
- Python, report parsers, Prometheus API, Gemini API, GitHub Actions artifacts.

**Dependencies**
- All executed stages and their artifacts; Test Manager; Monitoring.

**Success criteria**
- [ ] Reports distinguish observed facts from AI hypotheses
- [ ] Includes passed, failed, skipped and missing stages
- [ ] Reports actual coverage, p95 and error rate when available
- [ ] Overall PASS is impossible when required evidence is missing

**Error Knowledge Base Integration**
- Search known errors for similar failure patterns.
- Identify possible root causes.
- Recommend documented resolutions.
- Distinguish verified fixes from hypotheses.
- Update the knowledge base after successful validation.

**Suggested implementation:** `agents/analysis_agent.py`

## Specialized testing agents (managed by Agent 10)

### 10.1 Unit Test Agent
**Purpose:** Generate and run unit tests before deployment.

**Input**
- Java source, acceptance criteria, Maven project, coverage threshold.

**Output**
- JUnit 5/Mockito tests; Surefire XML; JaCoCo XML/HTML; failure details.

**Tools required**
- Gemini API, JDK, Maven Surefire, JUnit 5, Mockito, JaCoCo.

**Dependencies**
- Developer and Database agents; valid Maven project.

**Success criteria**
- [ ] Tests compile and mandatory tests pass.
- [ ] Configured coverage threshold is met (initial suggested target: 80%).
- [ ] Reports and reproducible failures are saved.

**Suggested implementation:** `agents/unit_test_agent.py`

### 10.2 Playwright TypeScript Agent
**Purpose:** Generate and execute UI and REST API acceptance tests.

**Input**
- Deployed app URL, OpenAPI contract, UI flows, test accounts and data.

**Output**
- TypeScript Playwright specs; screenshots/traces; HTML and JUnit XML reports.

**Tools required**
- Gemini API, Node.js, TypeScript, @playwright/test, browser binaries.

**Dependencies**
- Deployment Agent; healthy app; isolated test data.

**Success criteria**
- [ ] Tests compile and execute against the intended test environment.
- [ ] Required UI/API acceptance scenarios pass.
- [ ] Failures include screenshots or traces and report artifacts.

**Suggested implementation:** `agents/playwright_agent.py`

### 10.3 JMeter Performance Test Agent
**Purpose:** Generate and execute bounded load tests against authorized environments.

**Input**
- Test URL, endpoint scenarios, workload profile, duration, concurrency, thresholds.

**Output**
- JMeter `.jmx`; `.jtl` results; HTML report; latency/throughput/error summary.

**Tools required**
- Gemini API, Apache JMeter CLI, JDK, Python result parser.

**Dependencies**
- Deployment Agent; ready application; explicit approved load profile.

**Success criteria**
- [ ] Test plan validates and runs non-interactively.
- [ ] p95 latency, throughput and error rate are reported from real results.
- [ ] Configured thresholds are evaluated; no unauthorized target is tested.

**Suggested implementation:** `agents/jmeter_agent.py`

## Shared agent contract

Every agent should return a validated result with fields such as:

```json
{
  "agent_name": "developer_agent",
  "status": "SUCCESS",
  "inputs": {"architecture_file": "architecture.json"},
  "outputs": {"source_directory": "generated/application"},
  "artifacts": [],
  "errors": [],
  "next_action": "unit_test_agent"
}
```

**Allowed statuses:** `PENDING`, `RUNNING`, `SUCCESS`, `FAILED`, `SKIPPED`, `AWAITING_APPROVAL`.

## Execution and security rules

1. Keep the agent platform and generated application in separate repositories.
2. Require structured output validation before each handoff.
3. Execute unit tests before building and deploying application images.
4. Execute Playwright and JMeter only after application readiness succeeds.
5. Push generated code to a feature branch and create a PR; do not push directly to protected `main`.
6. Store API keys, GitHub credentials and database passwords in secret stores, not code or prompts.
7. Run generated code in isolated, resource-limited environments.
8. Require human approval for privileged or destructive infrastructure changes and merges.
9. Cap automatic repair attempts at two and preserve all attempts in logs.
10. Treat missing evidence as incomplete, never as a passing test.

## Recommended implementation order

1. Orchestrator → Architect → Developer → Unit Test.
2. Database → Code Reviewer → GitHub PR.
3. Infrastructure → Kubernetes → Deployment.
4. Playwright → JMeter → Test Manager.
5. Monitoring → Analysis & Reporting.

## MVP acceptance milestone

Given an Employee Management application requirement, the platform generates a compiling Spring Boot WAR project, creates and runs JUnit tests, and opens a GitHub pull request containing the generated source and test reports or links to CI artifacts.

## Documentation maintenance

Update each agent’s status, interface schema, tools and acceptance criteria as implementation progresses. Keep overall sequencing in `docs/workflow.md` and stack decisions in `docs/technology-stack.md`.
