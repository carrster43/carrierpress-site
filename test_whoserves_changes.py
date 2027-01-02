#!/usr/bin/env python3
"""Dated officeholder changes: day before, day of, day after, and the zone edge."""
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import make_officials
import whoserves_changes as wc


CHANGE = {
    "seat": "statewide:ms:governor",
    "place": "ms",
    "oldName": "Outgoing Holder",
    "newName": "Incoming Holder",
    "party": "I",
    "effectiveAt": "2027-01-13T00:00:00",
    "timeZone": "America/Chicago",
    "sourceUrl": "https://www.sos.ms.gov/elections-voting/example",
    "fields": {"url": "https://www.ms.gov/example-incoming"},
}


class DatedChangeTests(unittest.TestCase):
    def setUp(self):
        self.change = wc.validate_change(CHANGE)

    def test_day_before_keeps_the_old_name(self):
        now = datetime(2027, 1, 12, 23, 59, 59, tzinfo=ZoneInfo("America/Chicago"))
        self.assertFalse(wc.is_effective(self.change, now))
        self.assertEqual(wc.displayed_name(self.change, now), "Outgoing Holder")
        shown = wc.apply_to_holder({"name": "Outgoing Holder", "party": "R"}, self.change, now)
        self.assertEqual(shown["name"], "Outgoing Holder")

    def test_day_of_at_the_effective_instant_shows_the_new_name(self):
        now = datetime(2027, 1, 13, 0, 0, 0, tzinfo=ZoneInfo("America/Chicago"))
        self.assertTrue(wc.is_effective(self.change, now))
        self.assertEqual(wc.displayed_name(self.change, now), "Incoming Holder")
        shown = wc.apply_to_holder({"name": "Outgoing Holder"}, self.change, now)
        self.assertEqual(shown["name"], "Incoming Holder")
        self.assertEqual(shown["party"], "I")
        self.assertEqual(shown["url"], "https://www.ms.gov/example-incoming")

    def test_day_after_keeps_the_new_name(self):
        now = datetime(2027, 1, 14, 8, 0, 0, tzinfo=ZoneInfo("America/Chicago"))
        self.assertEqual(wc.displayed_name(self.change, now), "Incoming Holder")

    def test_timezone_edge_chicago_midnight_is_not_utc_midnight(self):
        # 2027-01-13 00:00 America/Chicago is 06:00 UTC. One second earlier the
        # old name must still be showing, including for a reader whose clock is UTC.
        before = datetime(2027, 1, 13, 5, 59, 59, tzinfo=timezone.utc)
        at = datetime(2027, 1, 13, 6, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(wc.displayed_name(self.change, before), "Outgoing Holder")
        self.assertEqual(wc.displayed_name(self.change, at), "Incoming Holder")

    def test_never_early_when_the_base_file_already_has_the_new_name(self):
        now = datetime(2027, 1, 12, 18, 0, 0, tzinfo=ZoneInfo("America/Chicago"))
        shown = wc.apply_to_holder({"name": "Incoming Holder", "party": "I"}, self.change, now)
        self.assertEqual(shown["name"], "Outgoing Holder")

    def test_honolulu_and_chicago_do_not_share_a_midnight(self):
        hawaii = dict(CHANGE, timeZone="Pacific/Honolulu")
        # 2027-01-13 00:00 Honolulu is 10:00 UTC, four hours after Chicago.
        chicago_midnight_utc = datetime(2027, 1, 13, 6, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(wc.displayed_name(hawaii, chicago_midnight_utc), "Outgoing Holder")
        honolulu_midnight_utc = datetime(2027, 1, 13, 10, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(wc.displayed_name(hawaii, honolulu_midnight_utc), "Incoming Holder")


class GeneratorClockTests(unittest.TestCase):
    def test_officials_rebuild_does_not_read_today(self):
        source = pathlib.Path("make_officials.py").read_text(encoding="utf-8")
        self.assertNotIn("date.today", source)
        self.assertNotIn("datetime.now", source)
        self.assertNotIn("datetime.today", source)

    def test_rebuild_is_identical_under_two_clock_zones(self):
        before = {
            path: path.read_bytes()
            for path in pathlib.Path("officials").glob("*/index.html")
        }
        before[pathlib.Path("officials/index.html")] = pathlib.Path("officials/index.html").read_bytes()
        old = os.environ.get("TZ")
        try:
            os.environ["TZ"] = "Pacific/Kiritimati"
            make_officials.build()
            os.environ["TZ"] = "Pacific/Honolulu"
            make_officials.build()
        finally:
            if old is None:
                os.environ.pop("TZ", None)
            else:
                os.environ["TZ"] = old
        for path, content in before.items():
            self.assertEqual(path.read_bytes(), content, path)


class ChangesFileTests(unittest.TestCase):
    def test_committed_changes_file_is_well_formed(self):
        changes = wc.load_changes()
        seats = {(c["seat"], c.get("seatLabel"), c["oldName"], c["newName"]) for c in changes}
        self.assertIn(("county:fl:volusia:governing_body_member", "At-Large", "Jake Johansson", "Nancy Miller"), seats)
        self.assertIn(("county:fl:volusia:governing_body_member", "District 1", "Don Dempsey", "Wendy Anderson"), seats)
        self.assertIn(("county:fl:volusia:governing_body_member", "District 5", "David Santiago", "J. David Sosa"), seats)
        self.assertTrue(any(c["seat"] == "sldu:fl:39" and c.get("vacant") for c in changes))
        self.assertFalse(any(c.get("seatLabel") == "District 3" for c in changes))
        self.assertFalse(any("Johansson" == c.get("newName") for c in changes))

    def test_rejects_a_change_without_an_official_source(self):
        bad = dict(CHANGE, sourceUrl="http://example.com/not-official")
        with self.assertRaises(wc.ChangeError):
            wc.validate_change(bad)


class VolusiaDateTests(unittest.TestCase):
    def setUp(self):
        self.change = next(
            c for c in wc.load_changes()
            if c.get("seatLabel") == "At-Large" and c["oldName"] == "Jake Johansson"
        )

    def test_day_before_new_year_keeps_johansson(self):
        now = datetime(2026, 12, 31, 23, 59, 59, tzinfo=ZoneInfo("America/New_York"))
        self.assertEqual(wc.displayed_name(self.change, now), "Jake Johansson")

    def test_new_year_midnight_eastern_shows_miller(self):
        now = datetime(2027, 1, 1, 0, 0, 0, tzinfo=ZoneInfo("America/New_York"))
        self.assertEqual(wc.displayed_name(self.change, now), "Nancy Miller")

    def test_day_after_keeps_miller(self):
        now = datetime(2027, 1, 2, 9, 0, 0, tzinfo=ZoneInfo("America/New_York"))
        self.assertEqual(wc.displayed_name(self.change, now), "Nancy Miller")

    def test_eastern_midnight_is_not_utc_midnight(self):
        before = datetime(2027, 1, 1, 4, 59, 59, tzinfo=timezone.utc)
        at = datetime(2027, 1, 1, 5, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(wc.displayed_name(self.change, before), "Jake Johansson")
        self.assertEqual(wc.displayed_name(self.change, at), "Nancy Miller")


class LegislatureChanges(unittest.TestCase):
    def show(self, seat, when):
        holders = wc.resolve_seat_holders(
            list(__import__("json").loads(
                (__import__("pathlib").Path(__file__).resolve().parent / "whoserves" / "data" / "officeholders.json").read_text()
            )["seats"].get(seat) or []),
            seat,
            when,
            wc.load_changes(),
        )
        return [h.get("name") or "" for h in holders]

    def test_three_states_switch_at_local_midnight(self):
        cases = [
            ("sldl:nc:105", "America/New_York", "2027-01-01", "Tricia Cotham", "Ken McCool"),
            ("sldu:ne:10", "America/Chicago", "2027-01-06", "Wendy DeBoer", "Cindy Johnson"),
            ("sldl:ak:5", "America/Anchorage", "2027-01-19", "Louise Stutes", "Kathy C. Simpler"),
        ]
        for seat, zone, day, old, new in cases:
            start = datetime.fromisoformat(day + "T00:00:00").replace(tzinfo=ZoneInfo(zone))
            before = start.timestamp() - 1
            self.assertEqual(self.show(seat, datetime.fromtimestamp(before, tz=ZoneInfo(zone))), [old])
            self.assertEqual(self.show(seat, start), [new])

    def test_iowa_texas_and_carolina_sequences(self):
        now = datetime(2026, 12, 30, 18, 0, tzinfo=ZoneInfo("America/Chicago"))
        self.assertEqual(self.show("sldu:ia:11", now), ["Sinikka Waugh"])
        self.assertEqual(self.show("sldu:ia:11", datetime(2027, 1, 2, 0, 0, tzinfo=ZoneInfo("America/Chicago"))), ["Hollie Arlene Zajicek"])
        self.assertEqual(self.show("sldu:tx:14", now), [""])
        eastern = datetime(2026, 12, 30, 18, 0, tzinfo=ZoneInfo("America/New_York"))
        self.assertEqual(self.show("sldu:nc:4", eastern), [""])
        self.assertEqual(self.show("sldu:nc:4", datetime(2027, 1, 1, 0, 0, tzinfo=ZoneInfo("America/New_York"))), ["Jessica (Jess) Rivera"])

    def test_vermont_changes_only_the_member_who_left(self):
        before = datetime(2027, 1, 5, 23, 59, 59, tzinfo=ZoneInfo("America/New_York"))
        after = datetime(2027, 1, 6, 0, 0, 0, tzinfo=ZoneInfo("America/New_York"))
        self.assertEqual(self.show("sldl:vt:addison_1", before), ["Amy Sheldon", "Robin Scheu"])
        self.assertEqual(self.show("sldl:vt:addison_1", after), ["MIKE ROY", "Robin Scheu"])

    def test_current_correction_stops_when_a_later_holder_is_recorded(self):
        changes = [c for c in wc.load_changes() if c["seat"] == "sldu:tx:14"]
        shown = wc.resolve_seat_holders(
            [{"name": "Later Holder"}],
            "sldu:tx:14",
            datetime(2026, 12, 30, 18, 0, tzinfo=ZoneInfo("America/Chicago")),
            changes,
        )
        self.assertEqual(shown[0]["name"], "Later Holder")


class StatewideChanges(unittest.TestCase):
    def test_michigan_governor_switches_at_noon_eastern(self):
        change = next(c for c in wc.load_changes() if c["seat"] == "statewide:mi:governor")
        before = datetime(2027, 1, 1, 11, 59, 59, tzinfo=ZoneInfo("America/Detroit"))
        at = datetime(2027, 1, 1, 12, 0, 0, tzinfo=ZoneInfo("America/Detroit"))
        self.assertEqual(wc.displayed_name(change, before), change["oldName"])
        self.assertEqual(wc.displayed_name(change, at), change["newName"])

    def test_alabama_governor_stays_until_midnight_central(self):
        change = next(c for c in wc.load_changes() if c["seat"] == "statewide:al:governor")
        before = datetime(2027, 1, 17, 23, 59, 59, tzinfo=ZoneInfo("America/Chicago"))
        at = datetime(2027, 1, 18, 0, 0, 0, tzinfo=ZoneInfo("America/Chicago"))
        self.assertEqual(wc.displayed_name(change, before), "Kay Ivey")
        self.assertEqual(wc.displayed_name(change, at), "Tommy Tuberville")

    def test_alaska_and_new_jersey_are_current(self):
        changes = {c["seat"]: c for c in wc.load_changes()}
        self.assertTrue(changes["statewide:ak:governor"].get("current"))
        self.assertTrue(changes["statewide:nj:lieutenant_governor"].get("current"))
        sw = json.loads((pathlib.Path(__file__).resolve().parent / "whoserves" / "data" / "statewide.json").read_text())
        self.assertEqual(sw["states"]["ak"][0]["holder"]["name"], "Jonathan Kreiss-Tomkins")
        nj = next(r for r in sw["states"]["nj"] if r["key"] == "lieutenant_governor")
        self.assertEqual(nj["holder"]["name"], "Shirley U. Emehelu")


class RefreshGuard(unittest.TestCase):
    def builder(self):
        import importlib.util
        path = pathlib.Path(__file__).resolve().parent / "vendor" / "whoserves" / "build-officeholders.py"
        spec = importlib.util.spec_from_file_location("build_officeholders", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def seats(self, n, prefix="rep:xx:"):
        return {f"{prefix}{i}": [{"name": f"Holder {i}"}] for i in range(n)}

    def test_recorded_turnover_does_not_trip_the_ten_percent_limit(self):
        mod = self.builder()
        previous = self.seats(100)
        seats = self.seats(100)
        recorded = set()
        for i in range(20):
            seats[f"rep:xx:{i}"] = [{"name": f"Successor {i}"}]
            recorded.add(f"rep:xx:{i}")
        self.assertIsNone(mod.guard_refusal(previous, seats, recorded))

    def test_unrecorded_turnover_still_trips_the_ten_percent_limit(self):
        mod = self.builder()
        previous = self.seats(100)
        seats = self.seats(100)
        for i in range(20):
            seats[f"rep:xx:{i}"] = [{"name": f"Successor {i}"}]
        refusal = mod.guard_refusal(previous, seats, set())
        self.assertIsNotNone(refusal)
        self.assertIn("REFUSED", refusal)

    def test_seat_count_drop_over_five_percent_is_still_refused(self):
        mod = self.builder()
        previous = self.seats(100)
        seats = self.seats(90)
        refusal = mod.guard_refusal(previous, seats, set(previous))
        self.assertIsNotNone(refusal)
        self.assertIn("90 seats", refusal)


class DueChangesFailureTests(unittest.TestCase):
    def test_default_pipe_hides_a_publish_failure(self):
        # This repository's Actions log shows the default shell is `bash -e`,
        # with no pipefail. tee then succeeds and the step stays green.
        script = "python3 publish_due_changes.py --now not-a-date | tee due.log"
        hidden = subprocess.run(["bash", "-e", "-c", script], cwd=pathlib.Path(__file__).resolve().parent, capture_output=True, text=True)
        self.assertEqual(hidden.returncode, 0)
        log = pathlib.Path(__file__).resolve().parent / "due.log"
        if log.exists():
            log.unlink()

    def test_publish_failure_fails_the_step_and_skips_rebuild_commit_and_push(self):
        root = pathlib.Path(__file__).resolve().parent
        rebuilt = root / "due-rebuild.marker"
        committed = root / "due-commit.marker"
        pushed = root / "due-push.marker"
        for marker in (rebuilt, committed, pushed):
            if marker.exists():
                marker.unlink()
        script = """
        set -euo pipefail
        python3 publish_due_changes.py --now not-a-date | tee due.log
        """
        failed = subprocess.run(["bash", "-c", script], cwd=root, capture_output=True, text=True)
        self.assertNotEqual(failed.returncode, 0)
        # Later workflow steps run only when this step succeeds.
        if failed.returncode == 0:
            rebuilt.write_text("rebuilt")
            committed.write_text("committed")
            pushed.write_text("pushed")
        self.assertFalse(rebuilt.exists())
        self.assertFalse(committed.exists())
        self.assertFalse(pushed.exists())
        log = root / "due.log"
        if log.exists():
            log.unlink()

    def test_a_failed_replace_leaves_the_published_file_intact(self):
        import apply_published_changes as apc
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "officeholders.json"
            path.write_text('{"retrievedAt":"2026-12-31"}', encoding="utf-8")
            original = path.read_text(encoding="utf-8")
            real_replace = os.replace

            def boom(src, dst):
                raise OSError("rename failed")

            os.replace = boom
            try:
                with self.assertRaises(OSError):
                    apc.write_atomic(path, '{"retrievedAt":"broken"')
            finally:
                os.replace = real_replace
            self.assertEqual(path.read_text(encoding="utf-8"), original)
            leftovers = list(pathlib.Path(folder).glob("*.tmp"))
            self.assertEqual(leftovers, [])


class BuildOrderTests(unittest.TestCase):
    def test_one_build_renders_due_changes_and_a_second_build_changes_nothing(self):
        root = pathlib.Path(__file__).resolve().parent
        before = {
            path: path.read_bytes()
            for path in root.rglob("*")
            if path.is_file() and ".git" not in path.parts
        }
        try:
            subprocess.run(["python3", "build.py"], cwd=root, check=True, capture_output=True, text=True)
            statewide = json.loads((root / "whoserves/data/statewide.json").read_text(encoding="utf-8"))
            mirror = (root / "homerule/data/statewide.json").read_bytes()
            expected = json.dumps(statewide, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
            self.assertEqual(mirror, expected)
            import make_officials
            for code, name in make_officials.STATES.items():
                page = (root / "officials" / make_officials.slug_for(name) / "index.html").read_text(encoding="utf-8")
                for row in statewide["states"].get(code, []):
                    holder = (row.get("holder") or {}).get("name")
                    if holder:
                        self.assertIn(holder.replace('"', "&quot;"), page, "%s %s" % (code, row.get("key")))
            officeholders = json.loads((root / "whoserves/data/officeholders.json").read_text(encoding="utf-8"))
            self.assertTrue(officeholders.get("seats"))
            after_first = {
                path: path.read_bytes()
                for path in root.rglob("*")
                if path.is_file() and ".git" not in path.parts
            }
            subprocess.run(["python3", "build.py"], cwd=root, check=True, capture_output=True, text=True)
            after_second = {
                path: path.read_bytes()
                for path in root.rglob("*")
                if path.is_file() and ".git" not in path.parts
            }
            self.assertEqual(after_second, after_first)
        finally:
            current = {
                path: path.read_bytes()
                for path in root.rglob("*")
                if path.is_file() and ".git" not in path.parts
            }
            for path, content in before.items():
                if current.get(path) != content:
                    path.write_bytes(content)
            for path in current:
                if path not in before:
                    path.unlink()


FIXTURES = pathlib.Path(__file__).resolve().parent / "tests" / "fixtures" / "whoserves"


def statewide_row(payload, state, key):
    return next(row for row in payload["states"][state] if row["key"] == key)


class StampAdvanceTests(unittest.TestCase):
    def setUp(self):
        import apply_published_changes as apc
        self.apc = apc
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.saved = (apc.LIVE, apc.STATEWIDE, apc.MIRROR)
        apc.LIVE = self.tmp / "officeholders.json"
        apc.STATEWIDE = self.tmp / "statewide.json"
        apc.MIRROR = self.tmp / "mirror.json"
        apc.LIVE.write_bytes((FIXTURES / "officeholders.json").read_bytes())
        apc.STATEWIDE.write_bytes((FIXTURES / "statewide.json").read_bytes())
        apc.MIRROR.write_bytes(apc.LIVE.read_bytes())

    def tearDown(self):
        self.apc.LIVE, self.apc.STATEWIDE, self.apc.MIRROR = self.saved
        shutil.rmtree(self.tmp)

    def stamps(self):
        officeholders = json.loads(self.apc.LIVE.read_text(encoding="utf-8"))
        statewide = json.loads(self.apc.STATEWIDE.read_text(encoding="utf-8"))
        return officeholders, statewide

    def test_publish_advances_stamps_after_a_plain_apply_and_a_second_run_changes_nothing(self):
        import live_accept
        import publish_due_changes as due
        now = datetime(2027, 1, 1, 18, 30, tzinfo=timezone.utc)
        self.apc.apply(now)
        officeholders, statewide = self.stamps()
        self.assertEqual(officeholders["retrievedAt"], "2026-12-31")
        self.assertEqual(statewide["updatedAt"], "2026-12-31")
        self.assertEqual(due.publish(now), "updated")
        officeholders, statewide = self.stamps()
        self.assertEqual(officeholders["retrievedAt"], "2027-01-01")
        self.assertEqual(statewide["updatedAt"], "2027-01-01")
        self.assertLessEqual(officeholders["retrievedAt"], "2027-01-01")
        keys = {state: {row["key"] for row in rows} for state, rows in statewide["states"].items()}
        self.assertIsNotNone(live_accept.accept_payload(officeholders, "2026-12-31", len(officeholders["seats"]), now))
        self.assertIsNotNone(live_accept.accept_statewide(statewide, "2026-12-31", keys, now))
        self.assertIsNone(live_accept.accept_payload(officeholders, "2027-01-01", len(officeholders["seats"]), now))
        self.assertEqual(due.publish(now), "unchanged")
        again, again_sw = self.stamps()
        self.assertEqual(again["retrievedAt"], "2027-01-01")
        self.assertEqual(again_sw["updatedAt"], "2027-01-01")

    def test_stamps_do_not_advance_before_the_change_is_due(self):
        import publish_due_changes as due
        before = datetime(2026, 12, 31, 15, 35, tzinfo=timezone.utc)
        self.apc.apply(before)
        officeholders, statewide = self.stamps()
        old = (officeholders["retrievedAt"], statewide["updatedAt"])
        self.assertEqual(due.publish(before), "unchanged")
        officeholders, statewide = self.stamps()
        self.assertEqual((officeholders["retrievedAt"], statewide["updatedAt"]), old)
        self.assertEqual(officeholders["seats"]["sldl:ia:1"][0]["name"], "J.D. Scholten")

    def test_january_3_publish_sets_congress_120_and_advances_the_stamp(self):
        import live_accept
        import publish_due_changes as due
        noon = datetime(2027, 1, 3, 17, 5, tzinfo=timezone.utc)
        self.apc.apply(noon)
        self.assertEqual(due.publish(noon), "updated")
        officeholders, statewide = self.stamps()
        self.assertEqual(officeholders.get("congress"), 120)
        self.assertEqual(officeholders["retrievedAt"], "2027-01-03")
        self.assertEqual(statewide["updatedAt"], "2027-01-03")
        self.assertIsNotNone(live_accept.accept_payload(officeholders, "2026-12-31", len(officeholders["seats"]), noon))
        self.assertEqual(due.publish(noon), "unchanged")

    def test_already_current_names_and_stamps_publish_as_unchanged(self):
        import publish_due_changes as due
        now = datetime(2027, 1, 1, 18, 30, tzinfo=timezone.utc)
        self.assertEqual(due.publish(now), "updated")
        officeholders, statewide = self.stamps()
        before = (
            officeholders["retrievedAt"],
            statewide["updatedAt"],
            officeholders.get("congress"),
            statewide_row(statewide, "mi", "governor")["holder"]["name"],
            statewide_row(statewide, "tx", "attorney_general")["holder"]["name"],
        )
        self.assertEqual(before[0], "2027-01-01")
        self.assertEqual(before[1], "2027-01-01")
        self.assertEqual(due.publish(now), "unchanged")
        again, again_sw = self.stamps()
        self.assertEqual(
            (
                again["retrievedAt"],
                again_sw["updatedAt"],
                again.get("congress"),
                statewide_row(again_sw, "mi", "governor")["holder"]["name"],
                statewide_row(again_sw, "tx", "attorney_general")["holder"]["name"],
            ),
            before,
        )


class StatewideMetadataTests(unittest.TestCase):
    def setUp(self):
        import apply_published_changes as apc
        self.apc = apc
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.saved = (apc.LIVE, apc.STATEWIDE, apc.MIRROR)
        apc.LIVE = self.tmp / "officeholders.json"
        apc.STATEWIDE = self.tmp / "statewide.json"
        apc.MIRROR = self.tmp / "mirror.json"
        apc.LIVE.write_bytes((FIXTURES / "officeholders.json").read_bytes())
        apc.STATEWIDE.write_bytes((FIXTURES / "statewide.json").read_bytes())
        apc.MIRROR.write_bytes(apc.LIVE.read_bytes())

    def tearDown(self):
        self.apc.LIVE, self.apc.STATEWIDE, self.apc.MIRROR = self.saved
        shutil.rmtree(self.tmp)

    def statewide(self):
        return json.loads(self.apc.STATEWIDE.read_text(encoding="utf-8"))

    def test_effective_change_rewrites_publisher_and_verified_at(self):
        now = datetime(2027, 1, 1, 18, 30, tzinfo=timezone.utc)
        self.assertTrue(self.apc.apply(now))
        statewide = self.statewide()
        michigan = statewide_row(statewide, "mi", "governor")
        texas = statewide_row(statewide, "tx", "attorney_general")
        self.assertEqual(michigan["holder"]["name"], "Jocelyn Benson")
        self.assertEqual(michigan["sourcePublisher"], "Michigan Secretary of State")
        self.assertEqual(michigan["verifiedAt"], "2027-01-01")
        self.assertNotIn("url", michigan["holder"])
        self.assertNotIn("photo", michigan["holder"])
        self.assertEqual(texas["holder"]["name"], "Nathan Johnson")
        self.assertEqual(texas["sourcePublisher"], "Texas Secretary of State")
        self.assertEqual(texas["verifiedAt"], "2027-01-01")
        self.assertNotIn("url", texas["holder"])
        self.assertNotIn("photo", texas["holder"])
        first = self.apc.STATEWIDE.read_bytes()
        self.assertFalse(self.apc.apply(now))
        self.assertEqual(self.apc.STATEWIDE.read_bytes(), first)

    def test_before_effective_restores_prior_holder_metadata(self):
        after = datetime(2027, 1, 1, 18, 30, tzinfo=timezone.utc)
        before = datetime(2026, 12, 31, 15, 35, tzinfo=timezone.utc)
        self.apc.apply(after)
        self.apc.apply(before)
        statewide = self.statewide()
        michigan = statewide_row(statewide, "mi", "governor")
        texas = statewide_row(statewide, "tx", "attorney_general")
        self.assertEqual(michigan["holder"]["name"], "Gretchen Whitmer")
        self.assertEqual(michigan["sourcePublisher"], "Office of Governor Gretchen Whitmer")
        self.assertEqual(michigan["verifiedAt"], "2026-11-24")
        self.assertEqual(michigan["sourceUrl"], "https://www.michigan.gov/whitmer/about")
        self.assertEqual(texas["holder"]["name"], "Ken Paxton")
        self.assertEqual(texas["sourcePublisher"], "Office of the Attorney General of Texas")
        self.assertEqual(texas["verifiedAt"], "2026-11-24")
        self.assertEqual(texas["sourceUrl"], "https://www.texasattorneygeneral.gov/about-office")


def _person_urls(holder):
    contact = holder.get("contact") if isinstance(holder.get("contact"), dict) else {}
    return " ".join(
        str(value)
        for value in (holder.get("photo"), holder.get("url"), contact.get("email"), contact.get("form"))
        if value
    ).lower()


def _surname(name):
    parts = [part for part in __import__("re").findall(r"[A-Za-z']+", name or "") if part]
    return parts[-1].lower() if parts else ""


class HolderReplacementTests(unittest.TestCase):
    def setUp(self):
        import apply_published_changes as apc
        self.apc = apc
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.saved = (apc.LIVE, apc.STATEWIDE, apc.MIRROR)
        apc.LIVE = self.tmp / "officeholders.json"
        apc.STATEWIDE = self.tmp / "statewide.json"
        apc.MIRROR = self.tmp / "mirror.json"
        apc.LIVE.write_bytes((FIXTURES / "officeholders.json").read_bytes())
        apc.STATEWIDE.write_bytes((FIXTURES / "statewide.json").read_bytes())
        apc.MIRROR.write_bytes(apc.LIVE.read_bytes())

    def tearDown(self):
        self.apc.LIVE, self.apc.STATEWIDE, self.apc.MIRROR = self.saved
        shutil.rmtree(self.tmp)

    def test_applying_a_change_drops_the_previous_holder_from_contact_urls(self):
        now = datetime(2027, 1, 1, 18, 30, tzinfo=timezone.utc)
        self.assertTrue(self.apc.apply(now))
        officeholders = json.loads(self.apc.LIVE.read_text(encoding="utf-8"))
        statewide = json.loads(self.apc.STATEWIDE.read_text(encoding="utf-8"))
        nc = officeholders["seats"]["sldl:nc:105"][0]
        self.assertEqual(nc["name"], "Ken McCool")
        self.assertNotIn("cotham", _person_urls(nc))
        self.assertNotIn("photo", nc)
        self.assertNotIn("email", nc.get("contact") or {})
        iowa = officeholders["seats"]["sldl:ia:1"][0]
        change = next(c for c in wc.load_changes() if c["seat"] == "sldl:ia:1")
        self.assertEqual(iowa["name"], change["newName"])
        self.assertNotIn(_surname(change["oldName"]), _person_urls(iowa))
        michigan = statewide_row(statewide, "mi", "governor")
        texas = statewide_row(statewide, "tx", "attorney_general")
        self.assertEqual(michigan["holder"]["name"], "Jocelyn Benson")
        self.assertNotIn("whitmer", _person_urls(michigan["holder"]))
        self.assertNotIn("photo", michigan["holder"])
        self.assertEqual(texas["holder"]["name"], "Nathan Johnson")
        self.assertNotIn("paxton", _person_urls(texas["holder"]))
        self.assertNotIn("photo", texas["holder"])

    def test_congress_successors_do_not_keep_the_previous_member_contact(self):
        before = datetime(2027, 1, 3, 16, 59, tzinfo=timezone.utc)
        after = datetime(2027, 1, 3, 17, 5, tzinfo=timezone.utc)
        self.apc.apply(before)
        officeholders = json.loads(self.apc.LIVE.read_text(encoding="utf-8"))
        self.assertEqual(officeholders["seats"]["rep:al:1"][0]["name"], "Barry Moore")
        self.apc.apply(after)
        officeholders = json.loads(self.apc.LIVE.read_text(encoding="utf-8"))
        house = officeholders["seats"]["rep:al:1"][0]
        senate = officeholders["seats"]["sen:al"][1]
        self.assertEqual(house["name"], "Jerry L. Carl")
        self.assertEqual(senate["name"], "Barry Moore")
        self.assertNotIn("moore", _person_urls(house))
        self.assertNotIn("tuberville", _person_urls(senate))
        self.assertNotIn("photo", house)
        self.assertNotIn("photo", senate)
        self.assertNotIn("M001212", json.dumps(house))
        self.assertEqual(house.get("url"), "https://clerk.house.gov/members")
        self.assertEqual(senate.get("url"), "https://www.senate.gov/senators/")
        self.assertEqual(officeholders["seats"]["sen:al"][0]["name"], "Katie Boyd Britt")


class MissingContactFallbackTests(unittest.TestCase):
    def test_officials_card_omits_missing_email_photo_and_profile(self):
        html = make_officials.seat_card(
            "Governor",
            {"name": "Incoming Holder", "party": "I"},
        )
        self.assertIn("Incoming Holder", html)
        self.assertNotIn("mailto:", html)
        self.assertNotIn("<img", html)
        self.assertNotIn("<a ", html)
        self.assertNotIn("href=\"\"", html)

    def test_officials_card_prints_email_only_when_one_is_present(self):
        html = make_officials.seat_card(
            "US Representative",
            {
                "name": "Incoming Holder",
                "url": "https://clerk.house.gov/members",
                "photo": "",
                "contact": {"email": "", "phone": ""},
            },
        )
        self.assertIn("https://clerk.house.gov/members", html)
        self.assertNotIn("mailto:", html)
        self.assertNotIn("<img", html)
        self.assertNotIn("href=\"\"", html)


class PublishWorkflowTests(unittest.TestCase):
    def test_due_changes_workflow_stages_every_published_data_path(self):
        import apply_published_changes as apc
        root = pathlib.Path(__file__).resolve().parent
        workflow = (root / ".github" / "workflows" / "whoserves-due-changes.yml").read_text(encoding="utf-8")
        add_lines = [line.strip() for line in workflow.splitlines() if line.strip().startswith("git add ")]
        self.assertTrue(add_lines, "whoserves-due-changes.yml has no git add line")
        staged = " ".join(add_lines)
        # LIVE, STATEWIDE, MIRROR, and the statewide copy build.py writes for
        # old app builds. Omitting the last of those left it unstaged, and
        # git pull --rebase then refused to publish.
        paths = [
            apc.LIVE.relative_to(root).as_posix(),
            apc.STATEWIDE.relative_to(root).as_posix(),
            apc.MIRROR.relative_to(root).as_posix(),
            "homerule/data/statewide.json",
        ]
        for path in paths:
            self.assertIn(path, staged, path)

    def test_due_changes_workflow_keeps_hourly_cron_and_adds_january_3_slots(self):
        root = pathlib.Path(__file__).resolve().parent
        workflow = (root / ".github" / "workflows" / "whoserves-due-changes.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "23 * * * *"', workflow)
        self.assertIn('cron: "7 17 3 1 *"', workflow)
        for line in (
            'cron: "12 18 3 1 *"',
            'cron: "18 19 3 1 *"',
            'cron: "27 20 3 1 *"',
            'cron: "33 21 3 1 *"',
            'cron: "38 22 3 1 *"',
            'cron: "44 23 3 1 *"',
        ):
            self.assertIn(line, workflow)


if __name__ == "__main__":
    unittest.main()
