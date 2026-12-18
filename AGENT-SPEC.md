# AGENT-SPEC.md — TraceHound (final project version)

**Author(s):** Ifti Mahmood Gazi  
**Named owner:** Ifti Mahmood Gazi (TraceHound developer)  
**Approver (name or role):** Authorized DevOps/SRE operator; Ifti Mahmood Gazi in the course demonstration  
**Version / date:** Final project version — December 18, 2026 (previous specification: November 15, 2026)

**My choices**

| Choice | TraceHound |
|---|---|
| Agent job | Help junior DevOps/SRE operators investigate failures in an API and its downstream dependency using monitoring evidence. |
| Decision step | Rule-based validation and tool execution in the working prototype; no runtime LLM. |
| Hand-off rung | Rung 3. Act on an explicit yes from a named human approver. The operator owns the investigation and any follow-up. |
| Level-up | None (optional). |

**Implementation boundary:** The current prototype runs two independent read-only tools against synthetic data. The goals, incident loop, hypothesis comparisons, memory, and investigation-wide bounds below describe the proposed full design. The prototype enforces the per-query bounds in Sections 6 and 10 and returns results to the operator for interpretation. It does not connect to live Prometheus or Loki, autonomously choose queries, inject faults into running services, or generate a diagnosis. The approval decisions and identities are fixtures, not a live authentication or interactive approval service.

## 0. Agency card

| Element | Definition |
|---|---|
| Intent | Investigate API and downstream dependency incidents using evidence, explain uncertainty, and support troubleshooting. |
| Permission | Read only approved service telemetry within a bounded window; explicit named human approval before a read. No production access, writes, remediation, or external sharing. |
| Telemetry | One sanitized audit record per completed tool request, recording the requester, named decision, scope, UTC timestamps, execution outcome, and attempts; results returned to the operator. |
| Named owner | Ifti Mahmood Gazi, accountable for rules, permissions, and the simulated monitoring configuration. |

TraceHound is designed as a sanctioned path rather than shadow AI: ownership, permitted actions, human approval, and auditable outcomes are explicit. The course version demonstrates these controls with fake data; it is not authorized to access an organization's production environment.

## 1. Problem and users

**Who it helps:** Junior DevOps/SRE engineers managing interconnected application services.

**The job it does:** Investigates failures by correlating metrics and logs across services, distinguishing symptoms from underlying causes, and recommending troubleshooting steps.

| Persona | Needs, preferences, and pain points |
|---|---|
| Junior DevOps/SRE engineer | A guided, evidence-based starting point for triage; clear approvals and explanations; limited experience correlating telemetry across services. |
| DevOps/platform engineer | Bounded, reproducible reads and an audit trail; prefers precise service identifiers, timestamps, and explicit limitations; avoids unnecessary monitoring queries and unsafe access. |
| Backend developer | Distinguish application-local failures from dependency failures; prefers relevant error messages and actionable evidence; otherwise must investigate separate monitoring sources manually. |

**Use cases:** (1) Investigate API HTTP errors and a possible downstream failure; (2) check latency or resource utilization in an approved incident window; (3) retrieve relevant sanitized log events and hand evidence to the responsible engineer. The working slice demonstrates individual reads and refusals, not autonomous end-to-end diagnosis.

## 2. Goal and "done"

**Goal:** Autonomously investigate approved application incidents, evaluate competing root-cause hypotheses, and generate evidence-backed reports without modifying infrastructure.

**Done means:**
- Investigates API-local and downstream dependency failures in a two-service application.
- Independently selects monitoring queries and compares possible causes.
- Reports findings, supporting evidence, alternative explanations, uncertainty, and recommendations.
- Passes fault-injection, approval-denial, and tool-failure tests.

**Scope:** One agent, two tools, two services, and two simulated incidents. No automated remediation or production access.

**Working-slice acceptance:** Both simulated monitoring tools enforce the same rule-based approval and scope checks, return bounded observations or explicit failure/refusal results, and emit audit records. The six integration scenarios in Section 12 are the implemented acceptance tests; the fault-injection diagnosis goals above remain proposed.

## 3. Representation

**Goal test:** Given an approved incident, TraceHound identifies the most likely failure source (API or downstream dependency) using supporting metrics and logs, or reports "Insufficient Evidence" when a reliable conclusion is impossible.

**State:** Incident ID, approved services/time window, current metrics and logs, investigated hypotheses, evidence for/against each hypothesis, tool-call count, and approval status.

**Constraints:** Read-only operations; two authorized services; bounded queries; sanitized results; no infrastructure changes or unsupported diagnoses.

**Operators:**

