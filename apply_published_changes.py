#!/usr/bin/env python3
"""
Re-apply dated Who Serves changes after a source refresh or a hand edit.

The weekly builder copies Open States and Congress as they stand, with no
effective dates. Statewide names are hand-maintained. This step puts each
recorded change back on the correct side of its instant. It does not edit
changes.json.

  before a change's instant  keep the old name, even if the file already
                             lists the successor
  at and after that instant  write the new name, or a vacancy
  a current correction       stays until the file names a later, different holder
  a recorded vacancy the source omitted is put back only while the seat is
                             still empty

County seats are not in these files. They stay in changes.json and are
applied by the app at lookup.
"""
from __future__ import annotations

import json
import os
import pathlib
import tempfile
from datetime import datetime, timezone

import whoserves_changes as wc

ROOT = pathlib.Path(__file__).resolve().parent
LIVE = ROOT / "whoserves" / "data" / "officeholders.json"
MIRROR = ROOT / "homerule" / "data" / "officeholders.json"
STATEWIDE = ROOT / "whoserves" / "data" / "statewide.json"


def write_atomic(path: pathlib.Path, text: str) -> None:
    """Replace `path` in one rename, so a crash cannot leave a half-written file."""
    path = pathlib.Path(path)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except Exception:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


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
            named = [h for h in holders if h.get("name") and not h.get("vacant")]
            if not named:
                resolved = [{"vacant": True, "src": (holders[0].get("src") if holders else "openstates")}]
        if change.get("current") and change.get("vacant"):
            names = [h.get("name") or "" for h in holders]
            if any(n and n not in (change.get("oldName") or "", change.get("newName") or "") for n in names):
                resolved = holders
        if resolved != holders:
            seats[seat] = resolved
            dirty = True
    statewide_dirty = apply_statewide(changes, now)
    if dirty:
        text = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
        write_atomic(LIVE, text)
        if MIRROR.exists():
            write_atomic(MIRROR, text)
    if not dirty and not statewide_dirty:
        print("dated changes: published seats already match")
        return False
    print("dated changes: published seats updated")
    return True


def apply_statewide(changes: list[dict], now: datetime) -> bool:
    if not STATEWIDE.exists():
        return False
    payload = json.loads(STATEWIDE.read_text(encoding="utf-8"))
    dirty = False
    for change in changes:
        seat = change.get("seat") or ""
        if not seat.startswith("statewide:"):
            continue
        _, state, key = seat.split(":", 2)
        rows = payload.setdefault("states", {}).setdefault(state, [])
        row = next((item for item in rows if item.get("key") == key), None)
        vacancies = payload.setdefault("vacant", {}).setdefault(state, [])
        current = ""
        if row and isinstance(row.get("holder"), dict):
            current = row["holder"].get("name") or ""
        if change.get("current") and current and current not in (change.get("oldName") or "", change.get("newName") or ""):
            continue
        wanted = change["newName"] if wc.is_effective(change, now) else change["oldName"]
        vacant_now = any(item.get("key") == key for item in vacancies) and not current
        if wanted:
            if current == wanted and not vacant_now:
                continue
            if row is None:
                row = {
                    "key": key,
                    "sourceUrl": change["sourceUrl"],
                    "sourcePublisher": change.get("place") or state.upper(),
                    "verifiedAt": now.date().isoformat(),
                }
                rows.append(row)
            kept = row.get("holder") if isinstance(row.get("holder"), dict) and row["holder"].get("name") == wanted else None
            row["holder"] = kept or {"name": wanted}
            row["sourceUrl"] = change["sourceUrl"]
            if not row.get("sourcePublisher"):
                # The live app refuses the whole statewide file if any row
                # lacks a publisher. A row filled from a vacancy never had one.
                sibling = next((item.get("sourcePublisher") for item in rows if item.get("sourcePublisher")), None)
                row["sourcePublisher"] = sibling or change.get("place") or state.upper()
            payload["vacant"][state] = [item for item in vacancies if item.get("key") != key]
            if not payload["vacant"][state]:
                payload["vacant"].pop(state, None)
            dirty = True
        else:
            if vacant_now and not current:
                continue
            if row and row.get("holder"):
                row.pop("holder", None)
            if not any(item.get("key") == key for item in payload.get("vacant", {}).get(state, [])):
                payload.setdefault("vacant", {}).setdefault(state, []).append({
                    "key": key,
                    "sourceUrl": change["sourceUrl"],
                    "sourcePublisher": (row or {}).get("sourcePublisher") or state.upper(),
                    "verifiedAt": (row or {}).get("verifiedAt") or now.date().isoformat(),
                    "note": "Vacant.",
                })
            dirty = True
    if dirty:
        write_atomic(STATEWIDE, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    return dirty


if __name__ == "__main__":
    apply()
