#!/usr/bin/env python3
"""Drip-publish queued PSEO interview playbooks into docs/.

Moves N pages from data/pages_queue.json into data/pages_active.json and
rebuilds docs/, docs/sitemap.xml, docs/llms.txt, and root llms.txt.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ACTIVE_PATH = ROOT / "data" / "pages_active.json"
QUEUE_PATH = ROOT / "data" / "pages_queue.json"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--count", type=int, default=8, help="Number of queued playbooks to publish")
    ap.add_argument("--dry-run", action="store_true", help="Preview next batch without modifying files")
    args = ap.parse_args()

    active = json.loads(ACTIVE_PATH.read_text(encoding="utf-8"))
    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))

    if not queue or args.count <= 0:
        print("Queue is empty or count <= 0; nothing to drip.")
        return 0

    batch = queue[: args.count]
    remaining = queue[args.count :]

    if args.dry_run:
        print(f"[dry-run] Would publish {len(batch)} playbooks ({len(remaining)} left in queue):")
        for p in batch:
            print(f"  + {p['url_path']} ({p['title']} - vol {p['total_volume']})")
        return 0

    active.extend(batch)
    ACTIVE_PATH.write_text(json.dumps(active, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    QUEUE_PATH.write_text(json.dumps(remaining, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Published {len(batch)} new playbooks. Active total: {len(active)}, Queue left: {len(remaining)}.")

    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_site.py")], check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
