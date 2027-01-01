---
title: "When development stops being the bottleneck"
subtitle: "A simulation-based stress test of the Atomic Stream operating model"
author: "Julia Waanders"
date: "28 December 2026 | Working paper v0.1 | Review draft"
lang: en
geometry: margin=21mm
fontsize: 11pt
documentclass: article
colorlinks: true
linkcolor: teal
urlcolor: teal
toc: true
toc-depth: 2
---

# Abstract

Agentic software delivery may reduce implementation effort without removing the human constraints on customer discovery, prioritisation, validation, governance and release. This working paper examines that proposition through **Atomic Stream**, a proposed operating model in which a Product Owner (PO) and a Pilot Developer (abbreviated Developer below) form a domain-owning Atomic Pair, supported by agents and shared Stream functions. Rather than assuming that a smaller team delivers more, the study asks where constraints move when implementation accelerates and whether alternative staffing, work allocation and decision policies improve flow.

Seven archived stochastic, discrete-time simulation studies were reproduced from their original source, covering 7,950 runs across 91 configurations. A further interactive-model sensitivity study used 1,300 runs across 26 configurations. All archived run and summary fields matched the fresh reruns within declared numerical tolerances. The interactive engine also passed 243 combinations of its public dropdown settings and per-step consistency checks. This establishes computational reproducibility, not empirical validity.

In a five-Pair illustrative model, reducing assumed implementation effort from 20 to four human hours raised mean 12-week releases from 89.1 to 138.7; the dominant final-week constraint moved from Developer to PO in all 50 seeds at each extreme. In a separate workload study, targeted Developer assistance raised mean output by 7.7% without additional headcount. A constrained Council model showed that risk-tiered decisions and flexible coverage could improve throughput and decision timeliness. At 12 Pairs, the shared Orchestrator was the dominant constraint in 40 of 50 runs, demonstrating that scaling can expose further bottlenecks. A full two-person-per-role Hydra roster increased simulated releases by 9.8% but doubled direct Pair payroll under equal salary assumptions. None of these effects demonstrates realised customer value, quality, human wellbeing or financial return.

The findings are best interpreted as conditional stress tests and priorities for field experimentation, not forecasts of a particular organisation. The paper proposes traceable changes to the framework and a small prospective validation protocol. All public experiments use synthetic tasks; no customer records, LLM agents, confidential operational data or agent-behaviour observations are required to reproduce them.

**Keywords:** agentic delivery; operating-model design; constraint migration; discrete-time simulation; product governance; workload; organisational resilience.

# 1. Why simulate an operating model?

The starting observation is simple: building software and delivering customer value are not the same process. Even when AI-assisted implementation is fast, work may wait for a customer conversation, approval, decision, test, or release. A faster build service can expose a slower upstream or downstream service. In queueing terms, flow depends on arrival rates, service rates and variability, not merely on the capacity of one activity [1].

Atomic Stream is a hypothesis about the design of agent-assisted product delivery, not an established replacement for Scrum or Kanban. Its Pair is deliberately small: a Product Owner owns business outcomes and the continuous lifecycle of a product domain; a Developer owns implementation and technical integrity. Agents assist both humans. At the Stream level, an Orchestrator coordinates shared intent and dependencies, a Product Council resolves decisions under the applicable governance rules, a Platform Owner maintains shared infrastructure and agent harnesses, and a Scribe supports documentation and continuity. This study does not invent an additional permanent customer research role as part of the framework.

The research arose from a practical question: if one accelerates software development and preserves human accountability for customer outcomes, could the operating model inadvertently overload the PO or other shared decision makers? The more interesting task is not to rediscover that queues grow at constrained resources, but to identify which proposed governance, staffing and ownership arrangements deserve examination before a team reorganises.

## 1.1 Related work and contribution

The BCG Henderson Institute's work on change strategy uses agent-based models of employee influence to examine the dynamics of organisational change [2]. The present study is complementary, not a replication: it examines synthetic work packages, queues, capacity and decision policies rather than employee influence or adoption. The original aspiration to simulate a specific culture using context-aware AI personas remains a separate research question. No employee personas or company-specific decision models appear in this paper.

DORA's 2025 research describes AI as an amplifier of existing organisational conditions [3]. Evidence about developer productivity is also context dependent: a 2025 randomised experiment on experienced open-source developers found that the tools studied increased rather than reduced completion time in that setting [4]. Accordingly, the implementation multipliers here are experimental input values, not empirical measurements or forecasts of AI productivity. Sargent's distinction between verifying a model's implementation and validating its representation of a real system guides the audit [5]. NIST's generative AI risk-management guidance motivates the future quality and evaluation experiments, not any estimated defect detection rate [6].

