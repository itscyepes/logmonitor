#!/usr/bin/env python3
"""Tail a log file in real time and alert on WARNING, ERROR, and CRITICAL lines."""

import argparse
import re
import sys
import time
from datetime import datetime

ALERT_LEVELS = {"ERROR", "CRITICAL", "WARNING"}
LEVEL_PATTERN = re.compile(r"\[(ERROR|CRITICAL|WARNING|INFO)\]")

COLORS = {
    "ERROR":    "\033[1;31m",  # bold red
    "CRITICAL": "\033[1;35m",  # bold magenta
    "WARNING":  "\033[1;33m",  # bold yellow
    "RESET":    "\033[0m",
    "BOLD":     "\033[1m",
}


def extract_level(line):
    match = LEVEL_PATTERN.search(line)
    return match.group(1) if match else None


def format_alert(line, level):
    color = COLORS.get(level, "")
    reset = COLORS["RESET"]
    detected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return (
        f"{color}{'=' * 60}{reset}\n"
        f"{color}[ALERT] {level} detected at {detected_at}{reset}\n"
        f"  {line.rstrip()}\n"
        f"{color}{'=' * 60}{reset}"
    )


def tail(path):
    """Open a file and yield new lines as they are appended."""
    with open(path) as f:
        f.seek(0, 2)  # jump to end of file
        while True:
            line = f.readline()
            if line:
                yield line
            else:
                time.sleep(0.1)


def print_summary(stats):
    bold  = COLORS["BOLD"]
    red   = COLORS["ERROR"]
    yellow = COLORS["WARNING"]
    reset = COLORS["RESET"]

    print(f"\n{bold}{'─' * 60}{reset}", file=sys.stderr)
    print(f"{bold}Session Summary{reset}", file=sys.stderr)
    print(f"{bold}{'─' * 60}{reset}", file=sys.stderr)
    print(f"  Total lines read : {stats['total']}", file=sys.stderr)
    print(f"  {red}Errors found     : {stats['errors']}{reset}", file=sys.stderr)
    print(f"  {yellow}Warnings found   : {stats['warnings']}{reset}", file=sys.stderr)

    if stats["last_error"]:
        print(f"\n  {bold}Most recent error:{reset}", file=sys.stderr)
        print(f"    {stats['last_error'].rstrip()}", file=sys.stderr)
    else:
        print(f"\n  Most recent error: none", file=sys.stderr)

    print(f"{bold}{'─' * 60}{reset}", file=sys.stderr)


def monitor(path):
    stats = {"total": 0, "errors": 0, "warnings": 0, "last_error": None}

    print(f"Monitoring {path!r} — press Ctrl+C to stop.", file=sys.stderr)
    try:
        for line in tail(path):
            stats["total"] += 1
            level = extract_level(line)

            if level in ALERT_LEVELS:
                if level == "WARNING":
                    stats["warnings"] += 1
                else:
                    stats["errors"] += 1
                    stats["last_error"] = line
                print(format_alert(line, level), file=sys.stderr)
    except KeyboardInterrupt:
        print("\nMonitoring stopped.", file=sys.stderr)
        print_summary(stats)


def main():
    parser = argparse.ArgumentParser(description="Tail a log file and alert on ERROR/CRITICAL lines.")
    parser.add_argument("logfile", nargs="?", default="app.log", help="Log file to monitor (default: app.log)")
    args = parser.parse_args()

    try:
        monitor(args.logfile)
    except FileNotFoundError:
        print(f"error: file not found: {args.logfile}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