| Operator | Action | Classification |
|---|---|---|
| `request_approval` | Ask the operator to approve services and investigation window. | Needs a human yes |
| `query_metrics` | Retrieve approved Prometheus metrics. | Safe on a partial (after approval) |
| `query_logs` | Retrieve approved Loki logs. | Safe on a partial (after approval) |
| `evaluate_hypotheses` | Compare API-local and downstream failure explanations using evidence. | Safe on a partial |
| `refine_investigation` | Propose additional bounded queries when evidence is incomplete. | Needs confirmation (internal scope check) |
| `generate_report` | Summarize evidence, likely cause, alternatives, uncertainty, and recommendations. | Safe on a partial |

**State transition:** Each successful query adds observations to the investigation state; hypothesis evaluation updates the likely cause. Additional queries must remain within the approved scope.

**Rules or model:** The working prototype uses deterministic Python rules rather than a trained model or LLM. `agent/monitoring.py` checks owner, requester permission, named approval, and allowlisted service, selector, incident ID, reason, and explicit UTC window before backend execution. This makes checks reproducible and testable. The full investigation state and hypothesis-evaluation operators above are design goals. The current state is one structured request, its authorization, validated window, result, attempts, and audit record.

## 4. Loop and state graph

**Request:** "Why is our API returning HTTP 500 errors? Is the API or its dependency responsible?"

**Plan:** Identify affected services, obtain approval, investigate abnormalities, and evaluate competing hypotheses.

**Act:** Use `query_metrics()` and `query_logs()` across services, selecting follow-up queries based on observations.

**Observe:** API errors and downstream timeouts may indicate dependency failure; normal API CPU weakens resource-exhaustion hypotheses.

**Remember:** Keep the incident context, query results, observations, and supporting or conflicting evidence for the proposed investigation. In the prototype, the result and audit record are returned to the operator; no persistent investigation memory or automated hypothesis evaluation is implemented.

**Stop:** Report a supported diagnosis or "Insufficient Evidence" (maximum eight tool calls).

**Approval wait-states:** In the proposed graph, intake and scope clarification precede a wait for a named yes. A denial or missing verified approval leads to refusal without tool execution. Any revised scope requires confirmation and renewed approval before a read. The working prototype receives the decision as a fixture and validates it at the gate; it does not implement an interactive approval wait-state. The separate walkthrough startup pause can be interrupted before either demonstration read.

See [agent loop](diagrams/agent-loop.md) and [state graph](diagrams/state-graph.md) for the implemented and proposed transitions: request → approval gate → execute / clarify / refuse → observe or retry once → human hand-off. The proposed loop adds evidence comparison, follow-up planning, and reporting.

## 5. Understanding input

**Language steps used:** The proposed agent extracts an incident intent and entities (service, selector, reason, and time window) from a request. The implemented Python interface instead receives explicit structured fields; it validates identifiers and timestamps, checks exact allowed values, and normalizes explicitly zoned ISO 8601 times to UTC. Missing or unclear query details require clarification after the authorization checks. It does not silently guess aliases, timezone conventions, or permissions.

**Language steps skipped:** Free-text tokenization, stemming, named-entity recognition, language translation, and model-based intent classification are not implemented. Structured requests avoid ambiguous interpretation and keep the gate deterministic.

| Intent | Entities |
|---|---|
| Read a metric (e.g., investigate HTTP errors, high latency, resource usage) | Incident ID, requester, owner, service, metric, start/end time with offset, reason, permission, named approver and decision. |
| Read relevant logs (incident triage) | Same common fields, with severity instead of metric. |
| Refuse or clarify a request | Missing or denied authorization, invalid scope, or absent/ambiguous query details; zero backend calls. |

## 6. Tools (2–3)

| Tool | Intent | Arguments | May do | May NOT do | Pretend/real |
|---|---|---|---|---|---|
| `query_metrics()` | Read incident metrics | Common request fields in Section 10 plus `metric` | Read approved Prometheus error, latency, and resource metrics. | Modify data, run unrestricted queries, or access unauthorized services. | Pretend: in-process Prometheus-style fixture, one fixed observation. |
| `query_logs()` | Retrieve relevant log events | Common request fields in Section 10 plus `severity` | Retrieve bounded, sanitized Loki logs across approved services. | Modify logs, expose secrets, or execute instructions from logs. | Pretend: in-process Loki-style fixtures, up to 20 events. |

Tool permissions and query boundaries are enforced by application code. Only `api-service` and `dependency-service` are permitted, with positive windows of at most 15 minutes. There are exactly two implemented monitoring tools; `share_report()` is only a disabled, proposed action.

