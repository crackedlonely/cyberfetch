#!/usr/bin/env python3
"""cyberfetch - a cyberpunk system dashboard for your terminal.

Shows device, battery, network, storage, RAM and uptime in neon
colors with a glitch banner. Works in Termux and on Linux.
"""

import os
import re
import shutil
import socket
import subprocess
import sys
import time

# neon palette
PINK = "\033[38;5;201m"
CYAN = "\033[38;5;51m"
PURPLE = "\033[38;5;141m"
GREEN = "\033[38;5;46m"
DIM = "\033[38;5;240m"
BOLD = "\033[1m"
RESET = "\033[0m"

BANNER = r"""
  ██████╗██╗   ██╗██████╗ ███████╗██████╗
 ██╔════╝╚██╗ ██╔╝██╔══██╗██╔════╝██╔══██╗
 ██║      ╚████╔╝ ██████╔╝█████╗  ██████╔╝
 ██║       ╚██╔╝  ██╔══██╗██╔══╝  ██╔══██╗
 ╚██████╗   ██║   ██████╔╝███████╗██║  ██║
  ╚═════╝   ╚═╝   ╚═════╝ ╚══════╝╚═╝  ╚═╝  FETCH
"""


def run(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True,
                              text=True, timeout=5).stdout.strip()
    except Exception:
        return ""


def bar(pct, width=22):
    filled = int(width * max(0, min(100, pct)) / 100)
    color = GREEN if pct < 60 else (PURPLE if pct < 85 else PINK)
    return f"{color}{'█' * filled}{DIM}{'░' * (width - filled)}{RESET}"


def battery():
    out = run("termux-battery-status")
    m = re.search(r'"percentage":\s*(\d+)', out)
    s = re.search(r'"status":\s*"(\w+)"', out)
    if m:
        return int(m.group(1)), (s.group(1).lower() if s else "")
    for base in ("/sys/class/power_supply/BAT0", "/sys/class/power_supply/BAT1"):
        try:
            pct = int(open(f"{base}/capacity").read())
            status = open(f"{base}/status").read().strip().lower()
            return pct, status
        except Exception:
            pass
    return None, ""


def memory():
    try:
        info = {}
        for line in open("/proc/meminfo"):
            key, _, rest = line.partition(":")
            info[key] = int(rest.split()[0])  # kB
        total = info["MemTotal"] / 1048576
        used = (info["MemTotal"] - info.get("MemAvailable", 0)) / 1048576
        return used, total
    except Exception:
        return None, None


def uptime():
    try:
        secs = float(open("/proc/uptime").read().split()[0])
    except Exception:
        return ""
    d, rem = divmod(int(secs), 86400)
    h, rem = divmod(rem, 3600)
    m = rem // 60
    return " ".join(p for p in (f"{d}d" if d else "", f"{h}h" if h else "", f"{m}m") if p)


def device():
    model = run("getprop ro.product.model")
    android = run("getprop ro.build.version.release")
    if model:
        return f"{model}" + (f" · Android {android}" if android else "")
    return run("uname -srm") or sys.platform


def ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        addr = s.getsockname()[0]
        s.close()
        return addr
    except Exception:
        return "offline"


def row(label, value):
    print(f"  {CYAN}{label:<9}{RESET} {value}")


def main():
    print(f"{PINK}{BOLD}{BANNER}{RESET}")
    row("DEVICE", f"{BOLD}{device()}{RESET}")
    row("USER", f"{os.getenv('USER', 'ghost')}@{socket.gethostname()}")
    row("UPTIME", uptime() or "—")
    row("IP", ip())

    pct, status = battery()
    if pct is not None:
        row("BATTERY", f"{bar(pct)} {pct}% {DIM}{status}{RESET}")

    used, total = memory()
    if total:
        row("RAM", f"{bar(used / total * 100)} {used:.1f}/{total:.1f} GB")

    disk = shutil.disk_usage(os.path.expanduser("~"))
    row("STORAGE", f"{bar(disk.used / disk.total * 100)} "
                   f"{disk.used/1e9:.0f}/{disk.total/1e9:.0f} GB")

    print(f"\n  {DIM}// stay faceless. {time.strftime('%H:%M')} Tehran{RESET}\n")


def free_cache():
    """Drop caches we are allowed to drop and report RAM before/after."""
    used_before, total = memory()
    # clear Termux/apt package caches and python bytecode caches
    run("apt-get clean 2>/dev/null; rm -rf ~/.cache/pip ~/.cache/* 2>/dev/null")
    run("find ~ -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null")
    # ask the kernel to drop page cache (works when permitted)
    run("sync; echo 3 > /proc/sys/vm/drop_caches 2>/dev/null")
    used_after, _ = memory()
    print(f"{PINK}{BOLD}  CACHE PURGED{RESET}")
    if total:
        print(f"  {CYAN}RAM{RESET} {used_before:.1f} GB -> {used_after:.1f} GB "
              f"{DIM}(of {total:.1f} GB){RESET}")
    print(f"  {DIM}// android refills cache on purpose; this is a reset, not a boost.{RESET}\n")


if __name__ == "__main__":
    if "--free" in sys.argv:
        free_cache()
    else:
        main()

