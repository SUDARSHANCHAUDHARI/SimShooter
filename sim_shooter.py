#!/usr/bin/env python3
"""
sim_shooter.py — SimShooter (SudarshanTechLabs)   [UNVERIFIED — test on your Mac]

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
         "  © 2026 SudarshanTechLabs. All rights reserved.\n  sunny.sudarshan@gmail.com\n")


def sim(*args, **kw):
    return subprocess.run(["xcrun", "simctl", *args], capture_output=True, text=True, **kw)


def udid_for(name: str):
    import json
    data = json.loads(sim("list", "devices", "available", "--json").stdout).get("devices", {})
    for lst in data.values():
        for d in lst:
            if d.get("name") == name:
                return d.get("udid"), d.get("state")
    return None, None


def main():
    if "--about" in sys.argv:
        print(ABOUT); return
    ap = argparse.ArgumentParser(description="SimShooter — boot sim + capture screenshots")
    ap.add_argument("--device", required=True)
    ap.add_argument("--bundle", default="")
    ap.add_argument("--out", default=str(Path.home() / "Documents" / "SimShots"))
    ap.add_argument("--shots", type=int, default=1)
    a = ap.parse_args()

    udid, state = udid_for(a.device)
    if not udid:
        print(f"device not found: {a.device}"); sys.exit(1)
    if state != "Booted":
        sim("boot", udid)
    subprocess.run(["open", "-a", "Simulator"], check=False)
    time.sleep(6)
    if a.bundle:
        sim("launch", udid, a.bundle)
        time.sleep(3)

    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for i in range(1, a.shots + 1):
        if a.shots > 1:
            input(f"  navigate to screen {i}/{a.shots}, then press Enter to capture… ")
        path = out / f"shot-{datetime.now().strftime('%H%M%S')}-{i}.png"
        sim("io", udid, "screenshot", str(path))
        print(f"  ✓ {path}")
    print(f"\n  {a.shots} screenshot(s) → {out}  (feed to ShotFramer)")


if __name__ == "__main__":
    main()