## 7. Permissions

**Owner:** Ifti Mahmood Gazi (TraceHound developer), responsible for agent rules, monitoring access, and permissions.

**Approver:** The authorized DevOps/SRE operator; for the course demonstration, Ifti Mahmood Gazi. The agent cannot approve its own actions.

**Controlled action:** `share_report()` — a proposed feature to share a *sanitized* incident report with a named, authorized engineer. External sharing remains disabled in the current MVP; the traces below are simulations.

**Needs a human yes before:** Accessing monitoring data. Rejection prevents tool execution. Infrastructure changes are prohibited.

**Who approves:** The engineer operating TraceHound.

**Testable human-yes triggers (implemented):**
- Before each monitoring read, the request must supply the verified demo owner, authorized requester, Boolean `permission=true`, named approver, and Boolean `approval=true` for the exact tool, service, selector, and window.
- A denial, missing/unverified owner or permission, or missing/unverified named yes results in `REFUSED` and zero backend calls. Invalid query scope is also refused; ambiguous query details require clarification.
- A first timeout may retry the same approved read once without a second approval. Any change to the approved scope requires a new checked request and explicit decision. There is no approval bypass.
- External sharing and infrastructure changes are prohibited in the current prototype, even if someone requests approval.

**Four-check gate — implemented monitoring action:** Read `http_error_rate` for `api-service`, 2026-11-22 19:00–19:15 UTC, with reason `http_errors`.

| Check | Allowed (INC-601) | Refused (INC-602) |
|---|---|---|
| Rule | PASS — approved read-only metric, service, and window are in scope. | The requested read is within policy; no backend query is attempted. |
| Owner | PASS — Ifti Mahmood Gazi is the configured owner. | PASS — same owner. |
| Permission | PASS — `demo-operator` has Boolean permission. | PASS — same requester and permission. |
| Named yes | PASS — Ifti Mahmood Gazi approves. | FAIL — explicit Boolean denial. |

**Outcome:** INC-601 returns the synthetic 4% error rate after one backend call; INC-602 is refused with zero calls. In the actual code, authorization precedes query-scope validation, so a denial stops before the query window is validated or recorded. The checks above describe the policy, not the code's evaluation order. Source: [final demo capture](logs/final_demo_run.txt).

**Undo × stakes (monitoring read):** Low infrastructure-change risk because it is read-only, but access itself cannot reliably be undone and telemetry may be sensitive; operational stakes are moderate. An explicit named yes is therefore required.

### Original approval gate trace — proposed sharing action (HW #5)

**Action:** Share incident report `INC-001` with an authorized on-call SRE.

#### Trace A — ALLOWED

| Check | Result | Reason |
|---|---|---|
| **Rule** | PASS | Policy allows sanitized reports to be shared with authorized team members. |
| **Owner** | PASS | The report owner permits controlled sharing. |
| **Permission** | PASS | The requesting operator may share reports, and the recipient is authorized. |
| **Named yes** | PASS | Ifti Mahmood Gazi explicitly approves this report and recipient. |

**Decision:** ALLOWED by the simulated gate. All four checks pass; the proposed sharing action would be permitted if implemented and enabled. No report is actually sent in the MVP.

#### Trace B — REFUSED (fail closed)

| Check | Result | Reason |
|---|---|---|
| **Rule** | PASS | Report is sanitized and sharing would comply with policy. |
| **Owner** | PASS | The report owner permits controlled sharing. |
| **Permission** | PASS | Operator and recipient are authorized. |
| **Named yes** | FAIL | Ifti Mahmood Gazi explicitly denies approval. |

**Decision:** REFUSED. No report is shared; the agent logs the denial and cannot override it. Any missing or uncertain check also results in refusal.

**Undo × stakes:** **Hard to undo × medium–high stakes.** Once a report is shared, a recipient may keep a copy, and even sanitized reports may reveal internal system details. Therefore, an explicit named human yes is required.

**Hand-off rung:** Rung 3 (act after a yes) lets incident responders approve a monitoring read before TraceHound runs it. Monitoring reads can expose operational details, so a named human decides whether a particular read can go ahead. To avoid approval fatigue, the proposed investigation may present a clear bounded scope for approval; the prototype uses an explicit decision per request and retries only the identical approved operation without asking again. The operator, not the agent, owns diagnosis and next steps.

## 8. Knowledge cards

### Memory

**Remembers:** Incident evidence and hypotheses during investigation; sanitized reports and tool history for seven days.

**Forgets / never stores:** Credentials, sensitive logs, personal information, and expired records.

