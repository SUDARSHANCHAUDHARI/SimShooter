#!/usr/bin/env python3
"""
sim_shooter.py — SimShooter (SudarshanTechLabs)

Boots an iOS simulator, optionally launches an app, and captures screenshots to a folder
(feeds ShotFramer). Manual navigation between shots; press Enter to grab each. Stdlib only.

Usage:
  python3 sim_shooter.py --device "iPhone 17 Pro" [--bundle com.you.app] [--out DIR] [--shots 5]
  python3 sim_shooter.py --about
"""
import sys
import time
import argparse
import subprocess
from pathlib import Path
from datetime import datetime

ABOUT = ("\n  SimShooter v1.0\n  Author:  Sudarshan Chaudhari\n  Company: SudarshanTechLabs\n"
         "  © 2026 SudarshanTechLabs. MIT License.\n  sunny.sudarshan@gmail.com\n")


def fail(msg: str, r=None):
    detail = (r.stderr or "").strip() if r is not None else ""
    print(f"  ✗ {msg}" + (f": {detail}" if detail else ""), file=sys.stderr)
    sys.exit(1)


def sim(*args, **kw):
    try:
        return subprocess.run(["xcrun", "simctl", *args], capture_output=True, text=True, **kw)
    except FileNotFoundError:
        fail("xcrun not found (install Xcode and its command line tools)")


def unique_path(out: Path, i: int) -> Path:
    stem = f"shot-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{i}"
    path, n = out / f"{stem}.png", 2
    while path.exists():
        path, n = out / f"{stem}-{n}.png", n + 1
    return path


def udid_for(name: str):
    import json
    r = sim("list", "devices", "available", "--json")
    if r.returncode != 0:
        fail("simctl list failed", r)
    try:
        data = json.loads(r.stdout).get("devices", {})
    except ValueError:
        fail("simctl list returned invalid JSON")
    for lst in data.values():
        for d in lst:
            if d.get("name") == name:
                return d.get("udid"), d.get("state")
    return None, None


def show_simulator():
    # Xcode 27 replaced Simulator.app with DeviceHub.app
    for app in ("Simulator", "DeviceHub"):
        if subprocess.run(["open", "-a", app], capture_output=True).returncode == 0:
            return
    print("  note: could not open the simulator window; the simulator still runs in the background")


def main():
    if "--about" in sys.argv:
        print(ABOUT); return
    ap = argparse.ArgumentParser(description="SimShooter — boot sim + capture screenshots")
    ap.add_argument("--device", required=True)
    ap.add_argument("--bundle", default="")
    ap.add_argument("--out", default=str(Path.home() / "Documents" / "SimShots"))
    ap.add_argument("--shots", type=int, default=1)
    a = ap.parse_args()
    if a.shots < 1:
        ap.error("--shots must be 1 or more")

    udid, state = udid_for(a.device)
    if not udid:
        print(f"device not found: {a.device}"); sys.exit(1)
    if state != "Booted":
        r = sim("boot", udid)
        if r.returncode != 0:
            fail(f"could not boot {a.device}", r)
    show_simulator()
    r = sim("bootstatus", udid)  # waits until the device has finished booting
    if r.returncode != 0:
        fail(f"{a.device} did not finish booting", r)
    if a.bundle:
        r = sim("launch", udid, a.bundle)
        if r.returncode != 0:
            fail(f"could not launch {a.bundle}", r)
        time.sleep(3)

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    taken = 0
    for i in range(1, a.shots + 1):
        if a.shots > 1:
            input(f"  navigate to screen {i}/{a.shots}, then press Enter to capture… ")
        path = unique_path(out, i)
        r = sim("io", udid, "screenshot", str(path))
        if r.returncode == 0 and path.exists():
            taken += 1
            print(f"  ✓ {path}")
        else:
            detail = (r.stderr or "").strip()
            print(f"  ✗ screenshot {i} failed" + (f": {detail}" if detail else ""), file=sys.stderr)
    print(f"\n  {taken}/{a.shots} screenshot(s) → {out}  (feed to ShotFramer)")
    if taken < a.shots:
        sys.exit(1)


if __name__ == "__main__":
    main()
