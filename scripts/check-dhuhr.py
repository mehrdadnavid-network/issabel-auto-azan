#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Offline solar-noon scheduler. Project by Mehrdad Navid."""
from __future__ import print_function
import argparse
import datetime
import fcntl
import math
import os
import subprocess
import sys
import time

def solar_noon_minutes(day, longitude, utc_offset_hours, correction=0):
    """Approximate local apparent solar noon; east longitude is positive."""
    days = 366 if (day.year % 4 == 0 and
                   (day.year % 100 != 0 or day.year % 400 == 0)) else 365
    gamma = 2.0 * math.pi / days * (day.timetuple().tm_yday - 1)
    eot = 229.18 * (0.000075 + 0.001868 * math.cos(gamma)
                   - 0.032077 * math.sin(gamma)
                   - 0.014615 * math.cos(2 * gamma)
                   - 0.040849 * math.sin(2 * gamma))
    return int(math.floor(720 - 4 * longitude - eot
                          + 60 * utc_offset_hours + correction + 0.5)) % 1440

def hhmm(minutes):
    return "%02d:%02d" % divmod(minutes, 60)

def parse_hhmm(value):
    h, m = [int(x) for x in value.split(":")]
    if not 0 <= h < 24 or not 0 <= m < 60:
        raise ValueError("Invalid time")
    return 60 * h + m

def local_offset(day):
    stamp = time.mktime((day.year, day.month, day.day, 12, 0, 0, 0, 0, -1))
    return -(time.altzone if time.localtime(stamp).tm_isdst > 0 else time.timezone) / 3600.0

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--longitude", type=float, default=51.3890)
    p.add_argument("--timezone", default="Asia/Tehran")
    p.add_argument("--correction", type=int, default=0, help="Local approved offset in minutes")
    p.add_argument("--salavat-time", default="08:00")
    p.add_argument("--state-dir", default="/var/lib/issabel-auto-azan")
    p.add_argument("--print-times", action="store_true")
    p.add_argument("--date", help="YYYY-MM-DD; preview only")
    p.add_argument("--execute", action="store_true", help="Allow live paging")
    a = p.parse_args()
    if not -180 <= a.longitude <= 180:
        p.error("longitude must be between -180 and 180")
    if not os.path.isfile(os.path.join("/usr/share/zoneinfo", a.timezone)) or a.timezone.startswith("/") or ".." in a.timezone.split("/"):
        p.error("use an installed IANA timezone")
    os.environ["TZ"] = a.timezone
    time.tzset()
    now = datetime.datetime.now()
    if a.date and not a.print_times:
        p.error("--date is for preview only")
    day = datetime.datetime.strptime(a.date, "%Y-%m-%d").date() if a.date else now.date()
    noon = solar_noon_minutes(day, a.longitude, local_offset(day), a.correction)
    morning = parse_hhmm(a.salavat_time)
    if a.print_times:
        print("%s | Azan %s | Salavat %s | %s" % (day, hhmm(noon), hhmm(morning), a.timezone))
        return 0
    minute = now.hour * 60 + now.minute
    events = [("azan", noon), ("salavat", morning)]
    due = [name for name, value in events if minute == value]
    if not due:
        return 0
    if not a.execute:
        print("Preview only: " + ", ".join(due))
        return 0
    if not os.path.isdir(a.state_dir):
        os.makedirs(a.state_dir, 0o750)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(a.state_dir, ".lock"), "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        for name in due:
            marker = os.path.join(a.state_dir, name + "-" + day.isoformat())
            if os.path.exists(marker):
                continue
            ret = subprocess.call(["/bin/bash", os.path.join(here, "play-" + name + ".sh"), "--execute"])
            if ret:
                print("Paging request failed: " + name, file=sys.stderr)
                return ret
            with open(marker, "w") as done:
                done.write(now.isoformat() + "\n")
    return 0

if __name__ == "__main__":
    sys.exit(main())
