"""Synthetic comparison. Run from the project root as python -m examples.compare_day."""
from datetime import datetime, timedelta, timezone

from genset_trace import Sample, analyze, compare

start = datetime(2026, 1, 15, tzinfo=timezone.utc)
# Simulate a constant load of 4 kW. A generator covers the first hour.
rows = (Sample(start + timedelta(minutes=i * 5), 4000, 0, 0, 0 if i < 12 else 4000)
        for i in range(288))
report = analyze(rows)
print(f"Estimated energy: {report.days[0].energy_kwh:.2f} kWh")
check = compare(report, {"2026-01-15": 4.2})
print(f"Absolute error: {check.mae_kwh:.2f} kWh")
