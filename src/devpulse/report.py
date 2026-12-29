"""Terminal and JSON report rendering."""

import json
from devpulse.models import ScanResult


SEVERITY_MARKS = {"critical": "!!!", "high": "!!", "medium": "!", "low": "-"}


def render_text(result: ScanResult) -> str:
    summary = result.to_dict()["summary"]
    lines = [
        "",
        "  DevPulse · Project Health Report",
        "  " + "─" * 34,
        f"  Health score: {result.score}/100",
        f"  Files scanned: {result.files_scanned}",
        f"  Scan time: {result.duration_seconds:.3f}s",
        "",
        "  Findings: " + ", ".join(f"{key} {value}" for key, value in summary.items()),
    ]
    if not result.findings:
        lines.extend(["", "  ✓ No findings. Your project passed the available checks."])
    else:
        lines.append("")
        for item in result.findings:
            location = item.path + (f":{item.line}" if item.line else "")
            lines.append(f"  {SEVERITY_MARKS.get(item.severity, '-')} [{item.severity.upper()}] {item.message}")
            lines.append(f"      {location}")
            if item.recommendation:
                lines.append(f"      Fix: {item.recommendation}")
    lines.append("")
    lines.append("  Note: heuristic checks can produce false positives and do not guarantee security.")
    return "\n".join(lines)


def render_json(result: ScanResult) -> str:
    return json.dumps(result.to_dict(), indent=2, ensure_ascii=False)
