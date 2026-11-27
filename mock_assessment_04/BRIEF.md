# Mock practical assessment 04: prevent missed appointments

This is a synthetic practice case, not an official assessment or a prediction of the exact task you will receive. It uses a collaborative practical format with a business question, imperfect exports, and an end-to-end analytical task.

## Client brief

A home-service company loses technician time when customers do not attend booked appointments. The operations director wants to prioritise additional reminder calls using a risk score calculated **immediately when a booking is created**. Calls can cover at most **20% of new bookings**. The proposed policy will be used for bookings created from **25 November 2026** onward.

Recommend whether the data supports a controlled pilot of model-based prioritisation. Identify useful operational patterns, build and evaluate one predictive model, and explain what evidence is still needed before claiming that calls reduce missed appointments.

Exports were taken at **24 November 2026, 00:00 UTC**. Use UTC throughout. Appointments are not randomly assigned to reminders or booking channels. No causal effect of reminders is supplied. All identifiers are fictional; amounts use a common currency, CU.

## Session format and timing

Practise as a **30-45 minute shared-coding session**, matching the HackerRank format you supplied: all files available at the start, Python and SQL, and discussion of your approach as you work. The local notebook is a convenient practice workspace; it does not reproduce HackerRank's interface, package availability, or exact assessment content.

Use **45 minutes as the hard stop**. At minute 30, give a brief progress update: your strongest finding, a model result if available, and what you would prioritise with the remaining time. Do not silently spend the entire session cleaning or tuning.

| Minutes | Task |
|---|---|
| 0-4 | Explain the question, prediction time, unit, target, and approach |
| 4-14 | Clean the important issues and validate the booking-level joins |
| 14-21 | Produce a useful segment summary and one labelled plot |
| 21-32 | Fit a baseline and one simple model; evaluate on a justified holdout |
| 32-37 | Write a SQL summary and check it against Python |
| 37-45 | Complete three checks and give a 90-second recommendation |

**Minimum complete submission:** one cleaned booking-level table; one useful segment summary and plot; one SQL query; a baseline and one simple model with a justified split and evaluation; three checks; and a spoken recommendation. The numbered tasks below define these outputs. Optional extensions are not part of the timed core. If time runs out, explain what remains and why it matters.

For a strict **30-minute version**, use 3 minutes to frame, 9 to prepare, 5 for a summary and SQL, 8 for a simple model and checks, and 5 to explain results and limitations. Skip the plot in this shorter version if necessary and describe the plot you would make. A reasoned partial result is acceptable; do not claim a model was validated if you did not evaluate it.

## Data dictionary

### `data/bookings.csv`

Intended grain: one booking per `booking_id`. A customer can make multiple legitimate bookings. Historical bookings run from June through October 2026; an additional recent November cohort represents current operations.

| Column | Definition and availability |
|---|---|
| booking_id | Booking identifier; known at creation |
| customer_id | Customer identifier; known at creation, but the profile export may not contain it |
| booked_at | Creation timestamp and model scoring time |
| scheduled_at | Planned appointment timestamp; known at creation |
| service_type | Repair, Installation, or Inspection; known at creation |
| booking_channel | Web, Phone, or Partner; known at creation |
| estimated_travel_minutes | Estimated technician travel time; known at creation; zero or more minutes is possible; there is no supplied upper validity bound |
| quoted_fee_cu | Quoted service fee at creation; valid fees are strictly positive |
| deposit_paid | Whether a deposit had already been paid at creation; expected Yes/No, with possible export aliases |
| status | Final operational outcome if resolved: Attended or No-show. Pending means the outcome is unknown, even if the scheduled date is in the past |
| resolved_at | Time the final outcome was recorded, missing if unresolved |
| arrival_delay_minutes | Realised customer arrival delay; may be negative for early arrival; unavailable at booking creation and absent for no-shows or unresolved appointments |

There are no cancellations or reschedules in this exercise. Define the target as 1 for a resolved No-show and 0 for a resolved Attended booking. Unknown outcomes are not negative labels. A booking is eligible for supervised evaluation only when its scheduled appointment has occurred and its final outcome was recorded by the export cutoff. Apply the same logic when simulating historical training dates: labels must have been available by the simulated fitting date. Explain how unavailable outcomes affect the evaluation population.

### `data/customers.csv`

Intended grain: one profile per `customer_id`. These profile attributes were recorded at registration and are stable throughout this exercise; they are not updated using later outcomes.

| Column | Definition |
|---|---|
| customer_id | Customer identifier |
| registered_at | Account registration time |
| age_years | Age recorded at registration; valid range 18–100 inclusive for this fictional adult-only service |
| region | North, South, East, or West |
| membership | Basic or Plus membership at registration |

### `data/contacts.csv`

Intended grain: one reminder attempt per `contact_id`. A booking can have zero, one, or several reminders. Contact attempts take place after booking creation. The export contains only attempts recorded by the cutoff. The reminder process was not randomised.

