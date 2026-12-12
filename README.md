# TraceHound

TraceHound is a rule-based incident-investigation prototype for an API and its downstream dependency. `query_metrics()` reads simulated Prometheus-style metrics, and `query_logs()` reads simulated Loki-style log events. Both use the same read-only permission gate, explicit named approval, and JSON audit trail. Read results go to the human operator for interpretation. Autonomous diagnosis and report generation are proposed in the [agent spec](AGENT-SPEC.md).

For the guided walkthrough and terminal stop instructions, see [PAGE-ONE.md](PAGE-ONE.md).

## Run the demonstrations

From the repository root, use Python 3.11 or later to run the four-case demonstration.

```sh
python -B -m agent.demo
```

For just the allowed and refused log queries, use the following command.

```sh
python -B -m agent.demo --logs-only
```

The log tool accepts `INFO`, `WARNING`, or `ERROR` for `api-service` or `dependency-service`. An explicit timezone and a window lasting at most 15 minutes are required. [Section 18 of the spec](AGENT-SPEC.md#18-simulated-log-queries) describes the Python interface and result format.

The original metrics command remains available.

```sh
python -B -m agent.hw6_slice
```

## Stop the program

Press **Ctrl+C** in the terminal running TraceHound. To rehearse cancellation before either read, run `python -B -m agent.hw6_slice --walkthrough`, wait for the ready prompt, then press **Ctrl+C**. Confirm that the shell prompt returns and no audit line appears. See [PAGE-ONE.md](PAGE-ONE.md).

## Run the tests

```sh
python -B -m unittest discover -s tests -v
```

The monitoring inputs, permissions, and approval decisions are synthetic fixtures. The combined demo emits one audit record and one result record for each example. [The final capture](logs/final_demo_run.txt) shows all four cases. [The HW #6 capture](logs/hw6_run.txt) preserves the original metrics evidence.

## Project references

- [Incident response plan](INCIDENT-PLAN.md)
- [Agent loop](diagrams/agent-loop.md) and [state graph](diagrams/state-graph.md)
- [AI-use disclosure](AI-USE.md) and [submission readiness audit](READINESS.md)