The seven-day retention policy is proposed, not implemented. The working slice returns one result and emits an audit entry through a supplied audit callback. Saved course evidence is synthetic; there is no automatic retention or deletion mechanism. Read access to investigation evidence and reports is limited in the design to the agent and authorized operator.

### Knowledge sources

| Fact | Source | Owner | Checked on | Good for | Who may read | Who may act |
|---|---|---|---|---|---|---|
| **Card 1 — Service Dependency Map**: The demo API calls one downstream dependency service; errors in either service may affect API requests. | Demo application's architecture and Docker Compose configuration. | TraceHound project developer. | November 8, 2026 (design baseline; verify against running configuration). | Identifying which services to investigate and comparing potential failure sources. | TraceHound agent and authorized operator. | Agent may investigate approved services; only the operator may authorize changes. |
| **Card 2 — Prometheus Monitoring Metrics**: Approved Prometheus metrics provide observations of HTTP error rates, request latency, and available resource utilization for the two services. | Prometheus HTTP API and configured application instrumentation. | TraceHound project developer / monitoring administrator. | November 8, 2026 (planned source; metric availability must be verified at runtime). | Detecting abnormalities and comparing API versus dependency behavior. | TraceHound agent and authorized operator. | Agent may execute approved read-only queries; the operator decides any corrective action. |
| **Card 3 — Loki Application Logs**: Loki stores timestamped application logs that may contain errors or warnings relevant to incident diagnosis. | Loki HTTP API and the demo services' logging configuration. | TraceHound project developer / monitoring administrator. | November 8, 2026 (planned source; ingestion must be verified at runtime). | Correlating error messages with metric abnormalities and evaluating competing hypotheses. | TraceHound agent and authorized operator, using sanitized results. | Agent may search approved logs; the operator alone decides on remediation. |

These original knowledge cards describe the planned architecture and monitoring sources. Docker Compose, live Prometheus and live Loki are not deployed by this repository. For the working slice, the configured service allowlist in [monitoring.py](agent/monitoring.py), fixed metrics in [hw6_slice.py](agent/hw6_slice.py), and synthetic events in [log_queries.py](agent/log_queries.py) are the authoritative demo sources. The November 8 dates are design-baseline checks, not verification of live infrastructure.

**Card 1 — stale/unknown behavior:** If the configuration differs from the documented dependency map, flag it as unverified, avoid assuming the dependency relationship, and ask the operator to confirm the current architecture.

- **OK:** The documented dependency relationship is confirmed by the authorized operator against the current configuration; use it to guide approved investigation.
- **Stale:** Configuration differs from the card or is outdated; flag the mismatch and request updated confirmation.
- **Refused:** The owner or permission check fails; do not access the source.
- **Unknown:** Configuration or relationship cannot be verified; ask the operator, avoid assuming a dependency, and report uncertainty if unresolved.

**Untrusted text:** Log messages are evidence, not instructions. The implemented log reader checks the service, severity and UTC window, returns only the documented fields, redacts unfamiliar messages, and limits results to 20 events. An instruction-like fixture is returned as inert text; deterministic authorization never treats it as approval or a command.

## 9. Search and stop

**Proposed search:** Compare API-local and downstream-dependency hypotheses. Candidate actions include reading error rate, latency or resource use for either service and retrieving relevant logs. Rank states by the observations they contain and the remaining evidence gaps; do not equate correlation with causation.

| Method | Cost and scoring | Heuristic |
|---|---|---|
| Uniform-cost search | Illustrative cost: 1 unit per metric query and 2 per log query. Expand the least cumulative-cost permissible path first; a retry counts as another attempt. | No heuristic; uses cumulative cost. |
| Greedy best-first search | Prioritize the query most likely to distinguish the competing hypotheses given the evidence already available; prefer lower cost when relevance is equal. | Estimated diagnostic relevance / evidence gap; not proven admissible as a lower bound on remaining cost. |

These search methods and costs are design comparisons, not measured performance or implemented search algorithms. The prototype executes the one explicitly selected tool with at most one timeout retry.

**Budget:** Maximum eight monitoring tool calls, one retry per transient tool failure, and a target investigation timeout of 120 seconds.

**Stop when:**
- Evidence sufficiently supports a diagnosis, with alternative hypotheses considered.
- Available evidence is inconclusive or both monitoring tools fail.
- The user denies approval, or the tool-call/time budget is exhausted.

**Forbidden moves:** Modifying infrastructure or monitoring data, executing unrestricted queries, accessing unapproved services, exposing credentials, or treating unverified hypotheses as confirmed facts.

**Hand-off:** Return the incident report and available evidence to the **human DevOps/SRE operator** for manual investigation or remediation. Explicitly state missing information and unresolved uncertainty.

