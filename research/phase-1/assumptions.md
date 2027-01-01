# Technical appendix: model assumptions and definitions

Version 0.1, 2026-12-28. All numbers are experimental inputs unless explicitly identified as computed results. Sources in `models/` and `simulator/index.html` are authoritative for exact scheduling. No protected or confidential operational data is required.

## A. Scope and units

- **Five Pairs** in all seven detailed Python studies; a Pair is one PO and one Pilot Developer unless a counterfactual staffing/roster case overrides this.
- **12 weeks, 60 working days, 28 quarter-hour slots/day, 1,680 slots.** No weekends, public holidays or overtime. A standard individual has 35 scheduled hours/week. This is a hypothetical work schedule, not the historical calendar of any client.
- **Proposal vs build:** all detailed Python studies start with two approved builds per Pair (10 total); each subsequent approval creates two builds. An open proposal includes preparation, customer wait, evidence, revision and pending review. Each release is one build package. The Mini uses one candidate/feature card that can become one released package, and starts empty. Never combine absolute release counts across families.
- Most scenarios have abundant synthetic work. PO/Hydra limited-demand cases allow a maximum two new proposals per Pair per week. Open proposal limits include items waiting on customers or review; unlimited means effectively 999. Mini cap controls all pre-release phases, including intent and build; observation and feedback are not included.
- Seeds, all configurations and the case-specific dictionaries are retained in run-level CSV and source. Python PRNG streams differ by model. Matched seeds aid comparison but are not perfectly common random numbers when resource policies alter which random draws occur.
- There is no trained model, actual LLM inference, organisational culture learning, external market research, actual developer effort or invoice. All human and agent-related time are simulated.

## B. Detailed Python timing and resource assumptions

| Activity | Base input / implementation detail | Source or variation |
|---|---|---|
| Calendar | For `day % 20 == 19`: whole day blocked; day 18 after 4h; day 9 first 1h; Friday last 0.5h. PO also Monday first 0.25h, Tuesday first 1h. | In the normal 12-week schedule this yields 4.375h PO and 3.125h Dev fixed hours/week. Hydra charges scheduled-present individuals. |
| Intent | 8 hours per four new proposals (intent allocation and preparation), charged as PO time. | Varies across model implementations; not measured. |
| Research | 4h preparation and 2h final evidence, 6h total. | PO experiment varies research to 10h. Developer can assist specified segments, not owner approval. |
| Customer wait | Base random delay 1.5–4.5 workdays, rounded to quarter-hours. | Uses per-proposal RNG; no actual interviews or user judgments. |
| Council revision | Probability 25% per review, extra prep/evidence and wait; continue until Go or horizon. | Detailed Python models do not permanently reject proposals; Mini caps revisions and can discard. |
| Council service | Two voters; 1h live review in early A-D and stress controls; live PO involved. Early E tier mix 60% 15min / 30% 60min / 10% 90min. Guide-aligned model uses 60% 15min async / 40% 60min live; stress 40% async. | Early scenarios are historical experimental policies, not current framework rules. Council service windows are calendar- and policy-specific. |
| Build | Typical 5 human hours (flow source `dev=19` plus final slot); isolated PO/Hydra uses `effort=4*build`. Four hours of agent-related elapsed wait following early progress; three joint 15min checkpoints. | Build-effort experiment varies 5,7,8,10h; PO hard case uses 10h. Checkpoint PO time is also required, not allocated to full co-presence. |
| Release | Finite Platform queue in flow and Council families: 3h/day service, 0.5h/release, up to 6/day; 10% PO exceptions, 0.5h. Isolated PO/Hydra automatic release delay 0.75h and no finite shared Platform capacity. | No real deployment/test; model release counts exposure proxy only. |
| Learning | Two 0.5h follow-up tasks due one and two weeks after release. | No actual adoption, customer sentiment, defect arrival or feedback severity. |
| Work sharing | Priority rules: eligible research/evidence/follow-up, approved build work where allowed, no change to accountability. | Baseline no explicit setup cost; selected sensitivities charge 0.25h when task type changes. Model assumes interchangeable competence for permitted work. |

