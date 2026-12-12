#!/usr/bin/env python3
"""
Automated Visual QA for Three.js Previs Studio (aligned with webapp-testing skill).

Starts `vite preview`, opens Previs Studio in headless Chromium via Playwright,
verifies zero console/page errors, checks 17 beats loaded, seeks to key tension
beats (B01 Hook, B08 Keycard, B12 Glitch, B16 Silence Drop, B17 Cosmic Hold),
and captures QA screenshots to `projects/signal_zero/qa/`.
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    previs_dir = root / "previs-studio"
    qa_dir = root / "projects" / "signal_zero" / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("WARN: playwright python package not installed; skipping headless browser QA.")
        return 0

    server = subprocess.Popen(
        ["npx", "vite", "preview", "--port", "4179", "--strictPort"],
        cwd=str(previs_dir),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    time.sleep(2.0)

    errors: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1280, "height": 720})
            page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)
            page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))

            page.goto("http://localhost:4179", wait_until="networkidle")
            page.wait_for_function("() => window.__PREVIS__ && window.__PREVIS__.getBeatCount() === 17", timeout=10000)

            beat_count = page.evaluate("() => window.__PREVIS__.getBeatCount()")
            print(f"[QA] Loaded beats: {beat_count}/17")

            checkpoints = [
                ("B01_hook", 1.0),
                ("B08_whip_keycard", 19.5),
                ("B12_glitch_marcus", 27.8),
                ("B16_silence_drop", 36.5),
                ("B17_cosmic_hold", 42.0),
            ]
            for label, sec in checkpoints:
                bid = page.evaluate(f"() => window.__PREVIS__.seek({sec})")
                page.wait_for_timeout(150)
                shot = qa_dir / f"previs_{label}.png"
                page.screenshot(path=str(shot))
                print(f"[QA] Captured {shot.name} (t={sec}s -> {bid})")

            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=5)

    if errors:
        print("QA FAILED — Console/Page errors detected:", file=sys.stderr)
        for e in errors:
            print("  -", e, file=sys.stderr)
        return 1

    print("[QA] PASS — 0 console errors, 17/17 beats verified, 5 screenshots saved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

