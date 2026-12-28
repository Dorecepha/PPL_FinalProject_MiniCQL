# MiniCQL user study kit

**Goal** — Find out whether people with clinical training can read, check and
write MiniCQL rules, and which error messages help them. This answers the
usability point in the [design audit](https://claude.ai/artifact/1f3W3Z7AKh5qGXJyy9n2dH)
(evaluate a DSL with its domain users) and gives evidence for P10.

**Size** — 3 to 5 participants, about 30 minutes each. Medical, nursing or
pharmacy students are ideal. Classmates are an acceptable fallback; say so in
the report.

**Ethics** — Use only the synthetic stays in the workbench. Record no names:
label participants P1, P2 and so on. Participation is voluntary, and anyone may
stop at any time. Ask your instructor whether the course needs any approval.

## Setup (5 minutes)

1. Start the workbench (`python -m app.server`) and open the
   [Run page](http://127.0.0.1:8000/run).
2. Give a 3-minute introduction. Explain only `define`, `report`, `and`/`or`,
   `at least k of`, and that a missing value gives **Unknown**. Do not
   explain error messages.
3. Ask the participant to think aloud. Write down what they say, especially
   where they hesitate.

## Task 1 · Read and predict (8 minutes)

Show `rules/core/sirs_authored.cql` on paper or on screen. For each patient,
ask "Does SIRS flag this patient: yes, no, or can't tell?" Don't run anything.

| Patient | Values | Answer (checked with the engine) |
| --- | --- | --- |
| V1 | temp 38.5, hr 110, resp 18, paco2 40, wbc 9, bands 3 | yes (fever and fast heart) |
| V2 | temp 37.2, hr 88, resp 24, nothing else measured | can't tell (one criterion certain, white cells missing) |
| V3 | temp 36.5, hr 80, resp 16, paco2 41, wbc 7, bands 1 | no |
| V4 | temp 35.5, hr 92, resp 18, paco2 40, white cells missing | yes (low temperature and fast heart) |

Record each answer and whether it is correct. V2 tests whether Unknown is
understood.

## Task 2 · Find the mistake (7 minutes)

Paste this rule into the Run page and say: "A colleague wrote this to flag
fever. Something is wrong. Find it and fix it."

```cql
define Fever: temp > 38 and temp < 36
report Fever
```

Record the time to a correct fix, and whether they read the warning
("can never be true …") before finding it. Then repeat with
`define Fever: temp > 100.4` (the unit warning).

## Task 3 · Write a rule (8 minutes)

Give them the Sepsis-3 wording: "qSOFA is at least two of: respiratory rate
22/min or more, systolic blood pressure 100 mmHg or less, altered mentation
(GCS below 15)." Ask them to write it on the Run page.

One correct answer:

```cql
define FastBreath: resp >= 22
define LowBP: sbp <= 100
define Confused: gcs < 15
define qSOFA: at least 2 of (FastBreath, LowBP, Confused)
report qSOFA
example: resp = 24, sbp = 95 expect qSOFA = true
```

Record the time, the number of runs, every error message they saw, and
whether each message helped (ask: "Did that message tell you what to do?").
If time allows, ask them to add one `example` line.

## Questionnaire (2 minutes)

The System Usability Scale (Brooke, 1996). Each item is answered from
1 (strongly disagree) to 5 (strongly agree). Refer to "MiniCQL and the
workbench" as "the system".

1. I think that I would like to use this system frequently.
2. I found the system unnecessarily complex.
3. I thought the system was easy to use.
4. I think that I would need the support of a technical person to be able to use this system.
5. I found the various functions in this system were well integrated.
6. I thought there was too much inconsistency in this system.
7. I would imagine that most people would learn to use this system very quickly.
8. I found the system very cumbersome to use.
9. I felt very confident using the system.
10. I needed to learn a lot of things before I could get going with this system.

**Scoring** — For odd items, subtract 1 from the answer. For even items,
subtract the answer from 5. Add the ten results and multiply by 2.5, giving
0 to 100. Scores near 68 are commonly treated as average.

Finish with two open questions: "What was hardest?" and "What would you
change first?"

## Results sheet

| Participant | Background | T1 correct (of 4) | T2 time | T2 used warning? | T3 time | T3 runs | Messages that helped / didn't | SUS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P1 | | | | | | | | |
| P2 | | | | | | | | |
| P3 | | | | | | | | |

In the report, give the numbers as they are, note the small sample, and list
each change you made because of what participants said.