## 1.2 Research questions

1. **Constraint migration:** Under which assumed build effort does the bottleneck move from implementation to human product work?
2. **Work allocation:** Can existing Developers help discovery and validation without adding staff? How do WIP limits affect the queue?
3. **Governance:** When does the Product Council become constrained? Can risk-based and adaptive review protect decision speed without sacrificing accountability?
4. **Resilience and economics:** What is the effect of overlapping rosters, absence, handover, and correction work on throughput and PO intensity?
5. **Stream topology:** When do shared functions constrain scale, and does sharing the build backlog outperform domain ownership once context transfer is charged?
6. **Quality and agency:** What can the simulations say about independent review, harness failures, evaluations and Scribe value, and what remains untested?

# 2. Model and experimental design

## 2.1 Atomic Stream loop

The study maps feature proposals and implementation packages to the following simplified flow, derived from the Atomic Stream guide [7]. Terminology is abbreviated for simulation and is not a replacement for the guide.

<div class="loop"><div>Intent <span>→</span> Discovery / PoC <span>→</span> Council decision</div><div class="down">↓</div><div>Build / checks <span>→</span> Release <span>→</span> Feedback / learning</div><p>Learning can generate new intent; product-domain accountability continues.</p></div>

Discovery and implementation can overlap. A PO may pull another proposal while a validated work package is in development or customer feedback is pending. A Developer may pull another approved package rather than block on one missing decision. Released features remain within their domain throughout maintenance, consolidation and retirement. The simulation includes follow-up work but not the full lifecycle economics.

The workflow is a stochastic, discrete-time resource/queue model: deterministic scheduling rules allocate bounded human capacity; pseudorandom draws provide delays, revisions, risk classes and absences. These are **not LLM agents**. There are no prompts, token charges, agent messages, learnt company culture or predictions of human behaviour. Simulated tasks travel through states and acquire resources subject to availability.

## 2.2 Separate experimental families

The experiments evolved iteratively as new questions arose. Their absolute outputs cannot be compared directly across families. All detailed Python studies simulate five domains across 60 workdays (12 weeks), at quarter-hour resolution. The compact JavaScript model uses a different representation, with one build package per approved proposal and variable Stream size.

| Family | Configs | Runs | Purpose |
|:--|--:|--:|:--|
| A-E flow | 5 | 500 | Work allocation, WIP and review policy |
| Build effort | 12 | 1,200 | Allocation vs build effort |
| Council early stress | 11 | 1,100 | Decision capacity experiments |
| Council guide-aligned | 8 | 800 | Risk classes, deadline and coverage |
| Council adaptive | 3 | 300 | Queue-triggered extra decision time |
| PO workload | 29 | 2,900 | Task sharing and counterfactual staffing |
| Hydra | 23 | 1,150 | Rosters, interruptions, handover |
| Mini sensitivity (new) | 26 | 1,300 | Bottleneck shift, topology, stress |
| **Total** | **117** | **9,250** | Model runs, not observations |

The detailed Python studies use seeds 100–199, except Hydra (100–149). Each Mini configuration runs on 50 matched seeds (20261227 + 7919 × index, index 0–49). Shared seeds help control variation, but event sequences can diverge when a policy changes the execution path. Quantiles describe Monte Carlo variation conditional on the specified model; they are not uncertainty intervals for a real company. No formal null-hypothesis test, sample-powered field study or probability of business success is claimed.

## 2.3 Core schedule and resource assumptions

| Assumption | Detailed Python studies |
|:--|:--|
| Horizon and capacity | 60 weekdays, 7 working hours per day per standard human, 15-minute slots |
| Initial state | One approved proposal per Pair; two build packages per approval |
| Intent/discovery | 8h intent each four proposals; 4h preparation + 2h customer evidence; customer delay 1.5–4.5 working days |
| Revision | 25% chance; additional preparation, evidence and customer wait; no permanent rejection in these studies |
| Implementation | Usually 5h human build effort, 4h agent-related elapsed wait; sensitivity up to 10h; 45min joint checks |
| Release and learning | 10% exceptions, 0.5h PO; follow-up tasks due at one and two weeks, 0.5h each |
| Fixed overhead | Recurring corporate/stream blocks, scheduled day restrictions, weekly coordination. Averaged 4.375h PO and 3.125h Developer per week in the standard detailed flow |
| Demand | Synthetic ongoing proposal supply; no estimated commercial demand curve |
| Council and Platform | Finite and scheduled in flow/Council families; unconstrained shared resources in isolated PO and Hydra families |

