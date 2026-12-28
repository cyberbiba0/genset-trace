"""Behavioral tests with synthetic loads and known energy totals."""

import unittest
from datetime import datetime, timedelta, timezone

from genset_trace import Sample, analyze


START = datetime(2026, 1, 15, 12, tzinfo=timezone.utc)


def reading(minutes, watts=6000):
    return Sample(START + timedelta(minutes=minutes), watts, 0, 0, 0)


class EnergyTests(unittest.TestCase):
    def test_power_balance_in_both_directions(self):
        report = analyze([
            Sample(START, 7000, 1000, 1500, 2500),  # 2 kW, exactly at cutoff
            Sample(START + timedelta(minutes=5), 4000, 1000, -2000, -1000),
            reading(10, 0),
        ], factor=1.1)
        self.assertEqual(report.samples, 3)
        day, = report.days
        self.assertEqual(day.observed_s, 900)
        self.assertEqual(day.unknown_s, 0)
        self.assertEqual(day.runtime_s, 300)
        self.assertAlmostEqual(day.energy_kwh, 0.55)  # 6 kW × 1.1 × 5/60 h
        run, = report.runs
        self.assertEqual(run.start, START + timedelta(minutes=5))
        self.assertEqual(run.end, START + timedelta(minutes=10))
        self.assertAlmostEqual(run.energy_kwh, day.energy_kwh)

    def test_custom_threshold_and_off_samples(self):
        rows = (reading(i * 5, w) for i, w in enumerate([0, 100, 1500, 1501]))
        report = analyze(rows, threshold_w=1500)
        self.assertEqual(report.samples, 4)
        self.assertEqual(report.days[0].runtime_s, 300)
        self.assertAlmostEqual(report.days[0].energy_kwh, 1.501 / 12)

    def test_irregular_spacing_and_last_interval(self):
        report = analyze([reading(0), reading(2, 3000)], interval_s=240)
        run, = report.runs
        self.assertEqual(run.duration_s, 360)
        self.assertEqual(run.end, START + timedelta(minutes=6))
        self.assertAlmostEqual(run.energy_kwh, 0.4)  # 2 min at 6 kW + 4 at 3 kW

    def test_gap_caps_energy_and_separates_runs(self):
        report = analyze([reading(0), reading(20)])
        day, = report.days
        self.assertEqual((day.observed_s, day.unknown_s), (600, 900))
        self.assertEqual([r.duration_s for r in report.runs], [300, 300])
        self.assertAlmostEqual(day.energy_kwh, 1.0)

    def test_missing_channel_is_unknown_even_when_load_is_high(self):
        for index in range(4):
            with self.subTest(channel=index):
                values = [6000, 0, 0, 0]
                values[index] = None
                missing = Sample(START + timedelta(minutes=5), *values)
                report = analyze([reading(0), missing, reading(10)])
                day, = report.days
                self.assertEqual((day.observed_s, day.unknown_s), (600, 300))
                self.assertEqual(len(report.runs), 2)
                self.assertAlmostEqual(day.energy_kwh, 1.0)

    def test_no_detected_generator(self):
        report = analyze([Sample(START, 7000, 3000, 2500, 1500)])
        self.assertEqual(len(report.runs), 0)
        day, = report.days
        self.assertEqual((day.observed_s, day.runtime_s, day.energy_kwh), (300, 0, 0))


class CalendarTests(unittest.TestCase):
    def test_one_run_split_across_local_days(self):
        # Helsinki is two hours ahead of UTC in January.
        start = START.replace(hour=21, minute=58)
        rows = [Sample(start + timedelta(minutes=m), 6000, 0, 0, 0) for m in (0, 5)]
        report = analyze(rows, timezone="Europe/Helsinki")
        first, second = report.days
        self.assertEqual((first.date, second.date), ("2026-01-15", "2026-01-16"))
        self.assertEqual((first.runtime_s, second.runtime_s), (120, 480))
        self.assertAlmostEqual(first.energy_kwh, 0.2)
        self.assertAlmostEqual(second.energy_kwh, 0.8)
        run, = report.runs
        self.assertEqual(run.duration_s, 600)
        self.assertAlmostEqual(run.energy_kwh, first.energy_kwh + second.energy_kwh)

    def test_clock_changes_do_not_create_or_erase_energy(self):
        for iso in ("2026-03-08T06:55:00+00:00", "2026-11-01T05:55:00+00:00"):
            with self.subTest(start=iso):
                start = datetime.fromisoformat(iso)
                rows = [Sample(start + timedelta(minutes=m), 6000, 0, 0, 0) for m in (0, 5)]
                report = analyze(rows, timezone="America/New_York")
                day, = report.days
                run, = report.runs
                self.assertEqual((day.observed_s, day.unknown_s), (600, 0))
                self.assertEqual(run.duration_s, 600)
                self.assertAlmostEqual(day.energy_kwh, 1.0)


class ValidationTests(unittest.TestCase):
    def test_empty_duplicate_and_reversed_inputs(self):
        for times in ((), (0, 0), (10, 5)):
            with self.subTest(times=times), self.assertRaises(ValueError):
                analyze(reading(m) for m in times)

    def test_naive_timestamp(self):
        with self.assertRaises(ValueError):
            analyze([Sample(START.replace(tzinfo=None), 6000, 0, 0, 0)])

    def test_nonfinite_measurements(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                analyze([Sample(START, 6000, 0, value, 0)])

    def test_invalid_parameters(self):
        for options in ({"interval_s": 0}, {"factor": -1}, {"threshold_w": -1},
                        {"factor": float("nan")}, {"timezone": "Invalid/Zone"}):
            with self.subTest(options=options), self.assertRaises(ValueError):
                analyze([reading(0)], **options)


if __name__ == "__main__":
    unittest.main()
