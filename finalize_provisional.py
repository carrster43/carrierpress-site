#!/usr/bin/env python3
"""Mark a provisional House name final once the Clerk's official list agrees.

The weekly builder writes officeholders.json from the Clerk's member file
before dated changes are reapplied. If that fresh list already names the
incoming member, the unofficial-list label comes off. If the Clerk still has
the old name, the label stays and the dated change is put back afterwards.
A different name is left provisional and is not guessed at.
"""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent
CHANGES = ROOT / "whoserves" / "data" / "changes.json"
LIVE = ROOT / "whoserves" / "data" / "officeholders.json"


def finalize() -> int:
    payload = json.loads(CHANGES.read_text(encoding="utf-8"))
    seats = json.loads(LIVE.read_text(encoding="utf-8")).get("seats") or {}
    cleared = 0
    for change in payload.get("changes") or []:
        if not change.get("provisional") or not str(change.get("seat") or "").startswith("rep:"):
            continue
        holders = seats.get(change["seat"]) or []
        names = [holder.get("name") or "" for holder in holders]
        if change.get("newName") and change["newName"] in names:
            change["provisional"] = False
            change["finalSource"] = "Clerk of the House official member list"
            cleared += 1
    if cleared:
        CHANGES.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("provisional House names marked final: %d" % cleared)
    return cleared


if __name__ == "__main__":
    finalize()
