# AI Agentic Test Platform: Execution Workflow

**Status:** Design specification  
**Scope:** Requirement-to-report delivery of a Java Spring Boot web application with PostgreSQL, external Tomcat, Kubernetes, Playwright TypeScript, JUnit, JMeter, and Grafana.

## 1. Operating principles

- The **Orchestrator** coordinates agent tasks using LangGraph and persists run state.
- AI agents generate designs, code, tests, configuration, and analysis. Deterministic tools perform compilation, execution, deployment, and measurement.
- Each stage returns a structured result: `agent_name`, `status`, `inputs`, `outputs`, `artifacts`, `errors`, `next_action`.
- Valid statuses: `PENDING`, `RUNNING`, `SUCCESS`, `FAILED`, `SKIPPED`, `AWAITING_APPROVAL`.
- Use separate repositories for the agent platform and each generated application.
- Changes are pushed to a feature branch and reviewed through a pull request, not directly merged into `main`.

## 2. Workflow stages and gates

| Stage | Responsible agent | Inputs | Outputs | Exit gate |
|---|---|---|---|---|
| 1. Intake | Orchestrator | Requirement, run mode | Run ID, normalized requirement | Required fields present |
| 2. Design | Architect | Requirement | Architecture, OpenAPI, acceptance criteria | Schema and requirement coverage validation |
| 3. Code | Developer | Architecture and API contract | Spring Boot source, Maven WAR configuration | Compiles |
| 4. Persistence | Database | Data model, source tree | Flyway migrations, JPA mappings, fixtures | Migrations and DB integration verified |
| 5. Review | Code Reviewer | Source, build outputs | Findings, review decision | No blocking findings |
| 6. Unit test | Unit Test Agent, coordinated by Test Manager | Source and criteria | JUnit/Mockito tests, Surefire and JaCoCo reports | Tests pass and configured coverage target met |
| 7. Source control | GitHub | Reviewed code and tests | Feature branch, push, PR URL | PR exists, secrets scan passes |
| 8. Provision | Infrastructure | Approved VM configuration | Vagrant VM, provisioning report | VM reachable, approval for privileged changes |
| 9. Cluster | Kubernetes | VM, cluster configuration | K3s and Kubernetes manifests | Cluster healthy, namespace available |
| 10. Package/deploy | Deployment | Source, image configuration, cluster | WAR, Tomcat image, deployed URL | Deployment Ready and health check passes |
| 11. Functional test | Playwright Agent, coordinated by Test Manager | URL, UI/API contract | TypeScript specs, XML/HTML reports, traces | Mandatory scenarios pass |
| 12. Monitoring | Monitoring | Cluster and app metrics endpoints | Prometheus targets, Grafana dashboards | Required metrics available |
| 13. Performance test | JMeter Agent, coordinated by Test Manager | Approved load profile, test URL | JMX, JTL, HTML report, metrics | Defined p95/error-rate thresholds met |
| 14. Reporting | Analysis & Reporting | All stage evidence | JSON and human-readable final report | No missing mandatory evidence |

**Note:** Monitoring must be active before the JMeter load phase so metrics can be correlated with test timestamps. Provisioning and deployment may be reused across runs instead of repeated for every pull request.

## 3. Execution modes

- **Generate:** stages 1–7; opens a pull request without deploying.
- **Validate:** build, review, unit tests, and report on an existing branch.
- **Deploy and test:** stages 8–14 against an approved test environment.
- **Full pipeline:** stages 1–14 with approval gates.

## 4. Failure handling and recovery

1. **Invalid design:** return to Architect with schema validation errors.
2. **Compilation or migration failure:** return to Developer/Database with concise error evidence.
3. **Unit test failure:** request targeted code/test analysis, then rerun tests; do not silently weaken assertions.
4. **Code review blocker:** stop promotion and include findings in PR.
5. **Infrastructure or deployment failure:** stop downstream UI/load tests; retain logs and Kubernetes events.
6. **Playwright failure:** save screenshot, trace, and failing test metadata; report or propose a targeted fix.
7. **JMeter threshold failure:** mark performance gate failed; report measured p95, throughput, and error rate; do not auto-increase thresholds.
8. **Missing reports:** mark stage incomplete, not successful.

**Repair policy:** At most two automatic repair attempts per failing stage. Each attempt is logged with diff and test results. Escalate unresolved issues for human review.

## 5. Security and approvals

- Require approval before provisioning/modifying privileged infrastructure, running destructive operations, or merging a PR.
- Use least-privilege GitHub and Kubernetes credentials; keep API keys and passwords in secrets, never source code or prompts.
- Run generated code and tests in isolated environments with resource/time limits.
- Run JMeter only against a test system you own or are authorized to test, with a bounded workload profile.
- Keep the production environment outside the initial MVP.

## 6. Artifacts and report contract

Store run artifacts under a run-specific directory or GitHub Actions artifact bundle:

```text
runs/<run-id>/
  architecture.json
  openapi.yaml
  acceptance-criteria.json
  build.log
  review.json
  unit/surefire-reports/
  unit/jacoco.xml
  playwright/results.xml
  playwright/traces/
  jmeter/results.jtl
  jmeter/report/
  deployment/status.json
  monitoring/metrics-summary.json
  final/report.json
  final/report.md
```

A final report must distinguish **observed facts** from **AI-suggested diagnoses**, include links to the PR and deployment, and label each required stage `SUCCESS`, `FAILED`, `SKIPPED`, or `INCOMPLETE`.

## 7. Initial MVP milestone

Given the sample Employee Management requirement, generate a compiling Spring Boot WAR project, generate and run JUnit tests, and open a feature-branch pull request with source code and test artifacts. Add VM, K3s, Tomcat, Playwright, JMeter, and monitoring in later milestones.

## 8. Agent reference

See [`agents.md`](agents.md) for the inputs, outputs, tools, dependencies, and success criteria of all 12 top-level agents and the three specialized testing agents.
