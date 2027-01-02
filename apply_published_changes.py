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
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import whoserves_changes as wc

ROOT = pathlib.Path(__file__).resolve().parent
LIVE = ROOT / "whoserves" / "data" / "officeholders.json"
MIRROR = ROOT / "homerule" / "data" / "officeholders.json"
STATEWIDE = ROOT / "whoserves" / "data" / "statewide.json"

# Publisher names follow the office that posted the cited page, never a
# personal office named for the outgoing holder.
SOURCE_PUBLISHERS = {
    "mvic.sos.state.mi.us": "Michigan Secretary of State",
    "sos.texas.gov": "Texas Secretary of State",
    "www.sos.texas.gov": "Texas Secretary of State",
    "electionresults.sos.nm.gov": "New Mexico Secretary of State",
    "www.sos.nm.gov": "New Mexico Secretary of State",
    "www.lgo.nm.gov": "Office of the Lieutenant Governor of New Mexico",
    "www.ltgov.nm.gov": "Office of the Lieutenant Governor of New Mexico",
    "gov.alaska.gov": "Office of the Governor of Alaska",
    "ltgov.alaska.gov": "Office of the Lieutenant Governor of Alaska",
    "www2.alabamavotes.gov": "Alabama Secretary of State",
    "elections.cdn.sos.ca.gov": "California Secretary of State",
    "www.sos.ca.gov": "California Secretary of State",
    "governorsoffice.colorado.gov": "Office of the Governor of Colorado",
    "www.sos.state.co.us": "Colorado Secretary of State",
    "electionresults.dcboe.org": "District of Columbia Board of Elections",
    "floridaelectionwatch.gov": "Florida Division of Elections",
    "georgia.gov": "State of Georgia",
    "results.sos.ga.gov": "Georgia Secretary of State",
    "sos.iowa.gov": "Iowa Secretary of State",
    "sos.ks.gov": "Kansas Secretary of State",
    "www.maine.gov": "State of Maine",
    "electionresults.sos.mn.gov": "Minnesota Secretary of State",
    "www.sos.mn.gov": "Minnesota Secretary of State",
    "www.osa.state.mn.us": "Minnesota Office of the State Auditor",
    "sos.nebraska.gov": "Nebraska Secretary of State",
    "www.nj.gov": "State of New Jersey",
    "www.nvsos.gov": "Nevada Secretary of State",
    "www.voteloraincountyohio.gov": "Lorain County Board of Elections",
    "www.ohioattorneygeneral.gov": "Ohio Attorney General",
    "oklahoma.gov": "State of Oklahoma",
    "electionresults.ri.gov": "Rhode Island Board of Elections",
    "wilson.sc.gov": "South Carolina Governor-elect transition",
    "enr-scvotes.org": "South Carolina Election Commission",
    "www.enr-scvotes.org": "South Carolina Election Commission",
    "www.tn.gov": "State of Tennessee",
    "www.vi.gov": "Government of the United States Virgin Islands",
    "crowley.wi.gov": "Wisconsin Governor-elect transition",
    "governor-elect.wyo.gov": "Wyoming Governor-elect transition",
    "sos.wyo.gov": "Wyoming Secretary of State",
}


def _cited_url(url: str) -> str:
    parsed = urlparse(url)
    host = (parsed.netloc or "").lower()
    if host == "web.archive.org":
        path = parsed.path or ""
        marker = "/http"
        index = path.find(marker)
        if index != -1:
            return path[index + 1 :]
    return url


def publisher_for_url(url: str) -> str:
    cited = _cited_url(url)
    host = (urlparse(cited).netloc or "").lower()
    if host in SOURCE_PUBLISHERS:
        return SOURCE_PUBLISHERS[host]
    if host.startswith("www."):
        host = host[4:]
        if host in SOURCE_PUBLISHERS:
            return SOURCE_PUBLISHERS[host]
    return host or "official source"


def change_publisher(change: dict) -> str:
    named = str(change.get("sourcePublisher") or "").strip()
    if named:
        return named
    return publisher_for_url(str(change.get("sourceUrl") or ""))