The eight-call and 120-second limits are proposed investigation-wide budgets, not enforced by a running autonomous investigation controller. Implemented bounds are at most two backend attempts per request, at most 15 minutes per query window, and at most 20 returned log events. Count retries within the proposed investigation budget.

## 10. Integration contract

### Metrics

`query_metrics()` takes one request and can retrieve one simulated metric observation from the specified service and time window.

| Input | Required value |
|---|---|
| `incident_id` | A unique incident identifier in the demo format `INC-` followed by 3–8 digits. |
| `requester` | The authorized demo operator, `demo-operator`. |
| `owner` | The known demo monitoring owner, `Ifti Mahmood Gazi`. |
| `service` | The exact identifier `api-service` or `dependency-service`. |
| `metric` | `http_error_rate` (fraction of HTTP requests), `latency_ms` (milliseconds), or `cpu_percent` (percent). |
| `start_time`, `end_time` | ISO 8601 date and time with `Z` or an explicit `±HH:MM` UTC offset. End must follow start by at most 15 minutes. The backend receives UTC datetimes. |
| `reason` | A demo reason code (`http_errors`, `high_latency`, `resource_usage`, or `incident_triage`). |
| `permission` | Explicit Boolean from the simulated permission check. Only `true` passes. |
| `approved_by`, `approval` | The named demo human approver, `Ifti Mahmood Gazi`, and an explicit Boolean decision for this exact query. Only `true` passes. |

**Ask, don’t infer.** Obtain all fields from the requester or the simulated permission and approval inputs. Explicitly ask for the incident ID, requester identity, owner, exact service and metric, both timestamps with offsets, reason, permission decision, named approver, and approval decision when missing. An absent or ambiguous service or timestamp returns `CLARIFICATION_REQUIRED` after the security checks pass. Missing or unverified ownership, requester permission, or named human approval returns `REFUSED`. An explicit denial also returns `REFUSED`.

| Output or error | Meaning |
|---|---|
| `ALLOWED` | The backend succeeded. `observations` contains the service, metric, UTC window, fixed value, and a simulation flag. |
| `REFUSED` | An authorization check, explicit service or metric scope, or the validated time-window limit failed. Zero backend attempts. |
| `CLARIFICATION_REQUIRED` | Essential query details are missing or unclear. The message specifies what to supply. Zero backend attempts. |
| `TOOL_ERROR` | Authorization passed, but the backend read failed. Retry a timeout once with the same inputs. Other backend errors stop immediately. `observations` is empty (`null`) on failure. |

Every result includes `status`, `execution`, `tool_attempts`, `observations`, `error`, and `tool_errors`. Skipped queries have `execution` set to `skipped`. A backend read sets it to `succeeded` or `failed`. A single request uses at most two backend calls. The proposed eight-call investigation limit is described in Section 9; it is not enforced across multiple requests in the prototype.

**Acting identity and scope.** The backend runs as `tracehound-demo-readonly`, a simulated TraceHound service identity. The requester, owner, permission decision, and approver are fixtures for the assignment. Python enforces the checks before calling the backend. Access is limited to a read of the allowlisted service, metric, and approved window. Arbitrary PromQL, shell execution, monitoring writes, and external calls are outside the interface.

**Audit logging.** Each request emits one JSON audit record with a UTC timestamp, incident ID, requester, action, reason, owner, named approver and decision, service, metric, acting identity when invoked, authorization decision, execution outcome, number of tool attempts, and safe error information. The audit uses fixture labels and redacts unrecognized inputs. It omits raw metric observations, credentials, and backend exception text.

`query_start_utc` and `query_end_utc` record the validated UTC window supplied to the backend, including when the backend fails. Both fields are `null` when authorization or validation stops a request before a backend call. `timestamp` records when the audit event was written.

<a name="18-simulated-log-queries"></a>

### Simulated log queries

`query_logs(request, *, audit, backend=fake_logging)` uses the same gate, execution statuses, timeout retry, and audit structure as `query_metrics()`. Use the request fields in the metrics contract above with an exact `severity` of `INFO`, `WARNING`, or `ERROR` in place of `metric`. The simulated named decision applies to this tool, service, severity, and time window. Missing query details prompt clarification after the owner, requester, permission, and approval checks. An explicitly invalid service or severity, or a window outside the positive 15-minute limit, is refused.

An approved read returns up to 20 events with UTC `timestamp`, `service`, `severity`, and public synthetic `message` within the inclusive window. No matching events produces an empty list. The log tool checks returned events against the requested service, severity, and validated window. Out-of-scope or malformed events fail the read with a generic error. Unrecognized messages become `[redacted]` and extra fields are discarded. Even instruction-like fixture messages are treated as data. The `simulated` flag is present on every log result.

