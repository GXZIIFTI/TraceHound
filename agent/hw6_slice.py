"""Run a permission-gated metric query against simulated monitoring data."""

from argparse import ArgumentParser
import json

if __package__:
    from .monitoring import DEMO_OPERATOR, DEMO_OWNER_AND_APPROVER, run_monitoring_query
else:
    # Preserve running this file directly as well as with python -m.
    from monitoring import DEMO_OPERATOR, DEMO_OWNER_AND_APPROVER, run_monitoring_query


METRICS = ("http_error_rate", "latency_ms", "cpu_percent")
DEMO_VALUES = {
    "api-service": {"http_error_rate": 0.04, "latency_ms": 185, "cpu_percent": 28},
    "dependency-service": {"http_error_rate": 0.01, "latency_ms": 70, "cpu_percent": 19},
}
def fake_monitoring(service, metric, start, end):
    """Read one fixed observation for the requested demo service and metric."""
    return {
        "simulated": True,
        "service": service,
        "metric": metric,
        "start_time": start.isoformat(),
        "end_time": end.isoformat(),
        "value": DEMO_VALUES[service][metric],
    }


def query_metrics(request, *, audit, backend=fake_monitoring):
    """Run an approved simulated metric query."""
    return run_monitoring_query(
        request, audit=audit, backend=backend, action="query_metrics",
        selector="metric", allowed=METRICS,
    )


def print_json(record):
    print(json.dumps(record))


def print_walkthrough_audit(record):
    metric = record["metric"].replace("_", " ")
    target = f"{metric} for {record['service']}"
    if record["outcome"] == "ALLOWED":
        action = f"ACT — read {target}"
        reason = f"investigate {record['reason'].replace('_', ' ')} after approval"
    elif record["outcome"] == "REFUSED":
        action = f"REFUSE — skip reading {target}"
        reason = record["error"]
    else:
        action = f"HOLD — no observation returned for {target}"
        reason = record["error"]

    approval = {True: "approved", False: "denied", None: "undecided"}[record["approval"]]
    print(
        f"who={record['requester']} | what={action} | why={reason} | "
        f"when={record['timestamp']} | whose name={record['approved_by']} ({approval}) | simulated"
    )


def demo_metric_request():
    return {
        "incident_id": "INC-601",
        "requester": DEMO_OPERATOR,
        "owner": DEMO_OWNER_AND_APPROVER,
        "service": "api-service",
        "metric": "http_error_rate",
        "start_time": "2026-11-22T14:00:00-05:00",
        "end_time": "2026-11-22T14:15:00-05:00",
        "reason": "http_errors",
        "permission": True,
        "approved_by": DEMO_OWNER_AND_APPROVER,
        "approval": True,
    }


def main(argv=None):
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "--walkthrough", action="store_true", help="wait for Enter, then show readable demo audit lines",
    )
    walkthrough = parser.parse_args(argv).walkthrough
    if walkthrough:
        print("Simulated demo ready. Press Enter to start or Ctrl+C to stop.")
        try:
            input()
        except KeyboardInterrupt:
            print("\nDemo stopped before any query.")
            return 130
        except EOFError:
            print("Demo stopped before any query.")
            return 1

    request = demo_metric_request()
    denied_request = {**request, "incident_id": "INC-602", "approval": False}
    audit = print_walkthrough_audit if walkthrough else print_json
    for demo_request in (request, denied_request):
        result = query_metrics(demo_request, audit=audit)
        if not walkthrough:
            print_json({"event": "result", "incident_id": demo_request["incident_id"], **result})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
