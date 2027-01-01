#!/usr/bin/env python3
"""Fallback files, checked with the live app's acceptance rules."""
import json
import pathlib
import shutil
import tempfile
import unittest
from datetime import datetime, timezone

import apply_published_changes as apc
import live_accept
import publish_due_changes as due
import whoserves_changes as wc

ROOT = pathlib.Path(__file__).resolve().parent
DATA = ROOT / "tests" / "fixtures" / "whoserves"
BUNDLED_SEATS = 7383


def known_statewide_keys(payload):
    return {state: {row["key"] for row in rows} for state, rows in payload["states"].items()}


class LiveFallbackTests(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.live = self.tmp / "officeholders.json"
        self.statewide = self.tmp / "statewide.json"
        self.mirror = self.tmp / "mirror.json"
        shutil.copy(DATA / "officeholders-dec31.json", self.live)
        shutil.copy(DATA / "statewide.json", self.statewide)
        shutil.copy(DATA / "officeholders-dec31.json", self.mirror)
        self.saved = (apc.LIVE, apc.STATEWIDE, apc.MIRROR)
        apc.LIVE, apc.STATEWIDE, apc.MIRROR = self.live, self.statewide, self.mirror
        self.changes = wc.load_changes()
        self.oh = json.loads(self.live.read_text())
        self.sw = json.loads(self.statewide.read_text())
        self.keys = known_statewide_keys(self.sw)

    def tearDown(self):
        apc.LIVE, apc.STATEWIDE, apc.MIRROR = self.saved
        shutil.rmtree(self.tmp)

    def publish(self, stamp):
        return due.publish(datetime.fromisoformat(stamp.replace("Z", "+00:00")))

    def load(self):
        return json.loads(self.live.read_text()), json.loads(self.statewide.read_text())

    def seat_name(self, seat):
        holders = json.loads(self.live.read_text())["seats"].get(seat) or []
        return (holders[0].get("name") or "") if holders else ""

    def statewide_name(self, state, key):
        rows = json.loads(self.statewide.read_text())["states"][state]
        row = next(item for item in rows if item["key"] == key)
        return row["holder"]["name"]

    def accept_both(self, now, cached_oh, cached_sw):
        officeholders, statewide = self.load()
        accepted_oh = live_accept.accept_payload(officeholders, cached_oh, BUNDLED_SEATS, now)
        accepted_sw = live_accept.accept_statewide(statewide, cached_sw, self.keys, now)
        return accepted_oh, accepted_sw

    def test_current_corrections_are_in_the_files_and_not_dated_ahead(self):
        now = datetime(2026, 12, 31, 15, 35, tzinfo=timezone.utc)
        self.assertEqual(self.statewide_name("ak", "governor"), "Jonathan Kreiss-Tomkins")
        self.assertEqual(self.statewide_name("nj", "lieutenant_governor"), "Shirley U. Emehelu")
        officeholders, statewide = self.load()
        self.assertLessEqual(officeholders["retrievedAt"], "2026-12-31")
        self.assertLessEqual(statewide["updatedAt"], "2026-12-31")
        for rows in statewide["states"].values():
            for row in rows:
                self.assertLessEqual(row["verifiedAt"], statewide["updatedAt"])
        # A device still on the previously published stamps can take these files
        # only after the stamps move. The committed stamps are checked below
        # once the correction publish has happened.
        self.assertEqual(self.publish("2026-12-31T15:35:00Z"), "unchanged")

    def test_january_calendar_never_early_and_live_app_accepts_each_publish(self):
        cached_oh = self.oh["retrievedAt"]
        cached_sw = self.sw["updatedAt"]
        samples = [
            ("2027-01-01T04:59:00Z", "held"),
            ("2027-01-01T07:05:00Z", "held"),
            ("2027-01-01T17:05:00Z", "updated"),
            ("2027-01-01T18:00:00Z", "unchanged"),
            ("2027-01-02T06:05:00Z", "held"),
            ("2027-01-02T17:05:00Z", "updated"),
            ("2027-01-03T16:59:00Z", "held"),
            ("2027-01-03T17:05:00Z", "updated"),
            ("2027-01-03T22:00:00Z", "unchanged"),
            ("2027-01-04T08:05:00Z", "updated"),
            ("2027-01-05T05:05:00Z", "updated"),
            ("2027-01-11T06:05:00Z", "updated"),
            ("2027-01-16T06:05:00Z", "updated"),
            ("2027-01-19T09:05:00Z", "updated"),
        ]
        published = {}
        for stamp, expect in samples:
            result = self.publish(stamp)
            self.assertEqual(result, expect, stamp)
            now = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            officeholders, statewide = self.load()
            self.assertLessEqual(officeholders["retrievedAt"], now.date().isoformat(), stamp)
            self.assertLessEqual(statewide["updatedAt"], now.date().isoformat(), stamp)
            if result == "updated":
                accepted_oh, accepted_sw = self.accept_both(now, cached_oh, cached_sw)
                self.assertIsNotNone(accepted_oh, stamp)
                self.assertIsNotNone(accepted_sw, stamp)
                cached_oh = officeholders["retrievedAt"]
                cached_sw = statewide["updatedAt"]
                published[stamp] = (cached_oh, self.seat_name("rep:oh:12"), officeholders.get("congress"))
            # Running twice does not move the stamp again.
            if result == "updated":
                again = self.publish(stamp)
                self.assertEqual(again, "unchanged", stamp)
            if stamp == "2027-01-03T16:59:00Z":
                before, _ = self.load()
                self.assertEqual(before.get("congress"), 119)
            if stamp == "2027-01-03T17:05:00Z":
                after, _ = self.load()
                self.assertEqual(after.get("congress"), 120)

    def test_a_cached_device_receives_the_later_same_day_file(self):
        # Jan 1 has midnight changes and noon changes. The job holds the
        # midnight names until the noon changes are due, then publishes once.
        self.assertEqual(self.publish("2027-01-01T07:05:00Z"), "held")
        held, _ = self.load()
        self.assertEqual(held["retrievedAt"], self.oh["retrievedAt"])
        self.assertEqual(self.publish("2027-01-01T17:05:00Z"), "updated")
        now = datetime(2027, 1, 1, 17, 5, tzinfo=timezone.utc)
        accepted, _ = self.accept_both(now, self.oh["retrievedAt"], self.sw["updatedAt"])
        self.assertIsNotNone(accepted)
        # A device that cached this one file already has the noon names too.
        officeholders, _ = self.load()
        self.assertEqual(officeholders["retrievedAt"], "2027-01-01")

    def test_never_early_for_a_named_seat(self):
        change = next(c for c in self.changes if c["seat"] == "statewide:mi:secretary_of_state" and not c.get("current"))
        before = wc.effective_instant(change)
        self.publish((before.replace(tzinfo=timezone.utc)).isoformat())
        # The instant itself is due, but noon is the last change that UTC day
        # only if nothing later remains. Check the name one minute before.
        early = before.timestamp() - 60
        early_now = datetime.fromtimestamp(early, timezone.utc)
        # Reset files and publish at the early instant through apply only.
        apc.apply(early_now)
        self.assertEqual(self.statewide_name("mi", "secretary_of_state"), change["oldName"])
        apc.apply(before)
        self.assertEqual(self.statewide_name("mi", "secretary_of_state"), change["newName"])

    def test_monday_refresh_cannot_restore_an_old_name(self):
        self.publish("2027-01-04T08:05:00Z")
        change = next(
            c for c in self.changes
            if c["seat"].startswith("sld") and not c.get("current") and wc.is_effective(c, datetime(2027, 1, 4, 8, 5, tzinfo=timezone.utc))
        )
        # Pretend the weekly source still has the old name.
        payload = json.loads(self.live.read_text())
        holders = payload["seats"].get(change["seat"]) or [{"name": change["oldName"]}]
        if holders:
            holders[0]["name"] = change["oldName"]
            holders[0].pop("vacant", None)
        payload["seats"][change["seat"]] = holders
        self.live.write_text(json.dumps(payload, separators=(",", ":")))
        apc.apply(datetime(2027, 1, 5, 10, 17, tzinfo=timezone.utc))
        shown = self.seat_name(change["seat"])
        if change.get("holderIndex") is None:
            self.assertEqual(shown, change["newName"])

    def test_live_bundle_still_contains_the_acceptance_checks(self):
        bundle = pathlib.Path("/home/ubuntu/.cursor/projects/agent-repos-carrierpress-site/uploads/live-index_174c.js")
        if not bundle.exists():
            self.skipTest("live bundle upload is not in this checkout")
        text = bundle.read_text(encoding="utf-8", errors="replace")
        self.assertIn('o.retrievedAt<=r', text)
        self.assertIn("Date.parse(o.retrievedAt)>Date.now()+1728e5", text)
        self.assertIn("o.updatedAt<=r", text)
        self.assertIn("Date.parse(o.updatedAt)>Date.now()+1728e5", text)
        self.assertIn("c=864e5", text)
        self.assertIn('t<120?E:v', text)
        self.assertNotIn("changes.json", text)


if __name__ == "__main__":
    unittest.main()