The feature is a modelling unit, not a fixed amount of customer value. Workload, validation quality, actual agent work, task complexity, dependencies, and absence are simplified. Detailed source-level assumptions, variation, units and exclusions are provided in the technical appendix (`assumptions.md`).

## 2.4 Outcomes and comparison rules

- **Releases:** completed simulated build packages in the 12-week observation window. Not equivalent to adopted or valuable features.
- **Lead time:** Mini completed-package elapsed working days from entry to simulated exposure. Right-censored unfinished packages excluded; a low mean can conceal a growing backlog.
- **WIP and queue:** counts at week 6 or 12, by explicitly defined state. The detailed four-open-proposal cap differs from the Mini cap of four pre-release packages per Pair.
- **Work intensity:** mean worked hours and the share of individual attended weeks at or above 90% of attended capacity, excluding leave from the denominator. This is not a measure of fatigue or mental health.
- **Dominant constraint:** Mini assigns blocked package time to a resource, using fractional attribution where multiple resources block progress. The most accumulated blocked time in the final five workdays is reported; this is a queue-based diagnostic, not a causal marginal-capacity estimate.
- **Governance timeliness:** late completed decisions divided by completed decisions of the relevant tier, with pending overdue reviews separately reported.

# 3. Results: from implementation to product work

## 3.1 Constraint migration

The Mini model isolates the effect of changing implementation effort while maintaining the same five-Pair capacity and workflow. The labels 2× and 5× mean 20h reduced to 10h and 4h respectively. They do not refer to observed AI acceleration.

| Human build effort | Mean releases | P10–P90 | Lead days | Final-week constraint |
|:--|--:|:--|--:|:--|
| 20h | 89.1 | 86–91 | 11.7 | Dev 50/50 |
| 10h | 124.5 | 119–130 | 8.5 | PO 37/50; Dev 13/50 |
| 4h | 138.7 | 134–145 | 7.7 | PO 50/50 |

As implementation accelerates, output improves less than the assumed speed-up. Five times faster implementation does not produce five times more releases because other services must still perform their work. At four human build hours, PO capacity is the diagnosed dominant constraint under every tested seed; constraining Council or Platform capacity can move the diagnostic again.

![Constraint migration across five-Pair scenarios; 50 matched runs per setting.](figures/constraint-shift.png){width=95%}

A crucial limitation is that this result depends on the specified relative task durations and fixed human checks. It is not proof that the PO is the bottleneck in any organisation using AI. In practice the effect could be smaller, larger, reversed, or influenced by demand quality.

## 3.2 Work-in-progress and overlapping work

The A-E study subjected five Pairs to deliberately restrictive one-hour Council reviews. Its control did not have a proposal cap. The scenarios then introduced Dev help, broad two-way help, a cap and tiered review.

| Scenario | PO h/wk | Dev h/wk | Council pending | Releases |
|:--|--:|--:|--:|--:|
| A fixed roles | 35.0 | 16.7 | 80.2 | 161.5 |
| B Dev help | 35.0 | 24.7 | 137.7 | 160.1 |
| C two-way pull | 35.0 | 29.3 | 170.5 | 161.6 |
| D four-proposal cap | 19.9 | 21.7 | 10.0 | 161.9 |
| E early tiered review | 26.2 | 27.1 | 3.2 | 229.1 |

At A-C, accelerating discovery or redistributing spare work mostly increased the pending approval queue. The WIP cap in D reduced the queue by 88% relative to A, with essentially unchanged releases. It prevented excess work rather than creating new decision capacity. Scenario E combined the earlier cap/work-sharing policy with tiered reviews; it improved output but more than a third of completed asynchronous decisions missed the model's target (33.82 late per 91.73 completed, pooled ratio 36.9%). The tier policy in E is historical, not the current guide-aligned configuration examined below.

These are useful face-validity checks against established flow principles, not independent validation. Overlap is implemented in the model rather than tested against a strictly sequential control; the study does not quantify the benefit of overlap alone.

## 3.3 Targeted task sharing

To isolate PO workload, the second experiment removed the shared Council/release capacity constraint. This intentionally creates conditions in which Pair capacity is the focus. Scenario B permits the Developer to help research preparation, evidence processing and follow-up **when their approved build cannot proceed**. Scenario C additionally permits the PO to assist build tasks. D adds a shared specialist as a counterfactual; E doubles POs.

| Policy | People | PO h/wk | Dev h/wk | Releases | Releases/person |
|:--|--:|--:|--:|--:|--:|
| A: fixed roles | 10 | 33.0 | 23.1 | 237.5 | 23.75 |
| B: targeted Dev help | 10 | 30.5 | 29.4 | 255.8 | 25.58 |
| C: broad two-way help | 10 | 29.2 | 28.6 | 246.6 | 24.66 |
| D: shared specialist | 11 | 30.8 | 25.5 | 266.0 | 24.18 |
| E: two full-time POs | 15 | 25.3 | 31.4 | 335.1 | 22.34 |