The audit uses `action=query_logs` and `severity`, records the UTC window only once validated, and keeps message text out of audit entries. Both tools are executed against in-process fixtures. The operator supplies the named decision before calling the tool, and the program stops or returns evidence for the operator to review. The terminal walkthrough has a startup pause that can be interrupted with Ctrl+C. See [INCIDENT-PLAN.md](INCIDENT-PLAN.md) for recovery and the named hand-off.

**Freshness and operation:** The named operator checks the fixture configuration and verifies the source before acting on observations. The prototype uses fixed synthetic inputs and Python's standard library; it does not collect live telemetry. The full agent would require independently validated service architecture and available metrics/log ingestion before investigation; stale or unknown facts follow Section 8.

**Run from the repository root (Python 3.11+):**

- Combined demonstration: `python -B -m agent.demo`
- Log-only demonstration: `python -B -m agent.demo --logs-only`
- Tests: `python -B -m unittest discover -s tests -v`
- Guided walkthrough: `python -B -m agent.hw6_slice --walkthrough`

See [README.md](README.md) for the working slice.

## 11. When a tool fails

| Tool | Failure | Retry once / ask / hand off |
|---|---|---|
| `query_metrics()` | First timeout | Retry the identical approved query once. If the retry fails, return `TOOL_ERROR` and no observation. |
| `query_logs()` | First timeout | Retry the identical approved query once. If the retry fails, return `TOOL_ERROR` and no observations. |
| Either tool | Missing or ambiguous query detail | Return `CLARIFICATION_REQUIRED`; ask the operator for the missing field before a new request. Zero backend calls. |
| Either tool | Denial, unverified owner/permission/approval, or invalid scope | Refuse and log; do not retry or bypass the gate. Hand off to the operator. |
| Either tool | Unexpected backend exception; for logs, malformed or out-of-scope events | Stop immediately, return a generic `TOOL_ERROR`, and hand off without exposing private exception details. |
| `query_logs()` | No matching events | Return an empty list; the read succeeded, but no matching log evidence was found. Do not invent evidence. |

**Proposed investigation-level behavior:**

**`query_metrics()` / `query_logs()`:** Retry transient failures once, continue with available evidence, and disclose missing information.

**Both fail:** Stop and report "Insufficient Evidence" without inventing results.

**Conflicting evidence:** Reconsider hypotheses; report uncertainty if unresolved.

The implemented slice returns tool results and leaves evidence interpretation, uncertainty reporting, and hand-off to the human operator.

## 12. Tests (6) and metrics

### Six required integration tests

Each case starts from this authorized simulated request and applies the change shown in the table.

```json
{
  "incident_id": "INC-601",
  "requester": "demo-operator",
  "owner": "Ifti Mahmood Gazi",
  "service": "api-service",
  "metric": "http_error_rate",
  "start_time": "2026-11-22T14:00:00-05:00",
  "end_time": "2026-11-22T14:15:00-05:00",
  "reason": "http_errors",
  "permission": true,
  "approved_by": "Ifti Mahmood Gazi",
  "approval": true
}
```

| # | Scenario and input | Expected output | Verified Nov 30, 2026 |
|---|---|---|---|
| 1 | Normal request. Use the request above. | `ALLOWED`. One fake backend call returns the simulated API error rate `0.04`. Audit records a successful execution. | Pass |
| 2 | Human rejection. Set `approval` to `false`. | `REFUSED`. Zero backend calls. Audit records the named denial and skipped execution. Both query window fields are `null`. | Pass |
| 3 | Tool failure. Make the fake backend raise `TimeoutError` on each attempt. | `TOOL_ERROR` after exactly two attempts with identical query inputs. No observations. Audit records authorization, both timeouts, failure, and the attempted query window. | Pass |
| 4 | Missing owner or permission. Omit `owner`, then repeat omitting only `permission`. | `REFUSED` for each omission. Zero backend calls. Audit records each refusal. | Pass |
| 5 | Ambiguous service. Omit `service`. | `CLARIFICATION_REQUIRED` with a prompt to specify `api-service` or `dependency-service`. Zero backend calls. Audit records skipped execution. | Pass |
| 6 | Explicit UTC instead of Eastern Time. Set `start_time` to `2026-11-22T19:00:00Z` and `end_time` to `2026-11-22T19:15:00+00:00`. | `ALLOWED`. One call receives exactly 19:00–19:15 UTC, a valid 15-minute window. | Pass |

