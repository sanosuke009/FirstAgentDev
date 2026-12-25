# AI Agentic Test Platform: Technical Architecture

**Status:** Proposed architecture, not yet implemented  
**Project:** `ai-agentic-test-platform`  
**Reference documents:** [Agent specifications](agents.md), [Execution workflow](workflow.md), [Sample requirements](sample-requirement.md), [Technology stack](technology-stack.md)

## 1. Vision and scope

Accept a plain-English web application requirement and coordinate specialized AI agents to design and generate a Java Spring Boot application, store it in GitHub, test it, deploy a WAR to Apache Tomcat in Kubernetes, measure performance, and publish evidence-backed results.

The MVP is local and non-production. It uses a Vagrant-managed Linux VM running K3s, PostgreSQL, Tomcat, Prometheus, and Grafana. Terraform support is a later optional infrastructure backend.

### Design principles

1. **Separate reasoning from execution:** Gemini proposes structured outputs; deterministic tools build, test, and deploy.
2. **Least privilege:** Restrict GitHub, cluster, VM, and database permissions by role and run.
3. **Evidence over claims:** Every success status must link to actual build, test, or monitoring evidence.
4. **Reproducibility:** Version generated files, dependencies, image digests, and test inputs.
5. **Human gates:** Require review for merges, privileged changes, destructive operations, and unapproved load tests.
6. **Incremental delivery:** Prove requirement-to-code-to-unit-test-to-PR before adding Kubernetes and monitoring.

## 2. Logical system architecture

The logical components are:

- **User / requirement input:** Supplies requirements, execution mode, test thresholds, and approvals.
- **Orchestration service:** Python + LangGraph coordinates state, dependencies, retries, and human checkpoints.
- **LLM gateway:** Gemini Developer API is the primary reasoning provider; the model and API key are configured externally. A personal Gemini subscription does not itself guarantee API quota.
- **Specialized agents:** 12 top-level agents, including Test Manager, plus three test agents for JUnit, Playwright TypeScript, and JMeter. See `agents.md`.
- **Execution adapters:** Restricted local/CI tools for Maven, Git, GitHub API, Vagrant, SSH, kubectl, Docker-compatible image builds, Playwright, and JMeter.
- **Artifact store:** GitHub repository and CI artifacts for source, plans, reports, logs, and build outputs.
- **Runtime environment:** Linux VM, K3s cluster, Tomcat application, PostgreSQL, and observability stack.

### High-level data flow

1. User submits a requirement and run mode.
2. Orchestrator validates input and asks Architect for structured design and acceptance criteria.
3. Developer and Database agents produce application source and migrations.
4. Code Reviewer and Unit Test Agent validate source; deterministic build/test tools enforce gates.
5. GitHub Agent pushes a feature branch and opens a pull request.
6. After approval, Infrastructure and Kubernetes agents prepare the test environment.
7. Deployment Agent packages a WAR, builds the Tomcat container image, and deploys it.
8. Playwright Agent tests UI and REST APIs; Monitoring Agent ensures metrics collection.
9. JMeter Agent executes a bounded approved workload; Analysis Agent combines evidence into reports.

## 3. Agent architecture and communication

### Responsibilities

| Group | Agents | Responsibility |
|---|---|---|
| Control | Orchestrator | Routing, state, retries, approval gates |
| Design/build | Architect, Developer, Database, Code Reviewer | Specifications, source, migrations, quality review |
| Delivery | GitHub, Infrastructure, Kubernetes, Deployment | Repository, VM, cluster, WAR/image deployment |
| Quality | Test Manager + Unit Test, Playwright, JMeter | Generate tests, run tools, enforce quality gates |
| Observability | Monitoring | Prometheus collection and Grafana dashboards |
| Reporting | Analysis & Reporting | Consolidated evidence and failure analysis |

### Shared run state

A persisted LangGraph state should carry at least:

```json
{
  "run_id": "example-run-001",
  "requirement_path": "docs/sample-requirement.md",
  "mode": "generate",
  "stage": "unit_test",
  "artifacts": {"architecture": "runs/example-run-001/architecture.json"},
  "stage_results": {},
  "repair_attempts": {},
  "approvals": {},
  "errors": []
}
```