In early flow and Council simulations, PO time includes fixed time, discovery, exception handling, co-work, follow-up, review and eligible Build support; Dev time includes fixed time, build, discovery help and switch overhead. "Spare" and empty/blocked time are scheduling classifications, not human idleness or measured productive time. Explicit capacity does not cover every role's entire real job. No cross-model normalisation of releases is justified.

### Council policies

The early stress family explores fixed live review, shared work, cap, extra hour, tiered, priority, flexible and switching policies; the exact cases are in `models/council/council.py`. The guide-aligned family uses two voters (Orchestrator and Architect); async decisions 15min per voter, live 60min per voter with presenting PO. The model only represents durations, without deliberation quality or conflicts in judgment. Fixed blocks are two hours/day, except explicit three-hour alternatives. Priority dispatches async first; flexible allocates slots across classes; coverage protects short check-ins. Adaptive adds a one-hour window if two or more live requests are pending or oldest request has waited two working days, on available days. Live lateness threshold >5 workdays; async threshold >1 workday (28 slots). Report completed-decision late ratios and pending overdue separately. No independent measurement of correct Go/No-Go, customer harm, or timeliness of actual release approval.

### PO experiments

A fixed; B targeted Developer discovery/follow-up; C two-way pull including eligible Build work by PO; D shared specialist (counterfactual, not a defined framework role); E two full-time POs per domain. Main capped four open proposals. Stress groups: uncapped, demand2, 10h build, 10h research, first four available hours/week removed from either role, 15min activity switching. Council and shared release queues are unconstrained in this family, but the PO spends one hour per review. Headcount excludes shared functions common to all configurations. Throughput/person is 12-week releases divided by Pair-level people including hypothetical specialist. It is not labour productivity in units of customer value.

### Hydra schedule, capacity and charged work

- Standard: 35h PO, 35h Developer. Equal: two 17.5h POs and one 35h Developer. PO-only: two 21h POs, one 35h Dev. Full Hydra: two 21h POs and two 21h Devs. Partners work Mon–Wed / Wed–Fri; equal 17.5h roster uses 3.5h on Wednesday each. Each 21h individual has three full days.
- Vacation week independent per individual, sampled from weeks 2–11. Full-time individuals: two random sick days excluding vacation; part-time: one plus 20% chance of another; only scheduled days can be sick. No correlated absences, resignation, capacity ramp-up or skill differences.
- Base handover charges 45min scheduled Wednesday to each partner plus 0.5h write/read per partner at start/end of week. Repair: each incoming partner shift has 15% chance of requiring two hours. Base expected full scheduled handover = 2.5 person-hours per role/domain/week before repair; actual charged time depends on attendance and availability. Where the intended charging windows cannot be fully serviced, record unserved time; the implementation does not guarantee simultaneous face-to-face handover.
- High-friction case: 90min overlap per partner and 30% mismatch chance. Protected group removes 10% of attended time by reserving slots (rounding), not observing human recovery. Limited group caps proposals at two/week. Backup adds a named substitute up to 2h on second and later consecutive days without coverage (subject to fixed time); donor capacity is not displaced elsewhere. This is an optimistic continuity bound.
- `attended`: actual scheduled-present PO hours per individual-week, mean over weeks with attendance. `work`: recorded occupied time incl. overhead and handover per such week. `busy`: total occupied / total attended. `high`: share of attended individual-weeks with busy >= 90%. `days_no_po` and `days_no_dev`: days without rostered present person per domain averaged over five domains. They count coverage, not calendar days to complete specific tasks. `po_hand + po_repair`: mean charged person-hours per domain per week.
- Full-pay Hydra salary assumption is a cost illustration, not observed payroll. A two-person role at equal full salaries costs twice the single-person role; PO-only increase is salary-weighted. No agent fees, shared roles, recruiting, transition, employment benefits or full Scrum comparator included. Occupancy does not imply actual stress or mental health.