All 100 matched draws favoured B over A on release count. The mean paired gain was 18.35 releases (+7.7%); paired 10th–90th percentiles were +13 to +23. B used a mean 4.75 Developer hours/week for discovery. These workloads assume that Developer participation is effective; skill and quality equivalence are not established. The added specialist is not a recommended new framework role.

Sensitivity matters. Charging a 15-minute switch reduced B to 252.1 and C to 237.5. Removing four available PO hours each week reduced fixed-role output to 209.2 while removing four Developer hours left it at 237.4; the specific position of the removed hours matters. A separate effort model with a finite Council, four-proposal cap and switch costs found that at 5h build effort targeted discovery help delivered 228.1 vs 222.2 for fixed roles, while at 10h work broad help delivered 180.4 vs 171.9 for fixed roles. At intermediate settings broad help could cost throughput. Thus targeted help is a plausible default under the studied workload, not a universal optimum.

**Framework implication:** let the Pair flex who performs suitable work, without diluting the PO's accountability or the Developer's technical accountability. Enable Developer contribution to evidence gathering, prototyping and feedback analysis, not a requirement to fill every idle quarter-hour. Limit open work to avoid shifting inventory upstream.

# 4. Results: decision governance

A single Council decision policy can become a serial restriction even when each Pair has capacity. The guide-aligned experiments assigned 60% of decisions a low-risk asynchronous 15-minute requirement per voter and 40% a one-hour live decision. They measured timeliness as well as output. The low-risk target was one workday and the live target five workdays. These are illustrative operational thresholds, not evidence that these exact targets are appropriate everywhere.

| Decision policy | Releases | Pending at end | Tier 1 late | Live late |
|:--|--:|--:|--:|--:|
| Fixed 2h block | 236.2 | 2.44 | 32.48% | 0.05% |
| Async priority | 229.5 | 3.78 | 0.57% | 12.99% |
| Flexible allocation | 243.1 | 2.16 | 0.52% | 1.54% |
| Protected coverage | 243.2 | 1.81 | 0.12% | 1.45% |
| Adaptive capacity | 249.9 | 1.18 | 0.04% | 0% |
| Standing 3h + coverage | 251.5 | 0.50 | 0% | 0% |

Percentages are ratios of summed completed late decisions to summed completed decisions of the tier, not means of percentages; pending overdue decisions are excluded from those percentages and reported in the underlying CSV. Adaptive capacity added a one-hour decision window when at least two live reviews waited or the oldest live request had waited two working days, with exceptions for blocked calendar days. Extra time occurred on 18.96 of 60 days on average. Actual Council service per voter was about 7.57h/week, compared with about 7.67h/week under the standing 3h plus coverage policy. Reserved capacity and actual utilisation are not the same economic cost; both approaches require voters to be available.

When low-risk work decreased to 40%, protected coverage alone produced 210.5 releases, with about 22.6% of completed live decisions late. Adaptive coverage raised output to 243.6 and used an extra decision window on 31.48 days. Standing three-hour coverage delivered 245.4. Charging switching costs in the adaptive case reduced output to 239.9. Decision service matters; simply expediting asynchronous work can delay live decisions.

**Framework implication:** use risk-based delegation, protected asynchronous coverage and transparent decision service targets, with conditional overflow capacity. A Council should not be a routine approval gate for every low-risk release. The PO remains accountable for the product domain, and the release policy should be agreed as part of the approved PoC. The experiments do not establish decision accuracy, compliance or safety. A faster bad decision is not a benefit.

# 5. Results: Hydra, absence and human intensity

The Hydra experiment examines alternative schedules for continuity rather than assuming that more hours or more people always improve delivery. Standard staffing has one 35h PO and one 35h Developer per Pair. In the equal-capacity alternative, two POs each work 17.5h; in PO-only Hydra, two POs each work 21h while one Developer works 35h. Full Hydra uses two 21h individuals per role. Five domains are retained.

Each shared role has two partners on overlapping shifts: Monday–Wednesday and Wednesday–Friday, with half-day Wednesday for the equal-capacity case. Base handover charges a 45-minute overlap to both people, plus half an hour for write/read work per partner; a 15% chance of mismatch on an incoming shift triggers two hours of correction. The model also includes one vacation week plus random sick days. These assumptions are synthetic, not based on observed Hydra behaviour.