Each agent returns validated `agent_name`, `status`, `inputs`, `outputs`, `artifacts`, `errors`, and `next_action` fields. State references artifact paths rather than embedding large logs or sensitive contents. Invalid outputs fail validation and do not advance the graph.

### Agent safety boundaries

- LLM text is **untrusted input**, including generated shell commands and configuration.
- Tool adapters enforce explicit allowed operations, paths, namespaces, and execution timeouts.
- Generated code runs only in an isolated test environment.
- Maximum two automatic repair attempts per failing stage; preserve diffs and rerun evidence.

## 4. Repository architecture

Use two repositories to keep the automation platform separate from generated application code.

### Platform repository

```text
ai-agentic-test-platform/
  agents/
  orchestrator/
  llm/
  prompts/
  workflows/
  templates/
  scripts/
  config/
  docs/
    agents.md
    architecture.md
    technology-stack.md
    workflow.md
    sample-requirement.md
  .github/workflows/
  requirements.txt
  README.md
```

### Generated application repository

```text
generated-employee-app/
  src/main/java/
  src/main/resources/
  src/main/webapp/
  src/test/java/
  database/migrations/
  playwright/tests/
  performance/
  infrastructure/vagrant/
  infrastructure/kubernetes/
  monitoring/
  Dockerfile
  pom.xml
  .github/workflows/ci-cd.yml
```

**Repository policy:** Create feature branches, commit generated source and tests, and open pull requests. Do not commit API keys, database passwords, kubeconfig, VM private keys, or generated secrets.

## 5. Application and data architecture

### Application

- **Backend:** Java Spring Boot REST controllers, services, DTOs, validation, exception handling, and Spring Data JPA repositories.
- **Packaging:** Maven WAR suitable for the chosen external Tomcat/Jakarta Servlet version; confirm version compatibility before implementation.
- **Frontend:** Lightweight browser UI for employee CRUD operations, served with the application in the MVP.
- **API contract:** OpenAPI definition generated by Architect and verified against implementation.
- **Health and metrics:** Spring Boot Actuator endpoints with appropriately restricted exposure; Micrometer metrics for Prometheus.

### PostgreSQL

- Use versioned Flyway migrations and a persistent volume in the test cluster.
- Keep DB configuration outside the image and inject credentials via Kubernetes secrets or another secure secret store.
- Use synthetic test records; reset or isolate test data between runs.
- Prefer a disposable PostgreSQL instance for database integration tests.

## 6. Infrastructure and Kubernetes architecture

### Local MVP topology

| Layer | Components | Purpose |
|---|---|---|
| Host | Developer laptop/desktop | Runs Vagrant and local control tooling |
| VM | Vagrant + supported virtualization provider + Linux | Isolated test host |
| Cluster | Single-node K3s | Kubernetes API and workload scheduling |
| App namespace | Tomcat application Deployment and Service | Hosts Spring Boot WAR |
| Data namespace or app namespace | PostgreSQL StatefulSet/PVC/Service | Persistent test database |
| Monitoring namespace | Prometheus, Grafana, exporters | Application and cluster metrics |

Kubernetes resource manifests should define namespaces, Deployments/StatefulSets, Services, ConfigMaps, secret references, PersistentVolumeClaims, resource requests/limits, and readiness/liveness probes. Prefer cluster-internal Services for database and monitoring backends. Expose only the application endpoint needed by approved tests.

**Terraform:** Treat as a future alternative provisioning implementation, not a second simultaneous VM manager for the MVP.

## 7. Build, CI/CD, and deployment architecture

Separate AI generation from deterministic CI verification:

### Workflow A: Generate and propose

- Manual requirement input (`workflow_dispatch` or a controlled CLI).
- Generate architecture, code, migrations, and tests.
- Validate generated outputs, compile, run unit tests, and review changes.
- Push to a feature branch and create a pull request.

### Workflow B: Validate, deploy, test, report

- Trigger on pull request or approved manual deployment.
- Check out pinned revision; build WAR; run JUnit/JaCoCo and static checks.
- Build and tag a Tomcat image using the commit SHA; retain immutable digest.
- Deploy only after approvals and readiness checks to a dedicated test namespace.
- Run Playwright, activate/verify monitoring, then execute JMeter against an authorized test endpoint.
- Upload JUnit XML, JaCoCo, Playwright HTML/traces, JMeter JTL/HTML, deployment logs, and consolidated report.

