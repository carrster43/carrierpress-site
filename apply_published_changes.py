#!/usr/bin/env python3
"""
Re-apply dated Who Serves changes after the weekly source refresh.

The weekly builder copies Open States and Congress as they stand, with no
effective dates. This step runs after that write and before the officials
pages are rebuilt. It does not edit changes.json.

  before a change's instant  keep the old name, even if the source already
                             lists the successor
  at and after that instant  write the new name, or a vacancy
  a recorded vacancy the source omitted is put back

County seats are not in officeholders.json. They stay in changes.json and
are applied by the app at lookup.
"""
from __future__ import annotations

import json
import pathlib
from datetime import datetime, timezone

import whoserves_changes as wc

ROOT = pathlib.Path(__file__).resolve().parent
LIVE = ROOT / "whoserves" / "data" / "officeholders.json"
MIRROR = ROOT / "homerule" / "data" / "officeholders.json"


def apply(now: datetime | None = None) -> bool:
    now = now or datetime.now(timezone.utc)
    changes = wc.load_changes()
    payload = json.loads(LIVE.read_text(encoding="utf-8"))
    seats = payload["seats"]
    dirty = False
    for change in changes:
        seat = change["seat"]
        if seat.startswith("county:") or seat.startswith("statewide:") or seat.startswith("us:") or seat.startswith("ms:"):
            continue
        holders = list(seats.get(seat) or [])
        resolved = wc.resolve_seat_holders(holders, seat, now, changes)
        if change.get("vacant") and wc.is_effective(change, now) and not change.get("current"):
            # A vacancy record has no end date. Once the source names a
            # successor, keep that person instead of forcing the seat empty.
            named = [h for h in holders if h.get("name") and not h.get("vacant")]
            if not named:
                resolved = [{"vacant": True, "src": (holders[0].get("src") if holders else "openstates")}]
        if change.get("current") and change.get("vacant"):
            # Keep the vacancy only while the source still shows the old
            # holder or nobody. A later, different name is left alone.
            names = [h.get("name") or "" for h in holders]
            if any(n and n not in (change.get("oldName") or "", change.get("newName") or "") for n in names):
                resolved = holders
        if resolved != holders:
            seats[seat] = resolved
            dirty = True
    if not dirty:
        print("dated changes: published seats already match")
        return False
    text = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    LIVE.write_text(text, encoding="utf-8")
    if MIRROR.exists():
        MIRROR.write_text(text, encoding="utf-8")
    print("dated changes: published seats updated")
    return True


if __name__ == "__main__":
    apply()
