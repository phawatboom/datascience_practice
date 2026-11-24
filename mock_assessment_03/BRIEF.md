# Mock practical assessment 03 ? Should we launch the new checkout?

This synthetic practice exercise is designed around the 30?45 minute collaborative format you supplied. It is not an official company assessment. The task and difficulty are chosen for preparation.

## Client brief

An online retailer randomly assigned eligible visitors to checkout A (current) or B (redesigned). Assignment persists across visits. The product director wants a recommendation about launching B and asks whether its impact differs between mobile and desktop visitors.

The decision metric is the fraction of assigned visitors with at least one successfully paid order within 72 hours of assignment. The business considers an absolute increase of 2 percentage points commercially worthwhile, provided paid revenue per assigned visitor does not fall by more than 5%. These are decision thresholds, not a statement about statistical certainty.

All exports were taken at **2026-10-17 00:00:00 UTC**. Use UTC throughout. Assignment timestamps mark the first exposure to the allocated checkout. There was no intervention besides checkout assignment, and eligible visitors were randomised independently with equal probability. The observation window is inclusive of assignment and 72 hours later. Payments outside that window belong to the operational history but do not contribute to the specified metric. Refunds, taxes, margins and retention outcomes are unavailable.

## Provided files

### data/assignments.csv

| Column | Definition |
|---|---|
| visitor_id | Randomisation unit. The intended grain is one assignment per visitor |
| variant | Allocated checkout, A or B |
| assigned_at | First exposure to the allocated checkout |
| device_at_assignment | Mobile or Desktop at first exposure |

### data/sessions.csv

| Column | Definition |
|---|---|
| session_id | Identifier for a visit |
| visitor_id | Visitor identifier |
| started_at | Session start timestamp |

A visitor can have several sessions. This table can help you inspect exposure and repeat visits.

### data/payments.csv

| Column | Definition |
|---|---|
| payment_id | Identifier for a payment attempt |
| order_id | Order identifier. An order can have a failed attempt followed by a successful attempt |
| visitor_id | Visitor identifier, which may be absent from the assignment export |
| attempted_at | Time of the payment attempt |
| status | Paid or Failed. Paid establishes a successful purchase even if the amount is missing |
| amount_cu | Captured amount in a common currency CU when Paid. Failed attempts capture no revenue |

The extracts may contain quality issues. Multiple successful orders per visitor are legitimate. Do not assume every payment belongs to this experiment or its specified window. If an amount is unknown, report the resulting revenue coverage limitation. Do not invent a paid amount.

## Your assignment ? 45 minutes

**First 5 minutes.** Explain the business question, your proposed unit of analysis, metric definitions, eligible observation period and major assumptions. Ask clarifying questions or state how you will resolve ambiguity.

**Next 10 minutes.** Inspect the files and prepare a defensible analytical population. Document corrections, exclusions and unmatched records with counts. Check that joining or aggregating the files preserves the intended unit.

**Next 15 minutes.** Compare A and B on the specified primary metric and revenue guardrail, with sample sizes and numerators. Examine the mobile/desktop comparison. Report what is measured and how incomplete observation and missing data affect interpretation. Include at least one useful plot. Choose an analytical method that answers the question and explain it. Model fitting is optional.

**Next 5 minutes.** Write one SQL query reproducing a meaningful part of your analysis. You may put cleaned tables in an in-memory SQLite database. State which stage of preparation your SQL inputs represent.

**Final 10 minutes.** Validate at least three assumptions or calculations with meaningful checks. Give a 90-second verbal recommendation and a short written conclusion. State whether the evidence supports the commercial thresholds, how certain you are, what should happen next, and what the data cannot establish. Formal hypothesis testing is optional if you can explain an alternative way to assess uncertainty.

## Working conditions

Use the `.venv-py311` kernel in `assessment.ipynb`. Paths are relative to this directory, for example `data/assignments.csv`. All required packages are already installed.

Attempt the core exercise without AI coding assistance. Official documentation and autocomplete are allowed in this mock. Speak your intended approach aloud before major steps, and narrate meaningful problems and changes of direction. If working with the assistant as an interviewer, submit your opening explanation before asking for technical help. Asking for clarification is welcome. Record any implementation help used.

This exercise tests prioritisation. A clear, validated partial answer can earn credit. After 45 minutes, save your work and note what remains. Do not repeatedly alter your approach based only on the most favourable result.

## Evaluation rubric

- Framing and analytical method, 20 points
- Wrangling and correct population/metrics, 30 points
- Validation and uncertainty, 20 points
- SQL, 10 points
- Business recommendation and collaborative communication, 20 points

These are practice scores. No answer key is supplied. `INTERVIEWER_PROMPTS.md` contains follow-up questions. Read it after producing your initial result, or have someone ask the questions during the mock.

## Optional 10-minute extension

Quantify uncertainty around the primary difference using a justified interval or resampling approach at the experimental unit. Explain whether your decision changes. State how you would design a follow-up if the commercial decision remains uncertain.