def change_verified_at(change: dict, now: datetime) -> str:
    """Calendar date the cited change took effect, never a future date."""
    today = now.astimezone(timezone.utc).date().isoformat()
    if change.get("current"):
        return today
    zone = ZoneInfo(str(change["timeZone"]))
    effective = wc.effective_instant(change).astimezone(zone).date().isoformat()
    return effective if effective <= today else today


def _row_metadata(row: dict) -> tuple:
    return (row.get("sourceUrl"), row.get("sourcePublisher"), row.get("verifiedAt"))


def _write_change_metadata(row: dict, change: dict, now: datetime) -> None:
    row["sourceUrl"] = change["sourceUrl"]
    row["sourcePublisher"] = change_publisher(change)
    row["verifiedAt"] = change_verified_at(change, now)


def _restore_old_metadata(row: dict, change: dict) -> None:
    if change.get("oldSourceUrl"):
        row["sourceUrl"] = change["oldSourceUrl"]
    if change.get("oldSourcePublisher"):
        row["sourcePublisher"] = change["oldSourcePublisher"]
    if change.get("oldVerifiedAt"):
        row["verifiedAt"] = change["oldVerifiedAt"]
    old_holder = change.get("oldHolder")
    if isinstance(old_holder, dict) and old_holder.get("name"):
        row["holder"] = dict(old_holder)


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
        showing_new = bool(wanted) and wanted == (change.get("newName") or "") and wc.is_effective(change, now)
        showing_old = bool(wanted) and wanted == (change.get("oldName") or "") and not wc.is_effective(change, now)
        if wanted:
            if current == wanted and not vacant_now:
                # Names can already be current while the previous holder’s
                # publisher, verification date, photo, or profile URL are still
                # on the row.
                if row and showing_new:
                    cleaned = wc.statewide_successor(row.get("holder"), change)
                    if cleaned != row.get("holder"):
                        row["holder"] = cleaned
                        dirty = True
                    if (
                        not change.get("current")
                        and _row_metadata(row) != (change["sourceUrl"], change_publisher(change), change_verified_at(change, now))
                    ):
                        _write_change_metadata(row, change, now)
                        dirty = True
                elif (
                    row
                    and showing_old
                    and change.get("oldSourceUrl")
                    and _row_metadata(row) != (change.get("oldSourceUrl"), change.get("oldSourcePublisher"), change.get("oldVerifiedAt"))
                ):
                    _restore_old_metadata(row, change)
                    dirty = True
                elif (
                    row
                    and showing_old
                    and isinstance(change.get("oldHolder"), dict)
                    and row.get("holder") != change.get("oldHolder")
                ):
                    _restore_old_metadata(row, change)
                    dirty = True
                continue
            if row is None:
                row = {
                    "key": key,
                    "sourceUrl": change["sourceUrl"],
                    "sourcePublisher": change_publisher(change),
                    "verifiedAt": change_verified_at(change, now),
                }
                rows.append(row)
            if showing_new:
                row["holder"] = wc.statewide_successor(row.get("holder"), change)
                _write_change_metadata(row, change, now)
            elif showing_old:
                kept = row.get("holder") if isinstance(row.get("holder"), dict) and row["holder"].get("name") == wanted else None
                row["holder"] = kept or {"name": wanted}
                if change.get("oldSourceUrl") or change.get("oldHolder"):
                    _restore_old_metadata(row, change)
                else:
                    row["sourceUrl"] = change["sourceUrl"]
            else:
                kept = row.get("holder") if isinstance(row.get("holder"), dict) and row["holder"].get("name") == wanted else None
                row["holder"] = kept or {"name": wanted}
                row["sourceUrl"] = change["sourceUrl"]
            if not row.get("sourcePublisher"):
                # The live app refuses the whole statewide file if any row
                # lacks a publisher. A row filled from a vacancy never had one.
                sibling = next((item.get("sourcePublisher") for item in rows if item.get("sourcePublisher")), None)
                row["sourcePublisher"] = sibling or change_publisher(change)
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
