#!/usr/bin/env python3
"""System Health Monitoring Script.

Checks CPU, memory, disk usage and process count against thresholds and
writes alerts to the console and a log file. Uses only the standard library
(reads /proc, so Linux only).

Usage:
    python3 system_health.py [--cpu 80] [--mem 80] [--disk 80] [--procs 300]
                             [--interval 0] [--log health.log]
"""
import argparse
import logging
import os
import shutil
import time


def cpu_percent(sample=1.0):
    def read():
        with open("/proc/stat") as f:
            fields = [float(x) for x in f.readline().split()[1:]]
        idle = fields[3] + fields[4]
        return idle, sum(fields)

    idle1, total1 = read()
    time.sleep(sample)
    idle2, total2 = read()
    delta_total = total2 - total1
    return 100.0 * (1 - (idle2 - idle1) / delta_total) if delta_total else 0.0


def memory_percent():
    info = {}
    with open("/proc/meminfo") as f:
        for line in f:
            key, value = line.split(":")
            info[key] = int(value.split()[0])
    return 100.0 * (1 - info["MemAvailable"] / info["MemTotal"])


def disk_percent(path="/"):
    usage = shutil.disk_usage(path)
    return 100.0 * usage.used / usage.total


def process_count():
    return sum(1 for name in os.listdir("/proc") if name.isdigit())


def check_once(args, log):
    metrics = [
        ("CPU usage", cpu_percent(), args.cpu, "%"),
        ("Memory usage", memory_percent(), args.mem, "%"),
        ("Disk usage (/)", disk_percent(), args.disk, "%"),
        ("Running processes", float(process_count()), args.procs, ""),
    ]
    alerts = 0
    for name, value, limit, unit in metrics:
        if value > limit:
            log.warning("ALERT: %s is %.1f%s (threshold %s%s)", name, value, unit, limit, unit)
            alerts += 1
        else:
            log.info("OK: %s is %.1f%s (threshold %s%s)", name, value, unit, limit, unit)
    return alerts


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cpu", type=float, default=80)
    p.add_argument("--mem", type=float, default=80)
    p.add_argument("--disk", type=float, default=80)
    p.add_argument("--procs", type=float, default=300)
    p.add_argument("--interval", type=int, default=0, help="seconds between checks; 0 = run once")
    p.add_argument("--log", default="system_health.log")
    args = p.parse_args()

    log = logging.getLogger("health")
    log.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    for handler in (logging.StreamHandler(), logging.FileHandler(args.log)):
        handler.setFormatter(fmt)
        log.addHandler(handler)

    while True:
        alerts = check_once(args, log)
        if args.interval <= 0:
            raise SystemExit(1 if alerts else 0)
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