| Column | Definition |
|---|---|
| contact_id | Attempt identifier |
| booking_id | Associated booking; may not appear in the booking export |
| attempted_at | Reminder attempt time |
| channel | SMS or Call |
| result | Reached or No response |
| cost_cu | Cost of that attempt |

## Required work

### 1. Prepare and validate

- Inspect shapes, types, category values, missingness, duplicates, dates, and unusual numeric values. State which issues you correct, retain, or exclude and why. Do not assume every unusual value is an error.
- Standardise categories and parse timestamps and numeric fields as needed. Preserve the raw exports.
- Join customer attributes and summarise contacts to produce one row per booking. Validate the join relationships and account for unmatched records. Keep bookings without contacts or customer profiles unless you justify otherwise.
- Engineer at least one useful feature from information available at booking creation. Explain which columns can and cannot be used for prediction.

### 2. Describe the business

- Report booking counts, known-outcome counts, unknown-outcome counts, and no-show rates with explicit numerators and denominators.
- Compare one useful segmentation, for example service type or booking channel. Include group sizes, time coverage, and missing-data coverage.
- Summarise contacts by booking before joining: attempt count and total cost are sufficient. Explain why a contacted/uncontacted comparison would not establish that reminders work. A full analysis of contact outcomes is optional.
- Produce at least one labelled plot that helps the director make a decision.

### 3. Select and evaluate an analytical method

- Explain why classification, rather than a different analytical method, fits the proposed scoring decision. Distinguish this from evaluating whether reminders cause improvement.
- Choose a training/final holdout design appropriate to future deployment. Use a fixed simple model without tuning for the timed core; a separate validation set is needed if you make data-driven model or threshold choices. Customers can recur. Explain the implications of your split, repeated customers, label availability, and any outcome exclusions.
- Fit one simple baseline and one model of your choice. Logistic regression or a small tree-based model is enough. Fit imputers, encoders, scaling, and other learned preprocessing on training data only.
- Report sample sizes and positive-label prevalence in each split. Compare baseline and model using at least one justified metric beyond accuracy. Include a labelled confusion matrix and explain the decision threshold. Default settings are sufficient if you explain their limitations.
- Explain how you would turn scores into a policy covering at most 20% of bookings and which operational metric you would use. Implementing that policy is an extension, not required in the timed core.
- Keep the final holdout untouched until the approach is fixed. Explain uncertainty and why predictive performance does not establish financial benefit or prevention of no-shows. Numerical uncertainty intervals are optional for this timed core.

### 4. SQL, checks, and recommendation

- Write one SQL query reproducing a useful booking-level summary. State whether its input is raw or cleaned and identify its grain.
- Include at least three meaningful validation checks across joins, population, metrics, and model evaluation. Explain what each check protects against.
- Give a 90-second recommendation and record 3-5 supporting bullets. State whether to pilot, what evidence supports that choice, what is uncertain, and how you would evaluate a pilot fairly. Avoid promising a specific uplift without evidence.

## Optional extension: 15 minutes

Choose one, rather than attempting everything:

1. Evaluate the **20% call-capacity policy** on the untouched holdout: select at most floor(0.20 * evaluated bookings), break ties without outcomes, and report selected count, precision, fraction of no-shows captured, and expected yield from selecting the same number randomly.
2. Add a temporal history feature using only events whose outcomes were already available when each booking was created. Validate its timing.
3. Compare a second simple model or estimate uncertainty in the capacity-policy metrics using a resampling unit you can justify.
4. Propose a randomised pilot: eligibility, allocation, primary outcome, capacity constraints, evaluation window, and evidence needed for a rollout decision. Do not invent effect-size or cost assumptions as facts.

## Practice rubric

| Area | Points |
|---|---:|
| Business framing and analytical method | 15 |
| Cleaning, joins, population, and feature availability | 25 |
| Summary statistics and useful plot | 15 |
| Baseline, model, evaluation design, and operational metrics | 25 |
| SQL and meaningful checks | 10 |
| Recommendation, uncertainty, and communication | 10 |

## Working conditions

Use `assessment.ipynb` and the existing `.venv-py311` environment. Paths are relative to this folder, for example `data/bookings.csv`. pandas, scikit-learn, and matplotlib are installed; Python's sqlite3 is sufficient for SQL. Model fitting is required for this exercise, but tuning and complex models are not.

Treat all three CSVs and this brief as files supplied at the start. Use Python and SQL during the attempt, and narrate meaningful decisions and tradeoffs rather than describing every keystroke. The practice environment has the listed packages; check the actual HackerRank environment at the start of the real session.

Attempt the timed core without AI coding assistance. Official documentation and autocomplete are allowed. Explain your approach aloud before major steps, record any assistance used, and save outputs, elapsed time, unfinished work, and limitations. `INTERVIEWER_PROMPTS.md` is for a partner or for after your first attempt. `_authoring/` contains fixture-generation code; do not read it before attempting the assessment. There is no candidate-facing answer key.
