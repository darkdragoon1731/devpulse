"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from devpulse import __version__
from devpulse.report import render_json, render_text
from devpulse.scanner import scan_project


SEVERITY_ORDER = ("low", "medium", "high", "critical")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="devpulse",
        description="Scan a project for dependency, security, configuration, and code-quality issues.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Project directory to scan (default: current directory)")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Report format")
    parser.add_argument("--output", type=Path, help="Write report to this file instead of stdout")
    parser.add_argument("--fail-on", choices=SEVERITY_ORDER, help="Exit with code 1 if a finding at or above this severity exists")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = scan_project(args.path)
    except (OSError, ValueError) as error:
        print(f"devpulse: {error}", file=sys.stderr)
        return 2

    output = render_json(result) if args.format == "json" else render_text(result)
    if args.output:
        try:
            args.output.write_text(output + "\n", encoding="utf-8")
        except OSError as error:
            print(f"devpulse: could not write report: {error}", file=sys.stderr)
            return 2
    else:
        print(output)

    if args.fail_on:
        threshold = SEVERITY_ORDER.index(args.fail_on)
        if any(SEVERITY_ORDER.index(item.severity) >= threshold for item in result.findings):
            return 1
    return 0
