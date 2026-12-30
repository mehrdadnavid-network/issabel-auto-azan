# Issabel Auto Azan & Salavat

**An offline, configurable prayer-time announcement scheduler for Issabel / Asterisk.**

Project by **Mehrdad Navid** · [فارسی](docs/README.fa.md)

## Overview

Automatically calculate local solar noon and request an Azan announcement through an Asterisk paging group. A separate daily Salavat event defaults to 08:00. No online prayer-time API or external Python package is required.

```mermaid
flowchart LR
    C[Cron: every minute] --> P[Python scheduler]
    P --> N[Offline solar-noon calculation]
    P --> S[Daily Salavat schedule]
    N --> G[Duplicate guard]
    S --> G
    G --> B[Bash wrapper]
    B --> A[Asterisk CLI]
    A --> V[Configured paging group]
```

| Component | Purpose |
|---|---|
| Python | Solar-noon calculation, event scheduling, duplicate guard |
| Bash | Validated paging request |
| Asterisk / Issabel | Paging and playback |
| Cron | Periodic scheduler execution |

## Repository layout

- `scripts/check-dhuhr.py` — offline scheduler and preview
- `scripts/play-azan.sh`, `scripts/play-salavat.sh` — event entry points
- `scripts/paging.sh` — common Asterisk integration
- `config/` — example configuration and cron
- `tests/` — calculation unit tests
- `docs/README.fa.md` — Persian installation notes

## Quick start

1. Create an isolated **test** paging group in Issabel and verify it works manually. Place your own authorized recording files in the appropriate Asterisk sounds directory. No audio is distributed.
2. Copy `config/paging.conf.example` to `/etc/issabel-auto-azan/paging.conf`, enter the group and sound names. Restrict configuration write permissions to trusted administrators.
3. Preview the schedule and outgoing command. Use the Python interpreter appropriate for your host:

```bash
python3 scripts/check-dhuhr.py --print-times
bash scripts/play-azan.sh
bash scripts/play-salavat.sh
python3 -m unittest discover -s tests
```

4. Compare previewed solar-noon times against the locally approved prayer timetable; set `--correction` if appropriate. Ensure system time, timezone and tzdata are correct.
5. Only after an authorized test, use `bash scripts/play-azan.sh --execute` to request live paging. Confirm audible output with the intended endpoints. Deploy the scripts to `/opt/issabel-auto-azan`, provide the scheduler's user with approved Asterisk CLI and state-directory access, and adapt `config/cron.example` for that user. Review the cron output and keep backups of existing settings.

The scheduler runs only in the scheduled minute and records successful CLI requests in the state directory to prevent duplicate daily requests. A request is **not** proof of successful audio delivery; missed minutes are not replayed automatically.

## Configuration and compatibility

Defaults: Tehran longitude (51.389° E), IANA timezone `Asia/Tehran`, Salavat at 08:00; all are configurable from the command line. The calculation estimates apparent solar noon using the equation of time; it is not an authoritative religious calendar. Verify the offset, paging context, file paths, supported codecs, and permissions for your local PBX. Do not assume every Issabel version exposes the same dialplan.

The design includes the earlier Python/Bash/Asterisk workflow. This repository is a **sanitized reference implementation**, not a byte-for-byte export of a deployed server. Python 3 unit tests and shell dry runs cover the local calculation and command generation; legacy Python 2.7 syntax compatibility is intended but not runtime-tested. Live PBX integration must be tested in your environment.

## Author

**Mehrdad Navid** — [GitHub profile](https://github.com/mehrdadnavid-network).

No private infrastructure details, credentials, phone assignments or recordings are included. All rights reserved unless a separate license is supplied by the author.
