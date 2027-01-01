#!/usr/bin/env python3
"""Publish dated Who Serves changes into the files the live app already fetches.

The live web app does not read changes.json. It accepts officeholders.json and
statewide.json only when the date stamp is strictly later than the copy it
already has, and it checks at most once a day. A stamp is a calendar date, so
two publishes on the same UTC day cannot both be accepted, and a stamp more
than two days ahead is refused.

This job therefore waits until every recorded change due on the current UTC
date has come due, then writes all of them together. The stamp is that UTC
date. It is never set ahead of the clock. A later change on the same UTC day
is included in that one file, so a device that checks once still receives it.

A change is never written before its own instant. County seats are not in
these two files; the live app keeps county names in its bundle.

    python3 publish_due_changes.py              # use the real clock
    python3 publish_due_changes.py --now 2027-01-01T17:05:00Z
"""
from __future__ import annotations

import argparse
import json
import pathlib
from datetime import datetime, timezone

import apply_published_changes as apc
import whoserves_changes as wc

ROOT = pathlib.Path(__file__).resolve().parent
# 20th Amendment: the new Congress starts at noon on 3 January. Eastern is the
# assumption already recorded on the congress changes; noon Eastern in January
# is 17:00 UTC.
CONGRESS_120_AT = datetime(2027, 1, 3, 17, 0, tzinfo=timezone.utc)


def _utc(now: datetime) -> datetime:
    if now.tzinfo is None:
        raise SystemExit("now must include a time zone")
    return now.astimezone(timezone.utc)


def published_by_fallback(change: dict) -> bool:
    """County names are bundled in the live app and are not in these files."""
    return not str(change.get("seat") or "").startswith("county:")


def later_change_due_today(changes: list[dict], now: datetime) -> bool:
    today = _utc(now).date()
    for change in changes:
        if change.get("current") or not published_by_fallback(change):
            continue
        instant = wc.effective_instant(change)
        if instant > _utc(now) and instant.date() == today:
            return True
    return False


def names_snapshot() -> tuple:
    officeholders = json.loads(apc.LIVE.read_text(encoding="utf-8"))
    statewide = json.loads(apc.STATEWIDE.read_text(encoding="utf-8"))
    seats = {
        key: tuple((holder.get("name") or "", bool(holder.get("vacant"))) for holder in holders)
        for key, holders in officeholders.get("seats", {}).items()
    }
    held = {
        state: tuple((row.get("key"), (row.get("holder") or {}).get("name") or "") for row in rows)
        for state, rows in statewide.get("states", {}).items()
    }
    vacant = {
        state: tuple(row.get("key") for row in rows)
        for state, rows in (statewide.get("vacant") or {}).items()
    }
    return seats, held, vacant, officeholders.get("congress"), officeholders.get("retrievedAt"), statewide.get("updatedAt")


def pin_congress(now: datetime) -> bool:
    payload = json.loads(apc.LIVE.read_text(encoding="utf-8"))
    wanted = 120 if _utc(now) >= CONGRESS_120_AT else 119
    if payload.get("congress") == wanted:
        return False
    payload["congress"] = wanted
    text = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    apc.write_atomic(apc.LIVE, text)
    if apc.MIRROR.exists():
        apc.write_atomic(apc.MIRROR, text)
    return True


def bump_stamps(now: datetime) -> bool:
    """Advance each stamp to today's UTC date, and only when it is later."""
    today = _utc(now).date().isoformat()
    changed = False
    officeholders = json.loads(apc.LIVE.read_text(encoding="utf-8"))
    previous = officeholders.get("retrievedAt") or ""
    if today > previous:
        officeholders["retrievedAt"] = today
        senate = officeholders.get("senateListReadAt")
        if isinstance(senate, str) and senate > today:
            officeholders["senateListReadAt"] = today
        text = json.dumps(officeholders, separators=(",", ":"), ensure_ascii=False)
        apc.write_atomic(apc.LIVE, text)
        if apc.MIRROR.exists():
            apc.write_atomic(apc.MIRROR, text)
        changed = True
    statewide = json.loads(apc.STATEWIDE.read_text(encoding="utf-8"))
    if today > (statewide.get("updatedAt") or ""):
        statewide["updatedAt"] = today
        apc.write_atomic(apc.STATEWIDE, json.dumps(statewide, indent=2, ensure_ascii=False) + "\n")
        changed = True
    return changed


def due_change_newer_than_stamp(changes: list[dict], now: datetime, stamp: str, statewide: bool) -> bool:
    """True when a change already due belongs to this file and is newer than its stamp."""
    if not stamp:
        return True
    for change in changes:
        if change.get("current") or not published_by_fallback(change):
            continue
        seat = str(change.get("seat") or "")
        if statewide != seat.startswith("statewide:"):
            continue
        if not statewide and not seat.startswith(("sen:", "rep:", "sld")):
            continue
        if wc.is_effective(change, now) and wc.effective_instant(change).date().isoformat() > stamp:
            return True
    return False


def publish(now: datetime | None = None) -> str:
    now = _utc(now or datetime.now(timezone.utc))
    changes = wc.load_changes()
    if later_change_due_today(changes, now):
        print("due changes: holding until every change due today has come due")
        return "held"
    before = names_snapshot()
    apc.apply(now)
    congress_changed = pin_congress(now)
    after = names_snapshot()
    names_changed = before[:4] != after[:4] or congress_changed
    officeholders = json.loads(apc.LIVE.read_text(encoding="utf-8"))
    statewide = json.loads(apc.STATEWIDE.read_text(encoding="utf-8"))
    # A plain build can apply the names and leave yesterday's stamp. The live
    # app then refuses the file. Advance the stamp when a due change is newer
    # than the stamp, even if this run did not change a name.
    stamps_behind = (
        due_change_newer_than_stamp(changes, now, officeholders.get("retrievedAt") or "", False)
        or due_change_newer_than_stamp(changes, now, statewide.get("updatedAt") or "", True)
    )
    if not names_changed and not stamps_behind:
        print("due changes: published files already match")
        return "unchanged"
    today = now.date().isoformat()
    if names_changed and (today <= (officeholders.get("retrievedAt") or "") or today <= (statewide.get("updatedAt") or "")):
        # A second stamp today would have to be tomorrow. The live app refuses
        # a stamp more than two days ahead and compares dates only, and a
        # future stamp would misstate when the file was read. The hold above
        # is what keeps a normal day to one publish.
        raise SystemExit("due changes: names changed but today's stamp is already published")
    bump_stamps(now)
    print("due changes: published files updated")
    return "updated"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--now", help="aware ISO instant, for tests")
    args = parser.parse_args()
    now = datetime.fromisoformat(args.now.replace("Z", "+00:00")) if args.now else None
    publish(now)


if __name__ == "__main__":
    main()
