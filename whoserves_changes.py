#!/usr/bin/env python3
"""
Dated officeholder changes for Who Serves.

A change records the seat, the outgoing name, the incoming name, any other
fields the data already carries, the instant it takes effect, the time zone
that instant is read in, and the official source URL.

Resolution rule, used by tests and by any rebuild that wants a snapshot:

  before the effective instant  -> old name, never the new one
  at and after that instant     -> new name

The generated officials pages do not bake "today" into the HTML. They keep the
published base names and a small script applies this same rule in the browser,
so a date passing cannot make the rebuild check fail.
"""
from __future__ import annotations

import json
import pathlib
import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = pathlib.Path(__file__).resolve().parent
CHANGES_PATH = ROOT / "whoserves" / "data" / "changes.json"

REQUIRED = ("seat", "effectiveAt", "timeZone", "sourceUrl")


class ChangeError(ValueError):
    pass


def load_changes(path: pathlib.Path | None = None) -> list[dict]:
    target = path or CHANGES_PATH
    if not target.exists():
        return []
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("version") != 1 or not isinstance(payload.get("changes"), list):
        raise ChangeError("changes.json must be {version: 1, changes: [...]}")
    changes = []
    for i, raw in enumerate(payload["changes"]):
        changes.append(validate_change(raw, i))
    return changes


def validate_change(raw: dict, index: int = 0) -> dict:
    if not isinstance(raw, dict):
        raise ChangeError("change %d is not an object" % index)
    required = ("seat", "timeZone", "sourceUrl") if raw.get("current") else REQUIRED
    missing = [key for key in required if not str(raw.get(key) or "").strip()]
    if missing:
        raise ChangeError("change %d missing %s" % (index, ", ".join(missing)))
    if "oldName" not in raw or "newName" not in raw:
        raise ChangeError("change %d missing oldName or newName" % index)
    if not raw.get("vacant") and not str(raw.get("newName") or "").strip():
        raise ChangeError("change %d needs a newName unless the seat is vacant" % index)
    source = str(raw["sourceUrl"])
    if not source.startswith("https://"):
        raise ChangeError("change %d sourceUrl must be https" % index)
    try:
        ZoneInfo(str(raw["timeZone"]))
    except ZoneInfoNotFoundError as exc:
        raise ChangeError("change %d unknown timeZone %s" % (index, raw["timeZone"])) from exc
    if not raw.get("current"):
        effective_instant(raw)
    return raw


def effective_instant(change: dict) -> datetime:
    """The first instant the new name may be shown, as an aware UTC datetime."""
    zone = ZoneInfo(str(change["timeZone"]))
    text = str(change["effectiveAt"]).strip()
    if text.endswith("Z") or (len(text) > 19 and ("+" in text[19:] or text.endswith("Z"))):
        instant = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if instant.tzinfo is None:
            raise ChangeError("effectiveAt with a zone marker must be aware")
        return instant.astimezone(timezone.utc)
    local = datetime.fromisoformat(text)
    if local.tzinfo is not None:
        return local.astimezone(timezone.utc)
    return local.replace(tzinfo=zone).astimezone(timezone.utc)


def is_effective(change: dict, now: datetime) -> bool:
    if now.tzinfo is None:
        raise ChangeError("now must be timezone-aware")
    # A current correction has no start date. It applies now, and stops once
    # the source names someone other than the old holder or this correction.
    if change.get("current"):
        return True
    return now.astimezone(timezone.utc) >= effective_instant(change)


def displayed_name(change: dict, now: datetime) -> str:
    return change["newName"] if is_effective(change, now) else change["oldName"]


# Person-specific holder keys. A scheduled change that names a successor must
# not keep the previous person's values for these.
PERSON_HOLDER_KEYS = ("url", "photo", "bio", "since", "interim", "email", "phone")
PERSON_CONTACT_KEYS = (
    "email", "phone", "address", "form", "districtPhone", "districtAddress",
    "twitter", "facebook", "instagram", "youtube",
)
DISTRICT_MAILBOX = re.compile(r"^[a-z]{1,6}\d{1,3}@", re.I)
NAME_TOKEN = re.compile(r"[A-Za-z']+")

