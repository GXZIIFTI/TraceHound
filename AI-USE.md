# TraceHound AI-use disclosure

## Tools Used

- **ChatGPT** was the conversation interface for exchanging the assignment requirements, critiquing the prototype, and reviewing proposed changes and written explanations.
- **OpenAI Codex** worked with the repository. The task history records help with the specification, the simulated metrics and logs implementation, regression tests, readable audit lines, a simulated stranger walkthrough, and the incident plan and diagrams. The project history in this conversation is the basis for this disclosure.

## What I Kept, Changed, and Rejected

| Decision | What happened |
|---|---|
| Kept | The original two-service incident investigation purpose, read-only monitoring, and explicit named human approval. Both prototype tools now use the same checks. |
| Changed | The audit record gained the validated UTC query window after the HW #7 critique. The walkthrough prompt gained an explicit Ctrl+C option after the simulated stranger run. |
| Rejected | Production infrastructure access, real monitoring adapters, autonomous remediation, and external sharing stayed outside this prototype, as directed in the project instructions. |

## What the Tool Got Wrong

The initial metrics implementation logged when a read ran and omitted the 15-minute interval it queried. The HW #7 regression test failed on the missing `query_start_utc` field before the fix. The first walkthrough prompt offered Enter. A simulated walkthrough showed that the guide was sufficient to stop the process, and Codex changed the prompt to display Ctrl+C as well.

The first version of the shared gate import broke running `python -B agent/hw6_slice.py` directly. Codex corrected the import for both direct and module execution and verified both commands.

## How I Verified

Codex compared the changes against the existing repository and ran `python -B -m unittest discover -s tests -v`. The baseline passed seven tests. The final suite passed 22 tests. Mock backends confirmed zero calls for human denial on both tools, and for the new log tool they checked ambiguous inputs, invalid scope, failure reporting, and the one-retry limit. Codex generated the four-case demo capture from the program and checked the simulated markers, UTC audit times, separate authorization and execution, and attempt counts. A terminal check followed `PAGE-ONE.md`, pressed Ctrl+C at the ready prompt, and observed exit status `130` with no audit lines. The student should review this file and confirm it reflects their own use and verification before signing.

## Representative Prompts

Excerpts from the accessible project conversation.

> Act as the class mate and find one critic of the repo. Explain how you would be solving the specific critic. Do not change anything in the codebase yet.

> Sounds good. Apply changes to the repo per these criteria. Every test file should be present for the tests.

> For the stranger test, act as the stranger yourself and check whether the contents of PAGE-ONE.md are enough to stop it or not. update over commit 14f828c

> Reuse or carefully extract existing validation logic rather than creating a second inconsistent permission system.

## Statement

“I can explain every line of this submission without the tool.”

Student signature ____________________

Date ____________________