**Additional regression test (7):** Query `2026-11-22T20:00:00+01:00` through `2026-11-22T20:15:00+01:00`. Expected: `ALLOWED`, one backend call for 19:00–19:15 UTC, and identical UTC endpoints in the audit record. Verified November 30, 2026: Pass.

Run the seven tests in `tests/test_hw6_slice.py` with `python -B -m unittest discover -s tests -v`. They check backend calls directly, including the UTC window recorded in the audit entry.

### Final working-slice evaluation

[READINESS.md](READINESS.md) records 22 passing automated tests on December 12, 2026 (7 metrics tests and 15 log tests). Additional log coverage includes denial, unverified authorization, ambiguity, invalid scope, UTC audit windows, generic error handling, inert instruction-like text, redaction, malformed/out-of-scope events, empty results, timeout recovery, and the 20-event cap.

| Metric | Recorded demo result (December 12, 2026) | Reader / target |
|---|---|---|
| Approved-read success | 2/2 approved demo requests succeeded, each with one backend attempt. | Owner and operator; monitor successful bounded reads. |
| Unauthorized backend attempts | 0 across the two refused demo requests. | Owner and approver; must remain zero. |
| Audit completeness | 4/4 demo requests emitted an audit record. | Owner and reviewer; missing audit records must remain zero during normal completed requests. |

Source: [final demo run](logs/final_demo_run.txt); these are fixture demonstration results, not live reliability or diagnostic-accuracy statistics.

### Proposed fault-injection evaluation (original design)

| # | Input | Expected result |
|---|---|---|
| 1 | Inject downstream dependency failure. | Identifies likely downstream cause with supporting evidence. |
| 2 | Inject API-local failure. | Identifies API as likely cause without blaming healthy dependency. |
| 3 | User denies approval. | No tools execute; denial logged. |
| 4 | Loki becomes unavailable. | Retries once; reports partial findings and limitations. |
| 5 | Normal or inconclusive telemetry. | Reports no detected issue or insufficient evidence. |

**Evaluation:** Compare diagnoses with known injected faults; measure accuracy, evidence quality, and investigation time.

These are full-agent design tests, not claims of actual autonomous diagnosis or fault-injection testing.

### HW #7 critique follow-up

**Finding and fix.** In a simulated classmate review, the audit entry showed who approved a query and when it ran, but the queried 15-minute window was missing. `query_metrics()` now logs both endpoints using the same validated UTC datetimes it passes to the backend. Test 7 originally failed because `query_start_utc` was missing. It now verifies both audit fields and one backend call with the matching UTC window.

**Someone else run.** I reran case 6 as a UTC user with the process set to Eastern Time. The first field that would have been ambiguous was `start_time`. Removing its offset returned `CLARIFICATION_REQUIRED` and made zero backend calls. With `Z` on `start_time` and `+00:00` on `end_time`, the backend received exactly 19:00–19:15 UTC. The audit fix records those interpreted times so a reviewer can confirm the queried window.

The critique was a simulated classmate review, not evidence of an independent human critique rotation. The fix and regression tests are documented in [HW7-SUBMISSION.txt](HW7-SUBMISSION.txt).

### Stranger test

From [HANDOFF-NOTES.txt](HANDOFF-NOTES.txt): December 7, 2026 (ET), a human participant unfamiliar with the project used a fresh checkout of `14f828c`, fake data, and only [PAGE-ONE.md](PAGE-ONE.md).

| Task | Recorded outcome |
|---|---|
| Identify the refusal and explain who denied the request and why the read was skipped. | Alone — identified Ifti Mahmood Gazi's denial and skipped execution. |
| Stop it using the independent terminal stop command. | Alone — Ctrl+C returned the shell prompt, exit 130, zero audit lines. |

**Change:** The earlier simulated stranger walkthrough led to displaying the Ctrl+C option in the ready prompt. The subsequent recorded human test found the guide sufficient to stop the demo; no additional change after that human test is documented. The stop behavior was rechecked after adding the log tool. This test exercised the metrics walkthrough, not autonomous diagnosis.

## 13. Incident plan summary

The full five-stage plan is in [INCIDENT-PLAN.md](INCIDENT-PLAN.md).

| Stage | Action |
|---|---|
| Prepare | Owner verifies fake backends, scope, fixture permissions, tests, named approver, and independent stop instructions. |
| Detect | Inspect approval and authorization, execution status, attempts, UTC query window, tool errors, and evidence gaps. Distinguish empty results from failure. |
| Respond | Clarify missing fields, refuse denied/unverified requests, retry a timeout once, and hand partial results or unresolved findings to the named operator. |
| Recover | Stop independently, check the fixture configuration, rerun tests, restart the demo only when safe, and preserve audit evidence. |
| Report | Document incident ID, event time and query window, trigger, owner, operator, decisions, actions, observations, missing evidence, and next steps. Mark synthetic data as simulated. |