| Roster | People | PO worked h/att. wk | PO weeks ≥90% | Releases |
|:--|--:|--:|--:|--:|
| Standard Pair | 10 | 30.2 | 63.7% | 223.3 |
| Equal-capacity split PO | 15 | 15.2 | 72.5% | 209.7 |
| PO-only Hydra | 15 | 17.8 | 62.6% | 237.4 |
| Full Hydra | 20 | 17.4 | 56.5% | 245.2 |

The high-intensity metric decreases under full Hydra, not increases. Standard Pair PO workload was 89.6% of attended hours; full Hydra was 85.8%. Split PO without extra capacity actually increased the share of high-intensity attended weeks. In PO-only Hydra, individual hours fell substantially but remaining working time was still heavily occupied. The average charged PO handover plus repair was 2.65 person-hours/week per domain. Full Hydra high-friction assumptions (90-minute overlap and 30% mismatch chance) reduced output from 245.2 to 233.4 and increased high-intensity weeks to 62.4%.

In a standard Pair the simulations counted 7 days per domain with no PO available and 7 with no Developer. With two POs this fell to 5.74 PO-uncovered days; full Hydra also reduced days without a Developer to 5.73. More coverage did not eliminate absence. PO-only Hydra cannot protect against the sole Developer being unavailable; excess validated work can accumulate. Named backup tests were optimistic because donor work was not displaced in the model.

### Economic interpretation

Full Hydra increased releases by 9.8% (mean paired +21.9, P10–P90 +15.9 to +28.0) but doubled direct Pair headcount. If each individual, including those working shorter weeks, receives a full role salary, direct Pair payroll doubles. PO-only Hydra adds five POs (+50% headcount); the payroll increment depends on PO vs Developer compensation and excludes agents, shared functions and any change to other roles. There is no baseline comparison of entire Scrum-team payroll and no loaded cost or benefit estimate. Full Hydra also increases total scheduled capacity from 70 to 84 hours per domain per week. Equal-capacity split PO is a particularly useful control because it exposes coordination costs without adding capacity.

A shorter week is not automatically a lower-intensity week. Protecting 10% time mechanically lowered model occupancy: full Hydra output fell to 222.0 (vs 223.3 unprotected standard Pair), and high-intensity weeks fell to 43.6%. This is a trade-off worth testing, not proof of reduced burnout, improved retention, or increased creativity. Employers must decide how they value continuity, working time and human wellbeing rather than optimising exclusively releases per payroll euro.

**Framework implication:** Hydra is an optional, experimental arrangement, particularly for a constrained PO or critical domain. Do not prescribe it as the default or as a demonstrated wellbeing benefit. Compare coverage, actual hours and quality as well as output; test overlap, backup and full-pay assumptions before adoption.

# 6. Results: Stream size and backlog topology

## 6.1 Shared constraints emerge as the Stream grows

The Mini simulator's fast-build configuration holds shared capacity fixed as the number of Pairs increases. The Orchestrator has one hour/day for intake/dependency coordination; Council has three hours/day per voter and Platform three hours/day. This is intentionally a capacity stress test. It is not a full simulation of personnel, project complexity or the maximum viable span of control.

![Simulated throughput plateaus as shared services become constrained; final-week diagnostic frequency is shown below (50 runs per configuration).](figures/stream-size.png){width=95%}

| Pairs | Releases | Lead days | Most frequent constraint |
|--:|--:|--:|:--|
| 2 | 56.9 | 7.6 | PO (50/50) |
| 4 | 112.6 | 7.6 | PO (50/50) |
| 5 | 138.7 | 7.7 | PO (50/50) |
| 6 | 163.6 | 7.8 | PO (50/50) |
| 8 | 198.8 | 8.3 | PO (32/50) |
| 10 | 204.3 | 9.4 | Orchestrator (38/50) |
| 12 | 205.1 | 10.2 | Orchestrator (40/50) |
| 15 | 205.1 | 11.0 | Orchestrator (45/50) |

At eight Pairs, Council was diagnosed in 12 runs and Orchestrator in six. At twelve, Council was diagnosed in ten of 50 runs, Orchestrator in 40. The earlier animated example shows Council as the dominant resource at 12 Pairs for its selected seed. That is a valid individual simulation outcome, but not the most frequent result. The sensitivity study changes the interpretation: **shared Stream functions, not only the Council, should be monitored**.

At 12 Pairs, increasing Council from 3h/day to 4h/day raised mean releases to 209.9 (+4.8, paired P10–P90 0 to +10.3) and exposed Orchestrator in all runs. Under a synthetic high-dependency setting, mean releases fell to 69.8, with Orchestrator dominant in every run; this setting also triples Orchestrator effort per proposal and raises PO intent effort from two to three hours. It is a combined stress test, not an estimate of actual inter-team dependencies.

