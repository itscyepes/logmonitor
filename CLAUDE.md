# Log Monitor — CLAUDE.md

## Project Overview

A real-time log monitoring and alerting tool built with Bash and Python 3. It tails a log file, detects anomalies and error patterns via configurable rules, and prints formatted alerts to the terminal. No external frameworks or third-party packages — standard library only.

## File Structure

```
log-monitor/
├── CLAUDE.md
├── monitor.sh          # Entry point: wraps the Python watcher, handles signals
├── watcher.py          # Core watcher: tails the log file, feeds lines to the detector
├── detector.py         # Pattern matching and anomaly detection logic
├── alerter.py          # Formats and prints alerts to stdout/stderr
├── patterns.conf       # Plain-text rule definitions (regex patterns + severity levels)
└── tests/
    ├── test_detector.py
    └── test_alerter.py
```

## Key Commands

```bash
# Start monitoring a log file
./monitor.sh /var/log/syslog

# Run with a custom patterns file
./monitor.sh -p patterns.conf /var/log/app.log

# Run the Python watcher directly
python3 watcher.py /var/log/app.log

# Run tests
python3 -m unittest discover tests/
```

## Coding Conventions

- **Python version**: 3.10+. Use built-in types for annotations (`list`, `dict`, `tuple`), not `typing`.
- **No external dependencies**: standard library only (`re`, `sys`, `argparse`, `subprocess`, etc.).
- **Executable scripts**: all `.sh` and `.py` entry-point scripts must have a shebang and `chmod +x`.
  - Python: `#!/usr/bin/env python3`
  - Bash: `#!/usr/bin/env bash`
- **Modularity**: each Python file has a single responsibility. Do not mix detection logic with I/O or alerting.
- **Error handling**: fail loudly at startup (bad file path, bad config). During watch loop, log errors and continue rather than crashing.
- **Patterns config**: one rule per line in `patterns.conf`, format: `SEVERITY|REGEX`. Lines starting with `#` are comments.
- **Alerts**: always printed to stderr so stdout can be piped or redirected cleanly.
- **No global state**: pass configuration and state explicitly between functions/modules.
- **Tests**: use `unittest`. Each module gets a corresponding `tests/test_<module>.py`. Mock file I/O; do not rely on real log files in tests.
- **Bash scripts**: use `set -euo pipefail` at the top. Quote all variables. Prefer `[[ ]]` over `[ ]`.
