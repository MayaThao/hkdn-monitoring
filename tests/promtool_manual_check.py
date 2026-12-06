#!/usr/bin/env python3
"""Run Prometheus config and rule checks with promtool.

This script validates syntax and referenced configuration only. It does not run
alerts or verify Alertmanager/Telegram delivery. Missing prerequisites produce
Blocked/Not Run; no result is fabricated.
"""
from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import sys


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run promtool check config and check rules; save an evidence log."
    )
    parser.add_argument("--config", required=True, type=Path,
                        help="Path to the committed Prometheus YAML configuration.")
    parser.add_argument("--rules", required=True, nargs="+", type=Path,
                        help="One or more committed rule files loaded by that configuration.")
    parser.add_argument("--promtool", default="promtool",
                        help="promtool executable name or full path (default: promtool on PATH).")
    parser.add_argument("--log", type=Path,
                        help="Evidence log path (default: a timestamped file in the current directory).")
    return parser.parse_args()


def write_log(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as output:
        output.write("\n".join(lines).rstrip() + "\n")


def run_command(command: list[str], log: list[str]) -> int:
    log.append("$ " + subprocess.list2cmdline(command))
    result = subprocess.run(command, text=True, capture_output=True, check=False)
    if result.stdout:
        log.append(result.stdout.rstrip())
    if result.stderr:
        log.append(result.stderr.rstrip())
    log.append("Exit code: " + str(result.returncode))
    return result.returncode


def main() -> int:
    args = parse_args()
    started_at = datetime.now().astimezone()
    started = started_at.isoformat(timespec="seconds")
    log_path = args.log or Path("promtool-check-" + started_at.strftime("%Y%m%d-%H%M%S") + ".log")
    protected_inputs = [args.config.resolve(), *(item.resolve() for item in args.rules)]
    if log_path.resolve() in protected_inputs:
        print("Refusing to use a config or rule file as the log path.", file=sys.stderr)
        return 2
    log = [
        "Prometheus promtool manual validation",
        "Started: " + started,
        "Working directory: " + str(Path.cwd()),
        "Python: " + sys.version.split()[0],
        "Config: " + str(args.config),
        "Rules: " + ", ".join(str(item) for item in args.rules),
        "",
    ]

    executable = shutil.which(args.promtool)
    missing = []
    if executable is None:
        missing.append("promtool executable not found; install/use a version compatible with the project")
    if not args.config.is_file():
        missing.append("Prometheus config file does not exist: " + str(args.config))
    for rule in args.rules:
        if not rule.is_file():
            missing.append("Rule file does not exist: " + str(rule))

    if missing:
        log.append("Result: Blocked/Not Run")
        log.extend("Blocker: " + item for item in missing)
        print("Blocked/Not Run")
        for item in missing:
            print("- " + item)
        try:
            write_log(log_path, log)
            print("Log: " + str(log_path))
        except OSError as error:
            print("Could not write log: " + str(error), file=sys.stderr)
        return 2

    assert executable is not None
    revision = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                              text=True, capture_output=True, check=False)
    log.append("Repository commit: " + (revision.stdout.strip() if revision.returncode == 0 else "unavailable"))
    log.append("promtool version:")
    version_code = run_command([executable, "--version"], log)
    if version_code != 0:
        log.append("Result: Fail (could not read promtool version)")
        print("Fail: promtool --version returned a non-zero exit code.")
        try:
            write_log(log_path, log)
            print("Log: " + str(log_path))
        except OSError as error:
            print("Could not write log: " + str(error), file=sys.stderr)
        return 1

    failed = False
    config_path = str(args.config.resolve())
    log.append("")
    log.append("Check Prometheus configuration:")
    if run_command([executable, "check", "config", config_path], log) != 0:
        failed = True

    for rule in args.rules:
        log.append("")
        log.append("Check rule file: " + str(rule))
        if run_command([executable, "check", "rules", str(rule.resolve())], log) != 0:
            failed = True

    outcome = "Fail" if failed else "Pass"
    log.extend(["", "Result: " + outcome])
    print(outcome + ": promtool checks completed.")
    try:
        write_log(log_path, log)
        print("Log: " + str(log_path))
    except OSError as error:
        print("Could not write log: " + str(error), file=sys.stderr)
        return 1
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