Separately, with five Pairs, restricting Council capacity to one hour/day reduced releases to 75.9 and made Council dominant in all runs. Restricting Platform to a quarter-hour/day reduced releases to 85.5 and made Platform dominant in all runs. Hence it is entirely possible for shared operational or governance roles to become constraints. These tests do not establish that a real Orchestrator, System Architect or Platform Engineering function can support precisely a given number of Pairs.

## 6.2 Dedicated, cohort or fully shared backlog?

Domain ownership has value beyond throughput: context, customer accountability and coherence. Three topology variants keep PO domain ownership fixed and change only which Developer may take an approved build. Dedicated restricts work to its own Developer; cohort permits a neighbouring Pair; shared permits any available Developer in the Stream. The latter policies charge about one hour of Developer context work plus a 15-minute joint handover, in addition to the model's ordinary checks.

| Setup | Dedicated | Cohort | Shared |
|:--|--:|--:|--:|
| 5 Pairs, fast build | 138.7 | 138.1 | 138.0 |
| 8 Pairs, fast build | 198.8 | 198.4 | 198.0 |
| 8 Pairs, slow build | 139.1 | 137.7 | 135.5 |

The Mini sensitivity model does not find a throughput advantage for sharing in these settings. At eight fast Pairs, the paired mean differences were -0.38 for cohort and -0.72 for shared; P10–P90 ranges cross zero. At eight slow Pairs, shared was -3.64 (P10–P90 -6 to -1). The assumptions include roughly homogeneous work, continuously available proposals and only restricted forms of knowledge transfer. Heterogeneous demand, long absences, specialised expertise, lifecycle changes and uneven domains could change the result. The evidence does not establish an optimum cohort size or a universal advantage for a shared backlog.

**Framework implication:** preserve domain ownership as the default. Make selective cross-Pair assistance possible with explicit capacity, context-transfer and priority rules; treat cohorts and pooled backlogs as hypotheses to test against actual demand imbalance.

# 7. Quality, the harness and independent judgment

The framework needs to distinguish operational speed from assurance. Removing dedicated tester or UX positions cannot remove the responsibility for testing, customer learning, accessibility or design quality. AI-assisted implementation and validation can share the same blind spots. Internal cross-Pair review can challenge business assumptions or technical correctness, but cannot independently establish customer value without real users.

The Mini contains a narrow disruption scenario: a fixed 14-hour harness repair starts in week five and supervised Platform releases are paused during repair; automatic low-risk releases can continue. Mean releases were 137.3 vs 138.7 without disruption. The absence stress scenario (one PO absent week 4, one Developer in the same Pair absent week 6, half Platform capacity week 8) produced 134.9. These are mechanical resource and release-policy scenarios, not tests of agent misbehaviour, defect detection, approval accuracy, incident incidence or learning. There is no evidence for a particular failure rate or for efficacy of quality gates.

A next study should seed faults of known types into a safe, synthetic or isolated repository: wrong requirement interpretation, missing permission checks, invalid tests, unauthorised action in a sandbox, and requirements drift. Use independent ground truth and blind gates, record which gate detects each fault, false positives, escaped defects, human effort, rework and time to recovery. Then measure whether a harness or eval update reduces recurrence on a *held-out*, fault-varied set. Compare the same task set with and without Scribe support, using quality of handover and retrieval, factual errors and time as outcomes; do not infer Scribe effectiveness from assumed communication costs.

Platform Engineering and the System Architect need capacity and a feedback route for harness failures; Pairs should report observed errors and define domain-specific acceptance/evaluation criteria. Platform Engineering should coordinate shared infrastructure fixes, versioning and regression evals; the System Architect retains architectural boundaries and escalation accountability. Where a shared harness causes a safety issue, restrictions should be attached to the affected capability, model, workflow or Stream, not treated as an automatic punishment of an individual Pair. Reinstatement must be based on verified remediation, not merely elapsed time. Risk-based cross-Pair review is a proposed control, not a finding of the simulation.

# 8. Verification, validity and limitations

## 8.1 What was verified

On 28 December 2026, the seven historical study programs were run again in fresh temporary directories using Python 3.12.16. All 7,950 run rows and 91 summary rows matched the archived CSVs when keyed by configuration and seed, comparing 275,010 fields with numerical tolerance relative 10^-12 and absolute 10^-10. No mismatches were found. The audit includes machine-readable results and logs.