**Runner placement:** A GitHub-hosted runner may not reach a private Vagrant VM. For local K3s deployment, use a carefully secured self-hosted runner with network access, or run deployment commands from an explicitly authorized local controller. Do not expose the Kubernetes API publicly just to make CI work.

## 8. Testing architecture

| Agent | Tool | When | Required evidence |
|---|---|---|---|
| Unit Test | JUnit 5, Mockito, JaCoCo | Before deployment | Surefire XML, coverage XML/HTML |
| Playwright | Playwright Test + TypeScript | After deployment readiness | JUnit XML, HTML, traces/screenshots |
| Performance | Apache JMeter CLI | After readiness and monitoring verification | `.jmx`, `.jtl`, HTML, p95, throughput, errors |

Test Manager translates acceptance criteria into test obligations and applies quality gates. The sample application's initial proposed coverage target is 80%; JMeter load profile and p95/error thresholds must be explicitly approved and are not measurements.

## 9. Monitoring architecture

- **Application:** Spring Boot Actuator + Micrometer expose HTTP and JVM metrics.
- **Database:** PostgreSQL exporter exposes database metrics.
- **Cluster:** Kubernetes/node metrics exporters report CPU, memory, and pod health.
- **Collection:** Prometheus scrapes configured targets.
- **Visualization:** Grafana dashboards show request rate, HTTP error rate, latency, JVM heap, CPU/memory, PostgreSQL connections, and pod restarts.
- **Correlation:** Record JMeter start/end timestamps and compare with metrics over the same interval.

Grafana and Prometheus are observability tools, not replacements for JMeter's measured load-test results.

## 10. Security and governance

1. Keep Gemini and GitHub tokens in environment secrets or GitHub Actions secrets, never in source control or generated prompts.
2. Use a least-privilege GitHub App or short-lived token for repository actions.
3. Require approval for repo creation, PR merge, infrastructure provisioning, destructive operations, and deployment outside the test environment.
4. Use Kubernetes RBAC and namespace isolation; avoid cluster-admin credentials in general-purpose agents.
5. Treat generated code as untrusted; restrict filesystem access, network egress, CPU/memory, and execution time.
6. Prevent prompt injection from repository files, logs, and web content from becoming tool instructions.
7. Scan generated source and container dependencies; retain audit logs and provenance.
8. Do not send secrets or sensitive user data to free-tier model APIs.
9. Restrict JMeter to authorized targets and bounded workloads.
10. A missing artifact or failed gate must never be represented as a pass.

## 11. Reliability, artifacts, and failure recovery

- Store a run ID, model identifier, code revision, artifact paths, timestamps, and stage statuses.
- Make provisioning and deployment idempotent where feasible.
- On compilation/migration failure, return targeted evidence to Developer/Database.
- On unit/functional failures, preserve reports and propose narrow patches; rerun tests without weakening assertions.
- On deployment failure, stop downstream tests and collect events/logs.
- On performance failure, report measured values against the original thresholds; do not silently adjust them.
- Stop after two automatic repair attempts and request human intervention.

## 12. Delivery milestones

1. **MVP 1:** Requirement → architecture → Spring Boot WAR source → unit tests → GitHub PR.
2. **MVP 2:** PostgreSQL integration and reliable CI build/test gates.
3. **MVP 3:** Vagrant VM → K3s → Tomcat container deployment.
4. **MVP 4:** Playwright TypeScript functional tests and JMeter performance tests.
5. **MVP 5:** Prometheus/Grafana integration, consolidated reports, controlled repair loop.

## 13. Open design decisions

These are intentionally not assumed until implementation:

- Exact Java, Spring Boot, Tomcat, PostgreSQL, K3s, and tool versions.
- Host operating system, virtualization provider, and available CPU/RAM/disk.
- GitHub runner topology and registry/image distribution strategy.
- Gemini API model and free-tier quota available to the project.
- UI framework choice and exact application URL/ingress approach.
- Final coverage and performance thresholds for each generated application.

## 14. Definition of done

The platform can accept the sample requirement, generate a compiling Spring Boot WAR application and PostgreSQL migrations, produce a GitHub pull request, deploy to a healthy isolated Tomcat/K3s environment, run JUnit, Playwright, and JMeter, collect Prometheus/Grafana evidence, and publish a consolidated report with truthful pass/fail/incomplete status and artifact links.
