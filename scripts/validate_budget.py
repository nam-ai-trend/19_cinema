#!/usr/bin/env python3
"""
Validate Entity Budget (<=2 chars, <=2 envs, <=4 objects) and Reference Chip
Soft Cap (<=40 chips total) for a Cinema project.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Entity Budget and Reference Chip cap.")
    parser.add_argument("--project-dir", required=True, help="Path to project directory")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    spec_path = project_dir / "master_sheets.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    limits = spec["budget_limits"]

    entity_counts = Counter(s["category"] for s in spec["sheets"])
    planned_chips = Counter()
    for s in spec["sheets"]:
        planned_chips[s["category"]] += len(s["chips"])

    chips_dir = project_dir / "assets" / "chips"
    actual_chips = list(chips_dir.rglob("*.png")) if chips_dir.exists() else []
    total_planned = sum(planned_chips.values())

    errors: list[str] = []
    warnings: list[str] = []

    if entity_counts["character"] > limits["max_characters"]:
        errors.append(f"Character entities {entity_counts['character']} > max {limits['max_characters']}")
    if entity_counts["environment"] > limits["max_environments"]:
        errors.append(f"Environment entities {entity_counts['environment']} > max {limits['max_environments']}")
    if entity_counts["object"] > limits["max_objects"]:
        errors.append(f"Object entities {entity_counts['object']} > max {limits['max_objects']}")
    if total_planned > limits["max_total_chips"]:
        errors.append(f"Planned Reference Chips {total_planned} > max {limits['max_total_chips']}")
    if len(actual_chips) > limits["max_total_chips"]:
        errors.append(f"Actual Reference Chips on disk {len(actual_chips)} > max {limits['max_total_chips']}")

    rec = limits.get("recommended_caps", {})
    for cat, cap in rec.items():
        if planned_chips[cat] > cap:
            warnings.append(f"Category '{cat}' planned chips ({planned_chips[cat]}) exceeds soft guide ({cap})")

    print("=== Entity Budget & Reference Chip Validation ===")
    print(f"Entities : char={entity_counts['character']}/{limits['max_characters']}, "
          f"env={entity_counts['environment']}/{limits['max_environments']}, "
          f"obj={entity_counts['object']}/{limits['max_objects']}")
    print(f"Planned  : {total_planned}/{limits['max_total_chips']} chips "
          f"(char={planned_chips['character']}, env={planned_chips['environment']}, obj={planned_chips['object']})")
    print(f"On disk  : {len(actual_chips)} PNG chips in {chips_dir}")

    for w in warnings:
        print(f"WARN : {w}")
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)

    if errors:
        return 1
    print("STATUS   : PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

