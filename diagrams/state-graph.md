# TraceHound state graph

The interactive approval wait is part of the proposed system. Today the named yes or no is a fixture supplied to the shared gate. The existing walkthrough pause is a separate terminal step before any request and can be stopped with Ctrl+C.

```mermaid
stateDiagram-v2
    state "Request received" as Request
    state "Intake validation (proposed)" as Intake
    state "Waiting for human approval (proposed)" as WaitApproval
    state "Walkthrough ready (implemented)" as Walkthrough
    state "Authorization and validation (implemented)" as Gate
    state "Clarification required (implemented)" as Clarify
    state "Refused (implemented)" as Refused
    state "Tool executing (implemented)" as Executing
    state "Tool failed (implemented)" as Failed
    state "Retry (implemented)" as Retry
    state "Completed (implemented)" as Completed
    state "Stopped" as Stopped
    state "Human hand-off (manual)" as Handoff

    [*] --> Request
    [*] --> Walkthrough
    Walkthrough --> Request: Enter starts demo with fixture decisions
    Walkthrough --> Stopped: Terminal Ctrl+C before a read
    Request --> Intake: Proposed intake
    Request --> Gate: Prototype receives fixture decision
    Intake --> WaitApproval: Scope specified
    WaitApproval --> Gate: Present named yes for validation
    WaitApproval --> Refused: Denied or no verified yes
    Gate --> Refused: Unverified authorization or invalid scope
    Gate --> Clarify: Missing or ambiguous query details
    Clarify --> Request: Operator supplies a corrected request
    Gate --> Executing: Authorization and scope pass
    Executing --> Completed: Read succeeds
    Executing --> Failed: Timeout or unexpected failure
    Failed --> Retry: First timeout only
    Retry --> Executing: Same read
    Failed --> Handoff: Other error or second timeout
    Refused --> Handoff: Zero backend calls
    Completed --> Handoff: Operator reviews evidence
    Executing --> Stopped: Terminal Ctrl+C interrupts the process
    Stopped --> [*]
    Handoff --> [*]
```

Each prototype call ends after success, refusal, clarification, or unrecovered failure. The proposed investigation loop has incident-wide stopping conditions such as insufficient evidence or an exhausted time or tool budget. A terminal interrupt is independent of those rules. The verified stop path is cancellation at the walkthrough prompt, before execution.
