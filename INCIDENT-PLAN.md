# TraceHound incident response plan

## 1. Prepare

Ifti Mahmood Gazi owns TraceHound and is the named approver in the simulated requests. The authorized demo operator is `demo-operator`. During an incident, the named DevOps/SRE operator decides whether to approve a specific tool, service, selector, and time window and owns the hand-off and any manual remediation. This is Rung 3 of the hand-off ladder.

Use the standard-library Python demo with the in-process Prometheus-style metric fixtures and Loki-style log fixtures. Scope is read-only access to `api-service` or `dependency-service`, fixed metrics or severities, and positive windows of up to 15 minutes with explicit UTC offsets. The tools require a verified owner, an authorized requester, Boolean permission, and an explicit named yes. Before running a demo, check the fixture configuration and rerun the suite in [README.md](README.md). Use no service credentials or real telemetry.

## 2. Detect

- Check audit fields `authorization`, `approval`, `execution`, and `tool_attempts`. An explicit denial, missing or unverified owner, missing permission, or missing named yes is `REFUSED` and makes zero backend calls.
- An ambiguous or missing selector or timestamp can return `CLARIFICATION_REQUIRED`. An out-of-scope service, selector, or window can be refused. Check the request and its explicit timezone before resubmitting.
- A timeout appears as `timeout` in `tool_errors`. An unexpected backend exception or mismatched log event returns `TOOL_ERROR` with a fixed error message.
- An empty log list means the read succeeded with no matching events. Compare the service, UTC window, and observations across the two tools when both are available. The human operator checks for inconsistent or insufficient evidence.

## 3. Respond

For `CLARIFICATION_REQUIRED`, ask for the missing details and wait for a complete request. For a refused request, stop immediately and retain the audit entry, including the named decision and zero attempts. The operator reviews ownership, permission, or scope and may approve a different request explicitly. TraceHound cannot override a denial.

| Tool | Timeout | Other execution failure | Result to the operator |
|---|---|---|---|
| `query_metrics()` | Retry the same approved read once. | Stop after the first unexpected error. | The simulated metric on success. After persistent timeout or another failure, `TOOL_ERROR` and no observation. |
| `query_logs()` | Retry the same approved read once. | Stop on unexpected exceptions and malformed or out-of-scope events. | A bounded list of sanitized synthetic events on success. After persistent timeout or another failure, `TOOL_ERROR` and no observations. |

Hand results, audit records, and missing evidence to **Ifti Mahmood Gazi** as the named demo operator. For actual incident planning, hand them to the named on-duty DevOps/SRE operator. The human decides whether to stop, correct scope, escalate, or record “Insufficient Evidence.” The prototype returns a tool result and leaves the diagnosis and hand-off decision to the operator.

## 4. Recover

Press **Ctrl+C** in the foreground terminal to interrupt TraceHound independently of the agent. To verify the stop before data access, run `python -B -m agent.hw6_slice --walkthrough`, wait for the ready prompt, and press Ctrl+C. Expect the shell prompt back, exit status `130`, and zero audit lines. If the terminal is unresponsive, close the foreground terminal session. An interruption during a read can leave its outcome uncertain, so record that uncertainty and check the available evidence. A mistaken read can be stopped from continuing, investigated, and documented. Historical access cannot necessarily be reversed.

Check that the commands reference the fake backends and that the requester, owner, and named decision are fixtures. Rerun `python -B -m unittest discover -s tests -v`, then restart with `python -B -m agent.demo`. Confirm that allowed examples execute once, refused examples execute zero times, and the output is marked simulated. Preserve the original audit output with timestamps. Keep any sensitive material out of the course evidence and share only approved, sanitized excerpts.

## 5. Report

Record the incident ID, event time with timezone, requested UTC window, trigger, owner and named operator, attempted actions, authorization decisions and execution counts, tool observations, failures or evidence gaps, resolution or hand-off, and lessons learned. Keep execution time distinct from the query window. Attach the relevant sanitized audit entries and state which observations were simulated. Record the recipient and next action when a human takes over.