# Non-personal directories used when a change names a successor but does not
# give that person's own profile URL. Never used as a photo or email.
FEDERAL_DIRECTORY = {
    "sen": "https://www.senate.gov/senators/",
    "rep": "https://clerk.house.gov/members",
}


def _name_tokens(name: str) -> list[str]:
    return [token.lower() for token in NAME_TOKEN.findall(name or "") if len(token) >= 3]


def _person_blob(holder: dict | None) -> str:
    if not isinstance(holder, dict):
        return ""
    contact = holder.get("contact") if isinstance(holder.get("contact"), dict) else {}
    parts = [holder.get(key) for key in PERSON_HOLDER_KEYS]
    parts.extend(contact.get(key) for key in PERSON_CONTACT_KEYS)
    return " ".join(str(part) for part in parts if part).lower()


def holder_carries_previous(holder: dict | None, change: dict) -> bool:
    """True when this record still identifies the outgoing holder."""
    if not isinstance(holder, dict):
        return False
    old_holder = change.get("oldHolder")
    if isinstance(old_holder, dict):
        for key in ("url", "photo", "email"):
            old_value = old_holder.get(key)
            if old_value and holder.get(key) == old_value:
                return True
        old_contact = old_holder.get("contact") if isinstance(old_holder.get("contact"), dict) else {}
        contact = holder.get("contact") if isinstance(holder.get("contact"), dict) else {}
        for key in PERSON_CONTACT_KEYS:
            if old_contact.get(key) and contact.get(key) == old_contact.get(key):
                return True
    blob = _person_blob(holder)
    if not blob:
        return False
    new_tokens = set(_name_tokens(change.get("newName") or ""))
    for token in _name_tokens(change.get("oldName") or ""):
        if token in new_tokens:
            continue
        if token in blob:
            return True
        if len(token) >= 5 and token[:4] in blob:
            return True
    return False


def _office_level_contact(holder: dict | None, change: dict) -> dict:
    """Keep only contact values that belong to the seat, not the previous person."""
    contact = holder.get("contact") if isinstance(holder, dict) and isinstance(holder.get("contact"), dict) else {}
    kept = {}
    email = str(contact.get("email") or "")
    if email and DISTRICT_MAILBOX.match(email) and not holder_carries_previous({"contact": {"email": email}}, change):
        kept["email"] = email
    address = str(contact.get("address") or "")
    lowered = address.lower()
    if address and "room" not in lowered and ("capitol" in lowered or "statehouse" in lowered or "state house" in lowered):
        if not holder_carries_previous({"contact": {"address": address}}, change):
            kept["address"] = address
    return kept


def _overlay_fields(holder: dict, change: dict) -> dict:
    fields = change.get("fields") or {}
    for key, value in fields.items():
        if key == "contact" and isinstance(value, dict):
            contact = dict(holder.get("contact") or {})
            for contact_key, contact_value in value.items():
                if contact_value is None:
                    contact.pop(contact_key, None)
                else:
                    contact[contact_key] = contact_value
            if contact:
                holder["contact"] = contact
            else:
                holder.pop("contact", None)
            continue
        if value is None:
            holder.pop(key, None)
        else:
            holder[key] = value
    if change.get("party") is not None:
        holder["party"] = change["party"]
    return holder


def replacement_holder(holder: dict | None, change: dict) -> dict:
    """Build the successor record without the previous holder's personal fields."""
    updated = {"name": change["newName"]}
    if isinstance(holder, dict) and holder.get("src"):
        updated["src"] = holder["src"]
    contact = _office_level_contact(holder, change)
    if contact:
        updated["contact"] = contact
    seat = str(change.get("seat") or "")
    prefix = seat.split(":", 1)[0]
    fallback = FEDERAL_DIRECTORY.get(prefix)
    if fallback:
        updated["url"] = fallback
    return _overlay_fields(updated, change)


def successor_holder(holder: dict | None, change: dict) -> dict:
    """Show the incoming holder, replacing leftover personal fields when needed."""
    incoming = change["newName"]
    already_new = isinstance(holder, dict) and holder.get("name") == incoming and not holder.get("vacant")
    if already_new and not holder_carries_previous(holder, change):
        updated = dict(holder)
        return _overlay_fields(updated, change)
    return replacement_holder(holder, change)


