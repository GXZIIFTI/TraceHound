"""Shared authorization, execution, and audit for simulated monitoring reads."""

from datetime import datetime, timedelta, timezone
import re


DEMO_OPERATOR = "demo-operator"
DEMO_OWNER_AND_APPROVER = "Ifti Mahmood Gazi"
DEMO_EXECUTION_IDENTITY = "tracehound-demo-readonly"
SERVICES = ("api-service", "dependency-service")
REASONS = ("http_errors", "high_latency", "resource_usage", "incident_triage")
INCIDENT_ID = re.compile(r"INC-[0-9]{3,8}")
SERVICE_ID = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*-service")
TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]{1,6})?)?"
    r"(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])"
)
MAX_WINDOW = timedelta(minutes=15)


def parse_timestamp(value):
    """Parse an explicitly zoned timestamp and normalize it to UTC."""
    if not isinstance(value, str) or not TIMESTAMP.fullmatch(value) or value.endswith("-00:00"):
        raise ValueError("An explicit, known UTC offset is required.")
    return datetime.fromisoformat(value).astimezone(timezone.utc)


def authorize(request, *, selector, allowed):
    """Return the authorization decision, message, and validated window."""
    # These identities and flags are demo fixtures. Only a named human yes opens the gate.
    if request.get("owner") != DEMO_OWNER_AND_APPROVER:
        return "REFUSED", "Supply the known monitoring owner.", None
    if request.get("requester") != DEMO_OPERATOR or request.get("permission") is not True:
        return "REFUSED", "Verified requester permission is required.", None
    if request.get("approval") is False:
        return "REFUSED", "The human approver denied the request.", None
    if request.get("approved_by") != DEMO_OWNER_AND_APPROVER or request.get("approval") is not True:
        return "REFUSED", "Explicit approval from the named human approver is required.", None

    service = request.get("service")
    if not isinstance(service, str) or service not in SERVICES:
        missing_service = service is None or (isinstance(service, str) and not service.strip())
        # The existing metrics interface also requests clarification for shorthand names.
        metric_shorthand = selector == "metric" and (
            not isinstance(service, str) or not SERVICE_ID.fullmatch(service)
        )
        if missing_service or metric_shorthand:
            return "CLARIFICATION_REQUIRED", "Specify api-service or dependency-service.", None
        return "REFUSED", "The requested service is outside the demo scope.", None
    selection = request.get(selector)
    if not isinstance(selection, str) or not selection.strip():
        options = f"{', '.join(allowed[:-1])}, or {allowed[-1]}"
        return "CLARIFICATION_REQUIRED", f"Specify {options}.", None
    if selection not in allowed:
        return "REFUSED", f"The requested {selector} is outside the demo scope.", None
    incident_id = request.get("incident_id")
    if not isinstance(incident_id, str) or not INCIDENT_ID.fullmatch(incident_id):
        return "CLARIFICATION_REQUIRED", "Specify an incident ID such as INC-001.", None
    if request.get("reason") not in REASONS:
        return "CLARIFICATION_REQUIRED", "Specify a supported incident reason code.", None

    try:
        start = parse_timestamp(request.get("start_time"))
        end = parse_timestamp(request.get("end_time"))
    except (ValueError, OverflowError):
        return "CLARIFICATION_REQUIRED", "Supply ISO 8601 start and end times with explicit UTC offsets.", None
    if not timedelta(0) < end - start <= MAX_WINDOW:
        return "REFUSED", "The end must follow the start by at most 15 minutes.", None
    return "ALLOWED", None, (start, end)


def run_monitoring_query(request, *, audit, backend, action, selector, allowed):
    """Gate the backend call and record every request through the supplied audit sink."""
    request = dict(request)
    decision, error, window = authorize(request, selector=selector, allowed=allowed)
    result = {
        "status": decision, "execution": "skipped", "tool_attempts": 0,
        "observations": None, "error": error, "tool_errors": [],
    }
    if decision == "ALLOWED":
        for attempt in (1, 2):
            result["tool_attempts"] = attempt
            try:
                result["observations"] = backend(request["service"], request[selector], *window)
            except TimeoutError:
                result["tool_errors"].append("timeout")
                # A timeout can be transient. The same approved read gets one retry.
                if attempt == 1:
                    continue
                result.update(status="TOOL_ERROR", execution="failed", error="Monitoring timed out twice.")
            except Exception:
                # Only fixed error messages reach the result and audit record.
                result["tool_errors"].append("backend_error")
                result.update(status="TOOL_ERROR", execution="failed", error="Monitoring read failed.")
            else:
                result["execution"] = "succeeded"
            break

    # Use the validated UTC window and allowlisted request metadata in the audit log.
    incident_id = request.get("incident_id")
    audit({
        "event": "audit",
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "simulated": True,
        "incident_id": incident_id if isinstance(incident_id, str) and INCIDENT_ID.fullmatch(incident_id) else None,
        "requester": audit_value(request, "requester", (DEMO_OPERATOR,)),
        "action": action,
        "reason": audit_value(request, "reason", REASONS),
        "owner": audit_value(request, "owner", (DEMO_OWNER_AND_APPROVER,)),
        "approved_by": audit_value(request, "approved_by", (DEMO_OWNER_AND_APPROVER,)),
        "approval": request.get("approval") if isinstance(request.get("approval"), bool) else None,
        "service": audit_value(request, "service", SERVICES),
        selector: audit_value(request, selector, allowed),
        "query_start_utc": window[0].isoformat() if window is not None else None,
        "query_end_utc": window[1].isoformat() if window is not None else None,
        "execution_identity": DEMO_EXECUTION_IDENTITY if result["tool_attempts"] else None,
        "authorization": decision,
        "outcome": result["status"],
        "execution": result["execution"],
        "tool_attempts": result["tool_attempts"],
        "error": result["error"],
        "tool_errors": result["tool_errors"],
    })
    return result


def audit_value(request, field, allowed):
    value = request.get(field)
    if value is None:
        return None
    return value if isinstance(value, str) and value in allowed else "[redacted]"