An independent aggregation script read 9,250 run-level records and calculated 3,531 summaries, checked unique seeds, finite metrics, and selected work conservation, capacity and WIP bounds appropriate to each model. The exact Mini HTML engine was extracted for a Node batch harness, changing only seed injection for sensitivity runs; it passed per-step feature conservation, non-negative remaining work, capacity and WIP checks for all 243 dropdown combinations at the example seed and 1,300 additional runs (some settings overlap by design). This is not exhaustive program verification or independent implementation validation. No failures on these checks should be interpreted as no possible bugs.

The publication package contains the archived Python sources and CSVs, the Mini HTML and JS batch harness, independent calculations, seed-level outputs, figures and reproducibility logs. It requires no network access or model API for rerunning the computational study.

## 8.2 What was not validated

A private retrospective review of operational ticket histories and calendar timing was used earlier to explore whether a realistic flow baseline could be built. The attempted replay did not consistently outperform a simple calendar baseline across lead time, WIP and rework. Timestamps are not effort measurements; recorded changes need not coincide with work; case mix, unlogged meetings and implementation practices may change. Since the outcomes were already seen, it cannot be held out as independent predictive validation. No private client records, identifiers, private metrics, or extracted tickets are included. The public release studies are **synthetic, not calibrated to or benchmarked against that client**.

The most important limits are structural:

- **Assumption-driven capacity:** both the location and strength of the constraint depend on assigned effort, calendars, precedence, availability and arrival assumptions. Faster implementation is an input.
- **No empirical population:** the 9,250 records are runs of related models; not independent companies, people, or observed releases. Multiple configurations are exploratory; selective emphasis and iterative design may favour apparent improvements.
- **No behavioural AI:** no LLM role reasoning, actual agent actions, agent tokens, learned culture, team competence or empirical customer response. Latency and revision distributions are proxies.
- **Limited quality and value:** workload, queue length and release counts do not measure correctness, usability, adoption, revenue, safety, defect leakage or entire lifecycle value. Simulated checks do not catch real faults.
- **Finite horizon:** warm-start in Python, cold-start Mini, incomplete work at the end, transient queues, possible censoring and different unit definitions prevent direct cross-model throughput comparisons.
- **Shared functions:** isolated PO/Hydra models deliberately remove finite Council/Platform restrictions; scaling Mini uses fixed shared capacity; Scribe benefits are not quantified. Real roles may have other obligations and competing Streams.
- **Simplified labour economics:** no loaded payroll, inference, API, training, transition, recruitment or infrastructure costs. Where Hydra payroll is discussed, it is an explicit thought experiment.
- **Human experience:** intensity is occupied simulated time; coordination, psychological safety, skill, fatigue, creativity, absence correlations, labour law and retention are not inferred.
- **Limited robustness:** sensitivity over specified parameters and seeds cannot bound unknown distributions. Model calibration, out-of-sample testing and external peer review remain outstanding.

# 9. Decisions for the Atomic Stream framework

The objective is to improve the framework rather than prove it. The guide specifies five to eight Pairs per Stream; the size experiment is a conditional stress test of this hypothesis, not a proof of that range. The published guide and the draft edits should not be conflated. The following are proposed design amendments or clarifications for author review; they are not automatically committed to the guide.

| Action | Evidence and status |
|:--|:--|
| Support overlapping discovery and build; pull from validated work | Existing flow principle; encoded, not independently tested |
| Limit open proposal work and review queue | A-E D controls inventory with unchanged output; conditional support |
| Allow targeted cross-role assistance with domain owner accountability | PO workload B and effort sensitivity; conditional support |
| Create risk-tiered decision service targets, protected coverage, overflow mechanism | Council studies; conditional support for timeliness, not decision quality |
| Agree release policy at PoC approval; avoid routine re-approval | Consistent with model and draft; design recommendation, not isolated causal test |
| Monitor shared-resource queues and service capacity before adding Pairs | Mini scale sensitivities; conditional support, no hard Pair limit |
| Prefer dedicated domains, permit selective help under explicit costs | Mini topology shows no pooling advantage in tested settings; empirical test needed |
| Keep Hydra experimental, compare PO-only and equal-capacity alternatives | Hydra quantifies trade-offs; no wellbeing or ROI claim |
| Add eval ownership, incident feedback, scoped supervision and regression gates | Proposed assurance mechanism; not validated by these runs |
| Risk-based independent cross-Pair challenge with real customer validation | Proposed quality mechanism; effectiveness untested |

A framework should state decision ownership even where work is performed by agents or colleagues. The PO remains accountable for continuously introduced, maintained, consolidated and retired capabilities within their domain; the Developer retains technical accountability. A shared feedback agent may consolidate signals across features and generate a Feedback Pack at meaningful thresholds, but the effectiveness of consolidation and thresholds still needs evaluation. The Scribe is not a substitute for human understanding or the cost of context switching.

