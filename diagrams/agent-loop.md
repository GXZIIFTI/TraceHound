# TraceHound agent loop

The proposed investigation flow surrounds the two tool calls that the prototype implements. The demo chooses a tool and supplies a simulated named decision with each request. The tool gate checks authorization before validating query details, even though the proposed intake could clarify details before requesting human approval.

```mermaid
flowchart TD
    Request["User request"] --> Intake["Validate request and clarify intake (proposed)"]
    Intake --> Approval["Wait for named human approval (proposed)"]
    Approval -->|Explicit yes| Choose["Choose metrics or logs (proposed)"]
    Approval -->|Denial or no verified yes| Refused["Refuse, audit, and skip backend (implemented)"]
    Choose --> Gate["Check permissions and query scope (implemented)"]
    Demo["Demo selects tool and supplies approval fixture (implemented)"] --> Gate
    Gate -->|Denial or out-of-scope query| Refused
    Gate -->|Ambiguous input| Clarify["Return clarification and audit (implemented)"]
    Clarify -->|New request| Request
    Gate -->|Allowed| Execute["Execute bounded simulated query (implemented)"]
    Execute -->|Success| Observe["Return observations and audit (implemented)"]
    Execute -->|First timeout| Retry["Retry same query once (implemented)"]
    Retry --> Execute
    Execute -->|Other failure or retry exhausted| Failure["Return tool error and audit (implemented)"]
    Observe --> Evidence["Evaluate evidence and alternatives (proposed)"]
    Failure --> Evidence
    Evidence --> Report["Report findings or uncertainty (proposed)"]
    Report --> Human["Named human operator takes over"]
    Refused --> Human
```

The current prototype ends with the tool result and audit record. An operator can use those records for the manual hand-off described in the [incident plan](../INCIDENT-PLAN.md).