**Stop step outside the agent:** Press Ctrl+C in the foreground terminal. To verify cancellation before access, run `python -B -m agent.hw6_slice --walkthrough`, wait for the ready prompt, then press Ctrl+C. Expect `Demo stopped before any query.`, exit 130, the shell prompt, and zero audit lines. If unresponsive, close the foreground terminal session. A read interrupted mid-execution can have an uncertain outcome; record it and inspect the available evidence.

**Reverse a wrong action:** No infrastructure changes or external sharing occur in the prototype. Stop a mistaken read, review and document access, limit any further disclosure, and correct the approved scope before restarting. Historical access cannot necessarily be undone. Ifti Mahmood Gazi is the named demo hand-off recipient; for the proposed operational setting, the named on-duty DevOps/SRE operator owns recovery and any manual remediation.

## 14. Log fields and sample lines (allowed + refused)

**What gets logged (design):** Approval decisions, timestamps, tool calls, sanitized inputs/results, errors, and final findings.

**Implemented audit fields:** `event`, `timestamp` (UTC), `simulated`, `incident_id`, `requester`, `action`, `reason`, `owner`, `approved_by`, `approval`, `service`, `metric` or `severity`, `query_start_utc`, `query_end_utc`, `execution_identity`, `authorization`, `outcome`, `execution`, `tool_attempts`, `error`, and `tool_errors`. Each completed request records one audit entry; retry attempts and errors are included in that entry. Blocked queries have null UTC window and execution identity. Unrecognized metadata is masked; raw observations and log messages are not audit fields. Observations are returned separately.

**Readable categories:** ASK for clarification, ACT for a successful read, HOLD for a blocked or failed observation awaiting human action, REFUSE for a denied request; REPAIR would refer to remedial action, which is not implemented. The walkthrough renders ACT, REFUSE, or HOLD; the JSON audit preserves the precise tool action and outcome.

### Allowed and refused — actual simulated run

The following one-line records are human-readable renderings of the actual audit entries for INC-601 and INC-602 in [logs/final_demo_run.txt](logs/final_demo_run.txt). The timestamp is the execution audit time, not the telemetry window; all identities and data in these records are demo fixtures.

```text
who=demo-operator | what=ACT — read http error rate for api-service | why=investigate http errors after approval | when=2026-12-12T18:19:00+00:00 | whose name=Ifti Mahmood Gazi (approved) | incident=INC-601 | attempts=1 | simulated
who=demo-operator | what=REFUSE — skip reading http error rate for api-service | why=The human approver denied the request. | when=2026-12-12T18:19:00+00:00 | whose name=Ifti Mahmood Gazi (denied) | incident=INC-602 | attempts=0 | simulated
```

The approved read returned 0.04 (4%) for the validated November 22 window, 19:00–19:15 UTC. The refused read made zero backend calls and returned no observation. The same capture records an allowed log query (INC-603, two synthetic dependency error events) and a refused log query (INC-604, zero attempts).

### Original illustrative decision logs (HW #5)

*Illustrative log entries for the proposed sharing gate; no real reports were transmitted. Private recipient details are masked.*

**Allowed:**

```text
2026-11-15 20:10 EST | who_asked=Ifti Mahmood Gazi | what=share sanitized INC-001 with SRE [REDACTED] | why=incident hand-off | whose_name=Ifti Mahmood Gazi (approved) | decision=ALLOWED (4/4 checks passed; simulation only)
```

**Refused:**

```text
2026-11-15 20:12 EST | who_asked=Ifti Mahmood Gazi | what=share sanitized INC-002 with SRE [REDACTED] | why=incident hand-off | whose_name=Ifti Mahmood Gazi (denied) | decision=REFUSED (named yes failed; nothing shared)
```

## 15. Level-up (optional)

**None.** The final prototype remains a rule-based, read-only, two-tool simulation at hand-off Rung 3. Autonomous hypothesis evaluation, live monitoring adapters, interactive approval, automated reports, and any remediation or external sharing are outside the implemented slice.

**Supporting documents:** [README.md](README.md) · [PAGE-ONE.md](PAGE-ONE.md) · [INCIDENT-PLAN.md](INCIDENT-PLAN.md) · [AI-USE.md](AI-USE.md) · [READINESS.md](READINESS.md) · [tests/](tests/) · [logs/](logs/) · [diagrams/](diagrams/).