## C. Compact interactive JavaScript model

Original HTML scheduling engine in `simulator/index.html`, with one private client reference removed from explanatory copy; no external API. The batch harness extracts the embedded engine and modifies only base RNG seed injection. Simulation also uses quarter-hour slots over 60 seven-hour days but has distinct workflow service and scheduling.

| Parameter | Default or stress |
|---|---|
| Pairs | 5 reference; sensitivity 2,4,5,6,8,10,12,15 |
| PO and Dev | 7h/day each; no separate standard fixed meeting calendar in Mini; support variant lets Dev assist eligible discovery/feedback work |
| Build effort | 20,10,4h; labels reference, 2x,5x imply reduction, not observed AI speed |
| Intent | 2h PO plus 0.25h Orchestrator per proposal; high dependency stress 3h PO and 0.75h Orchestrator |
| Orchestrator | 1h/day, distinct resource for coordination; shares voting constraints with Council |
| Discovery | 4h prep, three-day customer wait, 2h evidence; 25% revision chance, max two revisions followed by discard on failed additional decision |
| Council | 60% low-risk async; short 15min decision vs one-hour live; 3h/day in sensitivity reference (the engine BASE defaults to 2h, overridden by the UI and named sensitivity configs), 1–4h alternative. Orchestrator cannot be double-booked |
| Build | 45min joint co-work/checks, 4h agent elapsed wait, adjustable human effort; pooled work incurs additional context-transfer time |
| WIP | 4 per Pair, only pre-release. Candidate starts only if under cap; feedback outside cap |
| Platform | 3h/day, 0.5h supervised Tier2 service, Tier1 automatic release 0.25h elapsed; 10% exceptions 0.5h PO. Platform constraint stress 0.25h/day |
| Feedback | Observation 5–10 workdays then 0.5h PO review; 30% chance extra 0.5h Feedback Pack; 25% chance such a pack generates a candidate |
| Harness incident | Week 5, fixed 14h repair; supervised Platform releases pause during repair; automatic low-risk releases can continue. No generated defective artefacts or fault detection |
| Scheduled disruption | PO pair 1 absent week 4, Developer in Pair 1 absent week 6, half Platform capacity week 8 |
| Pooling | Dedicated, neighbour cohort, all available Devs. Original PO retains ownership. Additional ~1h Dev context work and 15min joint handover; no skill mismatch or learned Scribe benefit |
| Hydra proxy | Two overlapping three-day role schedules, includes 2.75h weekly handover budget; not detailed Hydra study. No payroll or independent random leave beyond optional disruption |

All Mini results computed with `results/mini/cases.json` settings; exact runtime state logic in HTML. A blocked card allocates fractional blocked wait to requesting resources; **current constraint** = most total blocked-package hours over trailing 5 workdays, ties determined by fixed resource order; **whole-run constraint** integrates all steps. Wait counts are not service utilisation or a causal estimate. Lead time is average workdays for released features only from entry until exposure; unreleased WIP censored. Stress cases deliberately change resource availability. The animation uses one fixed seed; it is a visual example, not a representative sample.

## D. Data, limits and provenance

All public CSVs are synthetic. Do not equate simulation rows with survey or field observations. A private baseline exploration was not a successful independent predictive validation and is not included. Calibration with actual effort, delay and quality distributions and blind evaluation remain necessary. The model does not quantify customer value, architecture coherence, compliance, usability or defect detection. It does not substitute for field testing or governance decisions.

Published guide checked at blob `aa479396f409d1c0b9ea812c8742e05da3565590`; uncommitted draft considered separately (SHA256 `9b46a19ed6430b27eee2c71cecc9ab2715bf9a8fe99f1819aa4ec230b830493d`). Published text uses four Stream accountabilities, one shared Scribe service and independent Platform Engineering serving Streams. No added role is proposed by this research. The simulated Platform capacity pool is not an empirically sized staffing role. The framework's five-to-eight-Pair hypothesis is not proved.