# 10. Next step: a prospective departmental pilot

Do not begin with a simulated entire company. Choose two or three Atomic Pairs in one bounded product domain family, a shared governance service and a limited set of work classes. Agree to observe the current flow before intervention. With client consent, export anonymised item histories and stage transitions, record human effort by role and type, meeting cadence, customer wait, handoffs, rework causes, risk classification, release/feedback outcomes and absences. Measure only necessary information; do not export customer content or identifiable employee data to public repositories.

1. **Baseline and data audit:** capture 4–6 weeks, reconcile transitions and a sample of work with human explanations; preserve uncertainty and quality flags. Separate coding tool adoption and any changes of working process or case mix.
2. **Calibrate:** use observed arrival and task effort distributions, decision/feedback delay and actual capacities; document missing fields. Freeze calibration before comparing held-out periods or teams. Validate distributions of WIP, lead time, rework and resource occupancy against a simple calendar/queue baseline. Reject or revise assumptions when the model does not outperform that baseline on agreed targets.
3. **Pre-register one change:** e.g. targeted Developer evidence support or protected Council review windows, not a wholesale transformation. Define a control or staggered comparison, minimum meaningful improvement, risk guardrails and timeframe. Select comparison tasks by complexity and domain rather than raw story counts.
4. **Run and compare:** measure median and tail lead time including unfinished work, completed work by class, WIP/queue age, role time, rework, quality and customer evidence. Record exceptions and attribution. Do not reward people for being 100% busy.
5. **Independent checks:** have a person unconnected to the model compare forecasts with results; preserve negative findings and revise the model. Trigger monitoring and harness evals based on observed errors, using held-out cases.
6. **Expand conditionally:** test an additional Pair or alternate topology only after the first intervention is interpretable. If exploring culture, first collect consented examples of organisational decisions and escalation rules; compare an explicit-rule baseline with contextual agent reasoning on blinded scenarios. Measure incremental predictive value and API cost before deploying persona-based simulations.

# Conclusion

Faster implementation can create or expose bottlenecks elsewhere. The model reproduces that mechanism and provides a useful way to investigate the consequences of proposed operating-model rules. Its more distinctive observations are conditional: the Council and Orchestrator can constrain delivery as Pairs grow; targeted cross-role help can outperform indiscriminate utilisation; shared backlogs need not outperform dedicated domains; and coverage via additional people can be substantially more expensive than the throughput it adds.

The value of simulation here is to discover weak points in a design before committing to a reorganisation, not to establish that Atomic Stream works in production. The next publication should report prospective pilot outcomes, including quality, customer value and unexpected behaviour. Until then, these are reproducible hypotheses.

# References

1. Little, J. D. C. (1961). A Proof for the Queuing Formula: L = λW. *Operations Research*, 9(3), 383–387. [doi:10.1287/opre.9.3.383](https://doi.org/10.1287/opre.9.3.383).
2. BCG Henderson Institute (2025). *From Change Management to Change Strategy*. [Article](https://www.bcg.com/publications/2025/change-management-to-change-strategy). Related: *Change Strategies for Your Organization* (2022), [article](https://www.bcg.com/publications/2022/change-strategies-for-your-organization).
3. DORA (2025). *State of AI-assisted Software Development*. [2025 report](https://dora.dev/research/2025/dora-report/).
4. Becker, J., Rush, B., Barnes, E., & Rein, D. (2025). *Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity*. [Study and paper](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/).
5. Sargent, R. G. (2013). Verification and validation of simulation models. *Journal of Simulation*, 7, 12–24. [doi:10.1057/jos.2012.20](https://doi.org/10.1057/jos.2012.20).
6. Autio, C. et al. (2024). *Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile*. NIST AI 600-1. [doi:10.6028/NIST.AI.600-1](https://doi.org/10.6028/NIST.AI.600-1).
7. Waanders, J. *Atomic Stream framework*, guide v2.4. [GitHub guide](https://github.com/Atomic-Stream/framework/blob/main/guide/atomic-stream-v2.4.md). Published guide blob audited 28 December 2026: `aa479396f409d1c0b9ea812c8742e05da3565590`. The uncommitted draft considered separately includes overlapping pull, approved release policy and lifecycle accountability.

**Research disclosure:** Author attribution is proposed for Julia Waanders as framework author and research lead. AI assistance was used to implement, rerun, analyse and document the models. The author should review all claims and grant release approval before publication. This manuscript has not undergone independent peer review. No funding, competing-interest or institutional affiliation declaration has been assumed.
