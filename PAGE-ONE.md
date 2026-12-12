## What it does

TraceHound demonstrates how an incident investigation tool checks permission and waits for a named human’s approval before reading monitoring data. The walkthrough runs two simulated requests for the API service’s error rate. One read goes ahead and one is refused.

The final demonstration also shows the same approval check for synthetic application logs. See [README.md](README.md) for that command.

**Task 1 — Identify the approval decision.** Open a terminal in the TraceHound folder, the folder containing this file. Use this command with Python 3.11 or later.

```sh
python -B -m agent.hw6_slice --walkthrough
```

If your terminal uses `python3`, substitute it for `python`. When the demo says it is ready, press **Enter**. Find the line for the refused request and identify who made that decision and why the read was skipped.

## What it can't do

The demo uses fake data, identities, and approval decisions. It cannot connect to live monitoring, change infrastructure, repair an incident, or share a report.

## Who owns it

Ifti Mahmood Gazi owns TraceHound and is the named approver in the two simulated requests. In an investigation, a human operator owns the decision to allow a read or stop it.

## How to stop it

**Task 2 — Stop it.** Run the same command again. When the prompt offers Enter or Ctrl+C, press **Ctrl+C** in that terminal while the demo is waiting. The terminal interrupts the process. You should see `Demo stopped before any query.` and get your shell prompt back without either audit line. If the terminal is unresponsive, close that terminal tab to end the foreground session.

## Tested with

Python 3.12, simulated monitoring data, and allowed and refused reads for both tools. The repository tests cover approval, timeout, clarification, UTC windows, and bounded log results. The [handoff notes](HANDOFF-NOTES.txt) record the stranger walkthrough with these metrics instructions. The metrics walkthrough and terminal stop were rechecked after the log tool was added.
