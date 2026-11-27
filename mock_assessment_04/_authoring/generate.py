"""Fixture authoring only. Do not read before attempting the exercise."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
rng = np.random.default_rng(40427)
cutoff = pd.Timestamp("2026-11-24 00:00:00", tz="UTC")
n_customers = 1550
customers = pd.DataFrame({
    "customer_id": [f"C{i:05d}" for i in range(n_customers)],
    "registered_at": pd.to_datetime(rng.integers(1577836800, 1748736000, n_customers), unit="s", utc=True),
    "age_years": rng.integers(18, 81, n_customers).astype(float),
    "region": rng.choice(["North", "South", "East", "West"], n_customers),
    "membership": rng.choice(["Basic", "Plus"], n_customers, p=[.73, .27]),
})
latent = rng.normal(0, .45, n_customers)
n = 3000
booked = pd.Timestamp("2026-06-01", tz="UTC") + pd.to_timedelta(rng.integers(0, 153*24*60, n), unit="m")
future = pd.Timestamp("2026-11-20", tz="UTC") + pd.to_timedelta(rng.integers(0, 4*24*60, 140), unit="m")
booked = booked.append(future)
n = len(booked)
ci = rng.integers(0, n_customers, n)
lead = rng.integers(2, 16, n)
scheduled = (booked + pd.to_timedelta(lead, unit="D")).normalize() + pd.to_timedelta(rng.choice([8, 10, 13, 16, 18], n), unit="h")
service = rng.choice(["Repair", "Installation", "Inspection"], n, p=[.5, .3, .2])
channel = rng.choice(["Web", "Phone", "Partner"], n, p=[.55, .3, .15])
travel = rng.gamma(2.5, 9, n)
fee = np.array([{"Repair": 80, "Installation": 150, "Inspection": 45}[x] for x in service]) + rng.normal(0, 8, n)
deposit = rng.random(n) < np.where(customers.membership.to_numpy()[ci] == "Plus", .7, .35)
logit = -2.0 + .07*(lead-6) + .024*(travel-20) + .75*(channel == "Partner") - .75*deposit + .65*(scheduled.hour == 8) + latent[ci]
logit += .35 * (booked.month >= 10)
prob = 1 / (1 + np.exp(-logit))
noshow = rng.random(n) < prob
is_observed = (scheduled <= cutoff) & (rng.random(n) > .025)
status = np.where(is_observed, np.where(noshow, "No-show", "Attended"), "Pending")
resolved = scheduled + pd.to_timedelta(rng.integers(1, 7, n), unit="h")
resolved = pd.Series(resolved).where(is_observed)
df = pd.DataFrame({
    "booking_id": [f"B{i:05d}" for i in range(n)],
    "customer_id": customers.customer_id.to_numpy()[ci],
    "booked_at": booked,
    "scheduled_at": scheduled,
    "service_type": service,
    "booking_channel": channel,
    "estimated_travel_minutes": travel.round(1),
    "quoted_fee_cu": fee.round(2),
    "deposit_paid": np.where(deposit, "Yes", "No"),
    "status": status,
    "resolved_at": resolved,
    "arrival_delay_minutes": np.where(is_observed & ~noshow, rng.normal(3, 9, n).round(1), np.nan),
})
# Export defects are deliberate. They are not the business signal.
df.loc[rng.choice(n, 130, replace=False), "estimated_travel_minutes"] = np.nan
df.loc[rng.choice(n, 50, replace=False), "booking_channel"] = np.nan
df.loc[rng.choice(n, 8, replace=False), "quoted_fee_cu"] = -99
df.loc[rng.choice(n, 3, replace=False), "estimated_travel_minutes"] = -12
df.loc[rng.choice(n, 3, replace=False), "estimated_travel_minutes"] = [210, 250, 285]
df.loc[rng.choice(n, 6, replace=False), "customer_id"] = [f"X{i:05d}" for i in range(6)]
for col, values in [("status", {"Attended": " attended ", "No-show": "NO-SHOW", "Pending": "pending"}), ("booking_channel", {"Web": " web ", "Phone": "PHONE", "Partner": "partner"})]:
    ix = rng.choice(n, 110, replace=False)
    df.loc[ix, col] = df.loc[ix, col].replace(values)
df["deposit_paid"] = df["deposit_paid"].astype(object)
ix = rng.choice(n, 70, replace=False)
df.loc[ix, "deposit_paid"] = df.loc[ix, "deposit_paid"].replace({"Yes": "Y", "No": "N"})
customers.loc[rng.choice(n_customers, 55, replace=False), "age_years"] = np.nan
customers.loc[rng.choice(n_customers, 3, replace=False), "age_years"] = [0, 190, -8]
contacts = []
for i in range(n):
    attempts = int(rng.choice([0, 1, 2, 3], p=[.3, .4, .23, .07]))
    for j in range(attempts):
        ts = booked[i] + (scheduled[i] - booked[i]) * ((j+1)/(attempts+1))
        if ts > cutoff:
            continue
        reached = bool(rng.random() < (.38 if noshow[i] else .78))
        contacts.append([f"R{len(contacts):05d}", f"B{i:05d}", ts, rng.choice(["SMS", "Call"]), "Reached" if reached else "No response", 3.0 if j == 0 else 4.0])
for i in range(5):
    contacts.append([f"R{len(contacts):05d}", f"Z{i:05d}", pd.Timestamp("2026-10-01", tz="UTC"), "Call", "No response", 4.0])
contacts = pd.DataFrame(contacts, columns=["contact_id", "booking_id", "attempted_at", "channel", "result", "cost_cu"])
for frame, count, name in [(df, 18, "bookings"), (customers, 7, "customers"), (contacts, 11, "contacts")]:
    export = pd.concat([frame, frame.sample(count, random_state=404)], ignore_index=True).sample(frac=1, random_state=404).reset_index(drop=True)
    export.to_csv(DATA / f"{name}.csv", index=False)

sections = [
    ("markdown", "# Mock assessment 04: prevent missed appointments\n\nRead `BRIEF.md`. Use `.venv-py311`. Use a 45-minute hard stop, with a progress update at minute 30. All files are provided at the start. Explain your approach aloud and use both Python and SQL.\n\nThis is synthetic practice, not an official or predicted assessment."),
    ("markdown", "## 1. Opening approach\nState the business decision, prediction time, unit of analysis, target, and proposed evaluation. Explain your priorities aloud."),
    ("markdown", "Your reasoning:"),
    ("code", "import pandas as pd\n\nbookings = pd.read_csv('data/bookings.csv')\ncustomers = pd.read_csv('data/customers.csv')\ncontacts = pd.read_csv('data/contacts.csv')"),
    ("markdown", "## 2. Inspect, clean, and join\nRecord corrections, exclusions, coverage, and table grains. Preserve raw data. Explain missing-value and unusual-value decisions."),
    ("code", ""),
    ("markdown", "Preparation decisions and counts:"),
    ("markdown", "## 3. Summary statistics and useful plot\nShow numerators, denominators, unknown outcomes, and useful segment comparisons. Summarise contacts without multiplying booking rows."),
    ("code", ""),
    ("markdown", "Interpretation:"),
    ("markdown", "## 4. Analytical method and predictive model\nDefine feature availability, a justified train/holdout split, preprocessing, a baseline, and one simple model. Report a confusion matrix and one metric beyond accuracy. Discuss the 20% call-capacity policy; implementing it is optional. Avoid tuning for the timed core."),
    ("code", ""),
    ("markdown", "Why this method? What does it establish, and what does it not establish?"),
    ("markdown", "## 5. SQL\nReproduce one useful summary. State the grain and cleaning stage of the SQL input."),
    ("code", ""),
    ("markdown", "## 6. Validation\nShow at least three meaningful checks across preparation, modelling, and evaluation."),
    ("code", ""),
    ("markdown", "## 7. Recommendation\nGive a 90-second explanation and record 3-5 supporting bullets. Give evidence, uncertainty, limitations, and a concrete next action."),
    ("markdown", "Your recommendation:"),
    ("markdown", "## Submission\nElapsed time:\n\nResources and assistance used:\n\nUnfinished work:\n\nOptional extension:"),
]
cells = []
for kind, source in sections:
    c = {"cell_type": kind, "metadata": {}, "source": source.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    cells.append(c)
notebook = {"cells": cells, "metadata": {"kernelspec": {"display_name": ".venv-py311", "language": "python", "name": "python3"}, "language_info": {"name": "python", "version": "3.11"}}, "nbformat": 4, "nbformat_minor": 5}
for i, c in enumerate(cells):
    c["id"] = f"assessment04-{i:02d}"
(ROOT / "assessment.ipynb").write_text(json.dumps(notebook, indent=2), encoding="utf-8")
print("Created data and candidate notebook.")
