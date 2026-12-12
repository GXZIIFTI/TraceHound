"""Print actual audit and result records for simulated monitoring decisions."""

from argparse import ArgumentParser

from agent.hw6_slice import demo_metric_request, print_json, query_metrics
from agent.log_queries import query_logs


def run_examples(tool, request, refused_incident):
    for example in (request, {**request, "incident_id": refused_incident, "approval": False}):
        result = tool(example, audit=print_json)
        print_json({
            "event": "result", "incident_id": example["incident_id"],
            "action": tool.__name__, "simulated": True, **result,
        })


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--logs-only", action="store_true", help="run only the two log examples")
    args = parser.parse_args()

    request = demo_metric_request()
    if not args.logs_only:
        run_examples(query_metrics, request, "INC-602")
    log_request = {
        **request, "incident_id": "INC-603", "service": "dependency-service",
        "severity": "ERROR", "reason": "incident_triage",
    }
    del log_request["metric"]
    run_examples(query_logs, log_request, "INC-604")


if __name__ == "__main__":
    main()