def statewide_successor(holder: dict | None, change: dict) -> dict:
    """Statewide rows carry name, url, photo, and interim on the holder."""
    incoming = change["newName"]
    already_new = isinstance(holder, dict) and holder.get("name") == incoming
    if already_new and not holder_carries_previous(holder, change):
        updated = {"name": incoming}
        for key in ("url", "photo", "interim"):
            if holder.get(key) is not None:
                updated[key] = holder[key]
        fields = change.get("fields") or {}
        for key, value in fields.items():
            if value is None:
                updated.pop(key, None)
            elif key in ("url", "photo", "interim", "name", "party"):
                updated[key] = value
        if change.get("party") is not None:
            updated["party"] = change["party"]
        return updated
    updated = {"name": incoming}
    fields = change.get("fields") or {}
    for key in ("url", "photo", "interim", "party"):
        if key in fields and fields[key] is not None:
            updated[key] = fields[key]
    if change.get("party") is not None:
        updated["party"] = change["party"]
    return updated


def apply_to_holder(holder: dict | None, change: dict, now: datetime) -> dict | None:
    """Return the holder that should be shown for this change at `now`."""
    showing_new = is_effective(change, now)
    if showing_new:
        if change.get("vacant") or change["newName"] == "":
            return None
        if str(change.get("seat") or "").startswith("statewide:"):
            return statewide_successor(holder, change)
        return successor_holder(holder, change)

    # Never early: if the base file already has the incoming name, pin the old one.
    if holder and holder.get("name") == change["newName"]:
        pinned = dict(holder)
        pinned["name"] = change["oldName"]
        if change.get("oldParty") is not None:
            pinned["party"] = change["oldParty"]
        elif "party" in (change.get("fields") or {}):
            pinned.pop("party", None)
        return pinned
    if holder is None and change["oldName"]:
        return {"name": change["oldName"]}
    return holder


def changes_for_seat(changes: list[dict], seat: str) -> list[dict]:
    matched = [c for c in changes if c.get("seat") == seat]
    matched.sort(key=lambda c: (0, datetime.min.replace(tzinfo=timezone.utc)) if c.get("current") else (1, effective_instant(c)))
    return matched


def _superseded(holder: dict | None, change: dict) -> bool:
    """True when a current correction should stop because a later holder is recorded."""
    if not change.get("current"):
        return False
    name = (holder or {}).get("name") or ""
    if not name:
        return False
    return name not in (change.get("oldName") or "", change.get("newName") or "")


def resolve_holder(holder: dict | None, seat: str, now: datetime, changes: list[dict] | None = None) -> dict | None:
    current = holder
    for change in changes_for_seat(changes if changes is not None else load_changes(), seat):
        current_name = (current or {}).get("name")
        if current_name not in (None, change["oldName"], change["newName"]) and not change.get("holderIndex") == (holder or {}).get("holderIndex"):
            # A multi-holder seat: only touch the named person.
            if current_name not in (change["oldName"], change["newName"]):
                continue
        current = apply_to_holder(current, change, now)
    return current


def resolve_seat_holders(holders: list[dict], seat: str, now: datetime, changes: list[dict] | None = None) -> list[dict]:
    records = changes_for_seat(changes if changes is not None else load_changes(), seat)
    if not records:
        return holders
    out = [dict(h) for h in holders]
    for change in records:
        index = change.get("holderIndex")
        if index is None:
            index = next((
                i for i, h in enumerate(out)
                if (h.get("name") or "") in (change["oldName"], change["newName"])
            ), None)
        if index is None:
            if is_effective(change, now) and change["newName"]:
                out.append(apply_to_holder(None, change, now) or {})
            elif not is_effective(change, now) and change["oldName"] and not any(h.get("name") == change["oldName"] for h in out):
                out.append({"name": change["oldName"]})
            continue
        if index >= len(out):
            continue
        if _superseded(out[index], change):
            continue
        updated = apply_to_holder(out[index], change, now)
        if updated is None:
            kept = {"vacant": True}
            if out[index].get("src"):
                kept["src"] = out[index]["src"]
            out[index] = kept
        else:
            out[index] = updated
    return out
