# Atomic Stream research: Phase 2 prospective simulation protocol

**Protocol version:** 0.1  
**Date:** 1 January 2027  
**Status:** Proposed protocol, prepared before Phase 2 outcome runs. Review and freeze the executable design before running.  
**Research lead:** Julia Waanders (Atomic Stream framework). AI assistance was used to develop this protocol.

## 1. Purpose and scope

The Phase 1 exploratory study examined constraint migration, work allocation, Council policy, Hydra staffing and Stream topology. It analysed 9,250 synthetic simulation runs across 117 configurations; 7,950 historical runs were reproduced. The Phase 1 outcomes are already known to the researchers. This protocol is therefore a prospective robustness study informed by that exploration, not a pre-design registration of Phase 1 or an independent empirical replication.

The Phase 2 question is:

> Under which workload, capacity and coordination conditions do alternative Atomic Stream design choices improve operational flow, and where do those benefits disappear or reverse?

We will estimate conditional effects, trade-offs and operating boundaries. We will not attempt to validate the framework by selecting arbitrary percentage targets or interpreting the fraction of a synthetic parameter grid that favours a policy as its probability of succeeding in real organisations. Negative and inconclusive results are equally valuable.

The framework reference is [Atomic Stream guide v2.4](../../guide/atomic-stream-v2.4.md), published guide blob SHA `aa479396f409d1c0b9ea812c8742e05da3565590`. The guide describes five to eight Pairs per Stream, one Stream Orchestrator and one System Architect, with Platform Engineering serving Streams and a shared Scribe service. A Product Council has two human voters: the Stream Orchestrator and System Architect. A Pilot Developer and Product Owner have distinct accountabilities within an Atomic Pair. These are the roles represented. No extra permanent customer research, testing or approval function is introduced.

This is a discrete-time stochastic work-flow model with simulated resources, not an LLM agent experiment. No customer data, learned company culture, actual AI productivity, quality judgment, customer value, security effectiveness or mental health is measured. The models estimate release counts and operational proxies conditional on assumptions. The Phase 1 public research files are not currently present in this repository; they should be added separately with their audit record. Results of the Phase 2 design will not be directly combined with Phase 1 outputs.

## 2. Research hypotheses and tests

The alternatives below are interventions on an explicitly defined reference model, not claims about all organisations. In each comparison the same arrival and task-outcome draws are used across policies. Each experimental family has its own focused factorial grid instead of crossing every possible parameter. Conditions not varied within a family use the common reference values in section 3.

### H1. Implementation acceleration changes the limiting resource (mechanism / face-validity check)

**Hypothesis:** When implementation is initially the binding constraint, reducing human implementation effort can move the main operational constraint to product work or a shared function. Throughput gains diminish when other services are constrained.

**Comparison:** Same workflow and capacities at 20, 10 and 4 human build hours per approved package. Cross with PO discovery effort of 4, 6 and 10 hours, and Council availability of 2 or 3 hours per voter per day. Use fixed review blocks, not adaptive policy, in this family (18 configurations). Separately perturb capacity in the reference discovery/Council setting at each build-effort level.

**Primary measurement:** Mean weekly releases and blocked-package hours attributed to each resource. Record which constraint is detected in each replication, including cases where Developer is not initially dominant. Check operational diagnosis by increasing each resource's effective capacity by the same total 1 hour per Stream working day in separate runs (0.25-hour slots allocated round-robin across Pairs for PO and Developer; for Council, 1 hour added to each voter, counted as 2 person-hours; report this difference explicitly and per extra person-hour). Do this for PO, Developer, Council, Orchestrator coordination and Platform Engineering, leaving other capacity unchanged. No double-booking.

**Interpretation:** Report whether and where the dominant blocked-resource diagnostic and marginal throughput response shift, not only whether the PO becomes dominant. If the diagnostic and perturbation disagree, label the constraint ambiguous. A faster build service is an experimental intervention, not an observed AI performance multiplier. Do not select only replications that make transitions look favourable.

### H2. WIP caps control inventory, with an identifiable throughput trade-off (mechanism / face-validity check)

**Hypothesis:** Limiting admitted pre-release inventory can reduce waiting and queue age without necessarily reducing completed releases; overly restrictive caps can starve downstream work.

**Comparison:** Change pre-release WIP cap per Pair (2, 4, 8, no cap) at external demand of 2, 3 or 5 proposals/Pair/week, and fixed Council availability of 2 or 3 hours/voter/day (24 configurations). Fixed domain ownership and role assistance policy across arms. Keep every external arrival, including items not yet admitted to the cap, in the upstream backlog.

**Primary measurement:** Time-weighted total pre-release inventory, upstream backlog count and age, completed releases, 20-workday release fraction and unfinished work. Also report admitted WIP separately; lowering the enforced cap alone is tautological and is not evidence that waiting was reduced for customers.

**Interpretation:** Report the release-versus-waiting trade-off and identify nondominated caps at each demand level. If a smaller cap only relocates waiting upstream, or sacrifices throughput, report that. Without an agreed practical equivalence margin, do not claim throughput is statistically equivalent merely because its difference is unclear.

### H3. Targeted assistance has a workload and coordination cost boundary (primary design question)

**Hypothesis:** Approved cross-role assistance can improve Pair throughput when one responsibility has spare capacity and the other is constrained. Its gain can disappear as the assisting role's own workload, context switching or skill mismatch increases.

**Comparison:** Three policies with identical people, review rules, approved work and total capacity:
- A: Fixed responsibilities.
- B: Developer may assist eligible discovery preparation, evidence collation and feedback preparation only when no ready approved build or joint checkpoint can progress. PO retains interpretation, customer decisions and domain accountability.
- C: B plus appropriate PO contribution to non-authoritative build preparation/test-evidence work when discovery requirements cannot progress; Developer retains technical acceptance. Counterfactual role flexibility is an experiment, not a new accountability.

Cross policies with build effort (4, 10, 20h), discovery effort (4, 6, 10h) and switching charge (0.25, 0.5, 1h per change of activity category) for 81 configurations. Charge switches only on actual category transitions, not every slot; baseline roles may also switch activities. A joint 0.25h handover is charged to both people per newly delegated work item; it is separate from the activity switch. Secondary check at reference build and discovery: eligible assistance is 50% versus 100% as productive per work hour as the owner (no assumption of actual skill equivalence). A remains unchanged.

**Primary measurement:** Matched differences in releases, mature-cohort release fraction, PO and Developer occupied hours, assistance hours, joint and switch time, ready-build queue age and unfinished work. No staff increase. Check with finite shared Council and Platform capacities so increased discovery cannot be mistaken for delivered output.

**Interpretation:** Map B minus A and C minus A; also contrast B and C. Find the tested workload/switch-cost combinations where the gain changes sign, and where extra releases come at the expense of slower ready-build service or excessive PO work. Do not assume both roles are interchangeable in quality or responsibility.

### H4. Adaptive decision capacity can outperform fixed allocation on a cost-service frontier (primary design question)

**Hypothesis:** Matching decision windows to risk and queue pressure can improve decision timeliness or release flow for a given reservation of human capacity; the gain may disappear when risk mix, synchronous load or switching costs change.

**Comparison:** Four policies with the SAME human voters, risk classes, approval rules and proposal outcomes:
1. Fixed two-hour consecutive daily review block, first-ready/oldest feasible review; no special async protection.
2. Protected two hours: four 15-minute async windows distributed across the day plus one continuous one-hour live window.
3. Adaptive: policy 2 plus one extra one-hour live window when at the start of the workday at least two eligible live reviews are pending or the oldest has waited two working days.
4. Standing three hours: policy 2 plus the same one-hour overflow window daily, irrespective of queue pressure.

Cross with 40%, 60%, 80% low-risk proposals and 5, 8, 12 Pairs (36 configurations); fixed shared Orchestrator and Platform budgets. Secondary sensitivity at eight Pairs and 60% low-risk: charge 0.25h context setup per separated decision window to each voter, consuming its reserved time; extend to all four policies, comparing to zero incremental setup at the same profile. A review fits only if its remaining service and required voters/presenting PO can be scheduled in its permitted window. For synchronous service, all required people must be available for that meeting; if unavailable, it remains queued. For async review, record both human votes and their time individually. No agent authorises a Go. No automatic approval on deadline breach.

**Primary measurement:** Completed releases; review waiting-time distribution by risk class; share of reviews due by horizon that did not complete by their deadline (including pending overdue requests); pending queue age; reserved and actually consumed Council person-hours, plus PO presentation time and Orchestrator coordination displacement. Tier 1 target 1 working day (guide); Tier 2 illustrative 5 working days (protocol assumption, not imposed by guide). Completion after deadline counts as late.

**Interpretation:** Show paired benefits and costs for adaptive versus fixed, protected and standing policies, and the nondominated trade-offs. Report extra reserved windows and actual meeting time separately. When fewer reserved hours come with worse service or fewer releases, quantify the trade-off rather than declaring a winner. Decision correctness and risk protection remain untested.

### H5. Overlapping rosters trade continuity and intensity against coordination and staffing cost

**H5a (continuity):** Two people sharing an accountability can reduce uncovered working days and prolonged gaps, but handover and correlated absence may erode the benefit.

**H5b (intensity):** Shorter individual schedules or protected capacity can reduce hours or concentrated occupancy. They need not reduce occupancy as a share of attended hours; no wellbeing inference.

**H5c (economics):** Quantify additional continuity, release throughput and occupancy changes for incremental staffing and reserved hours, rather than setting a universal monetary acceptance threshold.

**Comparison:** Five Pairs and five roster alternatives, with the same per-domain work and shared-service rules.

| Roster | Weekly PO hours per domain | Weekly Developer hours per domain | People per Pair |
|---|---:|---:|---:|
| Standard | 1 x 35 | 1 x 35 | 2 |
| Equal-capacity split PO | 2 x 17.5 | 1 x 35 | 3 |
| PO-only Hydra | 2 x 21 | 1 x 35 | 3 |
| Equal-capacity split both | 2 x 17.5 | 2 x 17.5 | 4 |
| Full Hydra | 2 x 21 | 2 x 21 | 4 |

Single-role staff work five seven-hour days. Partners work Mon-Wed and Wed-Fri, with overlapping Wednesday half-days for 17.5h schedules (both same 3.5h) and full Wednesday for 21h schedules. This explicitly trades Wednesday coverage for handover at equal hours; report any slot with no coverage. Charge handoff to both incoming and outgoing people within attended overlap, plus 0.5h documentation per partner per week. If a synchronous handoff cannot occur, the incoming partner may pull new eligible work and may continue an inherited item only after a 1h asynchronous review of the existing record. Charge this receiving effort explicitly, in addition to the prior documentation charge; where no usable record exists, wait until handoff is possible. Treat record availability as an optimistic assumption and report use of the fallback, not an estimated Scribe benefit. Simulated correction, when required, consumes 2h incoming-partner effort.

Cross five rosters with three absence profiles (none; independent leave; correlated leave stress) and three combined communication profiles (0.5h/5%, 0.75h/15%, 1.5h/30% handover duration/mismatch probability; 45 configurations). For independent leave, each individual has one randomly assigned working week away in weeks 2-11, plus two eligible sick days for full-time, one plus 20% chance of a second for part-time. In correlated stress, partners' leave week is the same within the accountability; sickness otherwise independent. Preserve total individual absence rules. Shared resource absence is not included in this roster study. Secondary test: reserve 10% or 20% of attended capacity for recovery under reference absence/friction for each roster (10 additional configurations); zero protected capacity is reference. No extra backup capacity without displacement from a named existing person is allowed.

**Primary measurement:** Uncovered days and hours per accountability; longest continuous gap; interrupted work, lead time and releases; individual worked hours per attended week, full occupancy distribution, proportion of attended weeks at or above 90% occupied as a descriptive Phase 1 comparison, handover/repair hours and protected time. Uncovered means no scheduled present accountable partner, not no spare working capacity. Report unavailable versus present-but-busy separately.

**Payroll sensitivity:** Report results at equal pay for equal roles regardless of schedule (the guide's Hydra premise) and prorated hours as a counterfactual. Calculate direct Pair payroll as multiples of standard Pair payroll at PO:Developer salary ratios 0.8, 1.0, 1.2. Include shared-service hours separately, not as free labour or salary savings. No salary or ROI forecast. If useful, show incremental cost per additional release and per uncovered day avoided, undefined when the relevant gain is zero or negative. Full cost, replacement of Scrum roles and value of continuity are not known.

**Interpretation:** Separate equal-capacity redundancy from additional hours/headcount and evaluate continuity, throughput, workload and cost separately. Report deterioration as well as improvements. There is no universal exchange rate between coverage, output and human recovery.

### H6. Backlog pooling has a demand-imbalance/context-transfer break-even (primary design question)

**Hypothesis:** A cohort or shared build backlog may gain from load balancing uneven domain demand, but context transfer, coordination, skill and reduced local availability may consume the gain. Pooling is neither presumed superior nor presumed inferior.

**Comparison:** Eight Pairs; same PO ownership and original PO validation/checkpoint obligations. Dedicated build (own Developer); fixed cohorts of two neighbouring Pairs; fully shared approved-build backlog. Dev first pulls its own ready work, then oldest eligible borrowed work within permitted pool, never unvalidated work. Candidate demand weights, normalized to equal total expected arrivals in the Stream:
- Balanced: all domain weights 1.0.
- Moderate: half 0.5, half 1.5.
- High: half 0.25, half 1.75.

In primary cases alternate low and high demand domains so each cohort spans both; secondary sensitivity place low domains first and high domains last (same total, cohorts internally imbalanced). Charge per borrowed package a Dev context-transfer charge of 0.25, 1, 2 or 4h plus 0.25h joint handover with owner PO; no zero-cost pooling. Account for all hours; when a borrowed build is in external wait, that Developer may work elsewhere according to the same pull rule. Compare 4h and 20h build effort and two absence profiles (none; independent full-time leave/sick as in H5), all three demand patterns, all four context charges and all three structures (144 nominal configurations; dedicated duplicates across transfer-cost levels may be evaluated once and reused). Include matched comparison of cohort assignment arrangement at reference 4h build, moderate/high imbalance and 1h context cost. A separate secondary check at those profiles uses 50% versus 100% borrowed-build service effectiveness per hour.

**Primary measurement:** Within-profile matched output difference versus dedicated, P50/P90 release lead time for completed work, 20-day release fraction for arrivals, total and domain-specific backlog/age, borrowed package share, handover and context hours, interruptions and idle/blocked capacity. Report domain-level dispersion and worst-off domain, not only Stream totals. Do not change PO domain accountability or assign a new backlog-management role.

**Interpretation:** Map where pooling gains switch sign; report discrete brackets rather than an invented exact break-even point. Report multiple crossings/nonmonotonicity or no crossing within tested range. A higher release count is not evidence of better domain knowledge, customer value or technical quality.

### H7. Stream scale depends on shared capacity and dependency complexity (primary design question)

**Hypothesis:** Under fixed shared-service capacity, marginal throughput can diminish as the number of Pairs grows; increasing or restructuring shared capacity can shift the boundary. The first binding resource is not assumed to be Council.

**Comparison:** 2, 4, 5, 6, 8, 10, 12, 15 Pairs, same per-domain expected demand and workforce per Pair. Vary build effort (4, 10h), Orchestrator coordination effort per proposal (0.25, 0.5, 0.75h; proxy for dependency density, not an observed network), and shared-capacity scaling rule:
- Fixed: reference daily Council/voter, Orchestrator and Platform budgets, independent of Pair count.
- Proportional: scale reference daily Council and Orchestrator coordination budgets by min(Pairs/5, 7/3), rounding down to quarter-hour slots (minimum 0.25h). This ceiling prevents the Orchestrator from allocating over seven attended hours to the combined two activities. If any rounding would exceed the attended ceiling, reduce coordination by one slot. Platform capacity scales by Pairs/5, rounded down to quarter hours; when it exceeds one seven-hour equivalent, record the extra staffed Platform Engineering service hours. This is a shared-service capacity counterfactual, not a proposal to add a third voter or expand individual workdays.

Use reference fixed-review policy at each size (96 configurations). In proportional cases preserve two votes per proposal and one Orchestrator and one System Architect; no parallel Council decisions requiring the same voter are permitted. Place the continuous review reservation starting at model hour 0 for scaled cases to preserve remaining coordination time within attendance; use this same placement for all H7 fixed controls to isolate scale. Report where the proportional budget is capped by individual availability, rather than assuming capacity can expand without bound. No multiple Streams are silently combined. A realistic Stream split with full new accountabilities and cross-Stream overhead is a separate future study, not inferred here.

Secondary diagnostic at 8, 12 and 15 Pairs, 4h build, reference and high dependency effort, fixed capacity: add 1h per working day separately to Orchestrator coordination, Council per voter and Platform, charging time. Also perturb PO and Dev by 1 total person-hour per Stream per day using the H1 rule. These are marginal comparisons, not staffing recommendations.

**Primary measurement:** Total and per-Pair releases, mature-cohort release fraction, waiting and unfinished work, joint shared-resource queue age and attributed blocked time, additional shared person-hours, and marginal releases per additional Pair between adjacent tested sizes. Compute (mean releases at size B minus size A)/(B-A), pairing matched seeds and unchanged arrivals for existing domains. Plot these marginal gains alongside throughput per total scheduled person-hour and lead time. Look for resource perturbations that actually relieve constraints.

**Interpretation:** Estimate the location and sensitivity of diminishing returns; a reduction in marginal gain is not equivalent to a fall in total output. Report any observed plateau, range of possible boundaries and deterioration in waiting. Do not declare five to eight Pairs empirically optimal. The assumed dependency service effort is varied rather than declaring nonlinear dependency growth as a known fact.

## 3. Common reference model and synthetic input assumptions

Implement a single Phase 2 engine with documented state transitions, based on the guide loop and informed by the Phase 1 Mini. This avoids comparing absolute output across different historical model families. The change to externally generated arrivals, heterogeneous effort and explicit unfinished work is intentional. Reproduce historical Phase 1 separately; do not call comparisons between old and new engines treatment effects.

### Reference workflow

Intent allocation (Orchestrator/PO) -> discovery preparation -> external customer wait -> evidence -> Council Go/No-Go -> approved implementation -> capped joint PO/Developer checks -> deployment/exposure under approved release tier -> observation and feedback. A candidate is one potential release package, not two builds per approval or a fixed quantity of customer value. Work is pulled whenever eligible resources have capacity; blocked discovery and build work may overlap, subject to WIP and role availability. PO may pull another proposal during a wait, and Dev may pull a different approved package. Release exceptions consume PO time; no routine second PO approval is inserted. Tier 3 releases and compliance sign-offs are outside this model; never treat them as Tier 1 or 2.

External arrivals exist whether or not admission is possible; cap counts all admitted pre-release work from Intent through exposure, excludes post-release feedback, and preserves upstream queue. Permanent No-Go exits the candidate without a release. Retain all unfinished items at horizon.

| Assumption | Common reference | Targeted variation / interpretation |
|---|---|---|
| Calendar | 60 weekdays (12 weeks), 15-minute resolution; 8-hour global workday clock, standard role present 7h/day, 35h/week | 120-day robustness check; 28/40h schedules as specified below. No weekend labour or overtime. A clock day is 32 slots. External waits advance on model working time, not measured wall-clock days. |
| Pair count | 5 | H4, H6, H7 |
| New candidate supply | Independent Poisson count per Pair/day with mean 3/5; draw stable candidate IDs at arrival; no unlimited instant replacement | H2 2,3,5 per Pair/week; H6 normalized domain weights. External demand is a synthetic workload, not estimated customer demand. |
| Human PO effort | Intent 2h, discovery total mean 6h (2/3 prep, 1/3 evidence) | 4/6/10h; eligible portions may be delegated in H3 |
| Customer wait | Uniform 1.5-4.5 working days (mean 3) | Mean 1/7 days with same 0.5-1.5 multiplier in robustness profiles |
| Council choice | 60% Tier 1, 40% Tier 2. Simulate 15min per Tier 1 voter, 1h per Tier 2 voter + 1h presenting PO | Service times and risk mix are proxies. H4 40/60/80% Tier 1. Decision/release class is fixed at candidate creation; no policy can downgrade difficulty. |
| Revision | Independent 25% chance of No-Go per attempt; at most 2 revisions then discard on next No-Go; each revision repeats prep at 75% effort, customer wait and evidence | 10/40% in robustness profiles; same candidate/attempt draw across arms. No policy-dependent quality effect. |
| Build effort | 4h human work mean, plus 4h external agent execution wait and 0.75h joint PO/Developer checks included in build effort (remaining 3.25h Dev-only) | 4/10/20h; latency 1/12h in robustness profiles; same required checks, no agent calls. |
| Orchestrator | 1h/day coordination; 0.25h per candidate plus Council voting within its separately reserved budget. No double booking | H7 coordination service; perturbation. |
| Council reservation | Fixed consecutive 2h/day/voter block (hour 1 to 3 of model working day) | H1/H2 3h; H4 policies; H7 scaled budget. At 2h protected: 15min check-ins at hours 0,2,4,6 plus 1h live at hour 2.25-3.25; extra adaptive/live hour 4.5-5.5. Voters must attend; use time budgets, no extra free availability. |
| Platform Engineering | 3h/day; Tier 2 release supervision 0.5h; Tier 1 automatic exposure 0.25h elapsed | H7 scaled/perturbed. No fabricated standalone PO approval or Tier 3 sign-off. |
| Release exception and observation | 10% exceptions use 0.5h PO; observe for uniformly 5-10 working days; 30% of released packages trigger a 0.5h feedback review; 25% of these generate a follow-on candidate | Generated feedback candidates counted separately; not a claim about actual monitoring. External arrivals kept common; endogenous feedback candidates may differ. Report outputs by exogenous/endogenous cohort to avoid counting induced work as demand-neutral advantage. |
| Fixed overhead | Reserve 4h PO and 3h Dev per domain/week, spread across attended weekdays; allocate to on-duty account holder without duplicate role meetings on overlap | H5 handover/repair charged separately. This approximates regular governance, coordination and other work; not exact guide event-calendar replication. |
| Maintenance and unplanned work | Reserve 20% of attended hours remaining after routine overhead as synthetic maintenance demand for each Pair role | 10/40% in robustness profiles. Explicitly separate reserve vs completed new features. Does not estimate full lifecycle or maintenance demand growth. |
| Proposal and build effort variability | Independent lognormal draws per candidate/attempt with stated arithmetic mean and coefficient of variation 0.3; round to 15min, at least one slot; Dev build total at least 0.75h joint checks + one Dev-only slot | CV 0 and 0.6 in robustness profiles. Use same latent draws across alternatives; report realised rounded means. Intent and joint checks fixed. |
| WIP cap | Four pre-release candidates per Pair | H2 |
| Activity priority | Oldest feasible approved work/checkpoints and required escalations first for Dev; PO prioritises required joint checks, review attendance, release exceptions, feedback, then oldest feasible discovery; shared queues oldest eligible first within scheduled risk windows | Secondary sensitivity: PO prioritises oldest feasible discovery ahead of feedback, preserving required joint checks and review attendance. No change in approvals or checks. |
| Pooling / delegation / absence | Dedicated; fixed roles; no leave | Only deliberately changed in specified families. |

Implement scheduled capacity accounting at individual level: work + reserved/charged overhead + available time cannot exceed scheduled attended time; no person can be in two places simultaneously. Fixed weekly overhead is distributed evenly as discrete slots where the designated lead is scheduled; missed time is reported when no lead is present. For maintenance, reserve the stated fraction of remaining attended slots using a deterministic evenly distributed schedule, not queue-dependent artificial work. For a standard 28h week distribute 112 quarter-hour slots over weekdays as 23,23,22,22,22; 40h is 32 slots/day. Protected Hydra time is an additional explicit reserve, not measured actual rest. Record each category apart from productive feature work.

Use stable task identifiers and independent deterministic random draws keyed by seed, domain, candidate ID, stage, attempt and purpose. Generate exogenous arrival/event draws (including individual leave) before or independently of scheduling; shared seeds alone do not ensure matching if scheduling changes random call order. For endogenous feedback candidates key to the parent candidate; do not pretend event paths remain identical when feedback differs. Skill multipliers in the secondary tests are productivity assumptions only, not quality.

## 4. Additional robustness profiles (predefined, not selected after results)

Use one-factor and combined stress comparisons on reference contrasts in the four primary design families H3, H4, H6, H7, with all policies in the selected comparison evaluated under every profile. For H3 use 4h build, 6h discovery, 0.25h switch; H4 use 8 Pairs, 60% Tier 1; H6 use 8 Pairs, 4h build, moderate imbalance, 1h context, no absence; H7 use 6, 8, 12 Pairs, 4h build, reference dependency effort, both scaling rules. Keep the treatment defining each family fixed.

| Profile | Change from common reference |
|---|---|
| Fast feedback | Mean customer wait 1 day |
| Slow feedback | Mean customer wait 7 days |
| Short agent wait | Agent elapsed wait 1h |
| Long agent wait | Agent elapsed wait 12h |
| Low revision | No-Go probability 10% |
| High revision | No-Go probability 40% |
| Low maintenance | 10% of available Pair role time |
| High maintenance | 40% of available Pair role time |
| Homogeneous effort | Effort CV 0 |
| More variable effort | Effort CV 0.6 |
| Reduced work week | 28h per standard role |
| Expanded work week | 40h per standard role |
| Changed priority | Prioritise eligible discovery ahead of feedback as specified in reference table |
| Compound stress | 7-day customer wait, 40% No-Go, 40% maintenance, 0.6 effort CV, 28h/week |
| Compound favourable | 1-day customer wait, 10% No-Go, 10% maintenance, CV 0, 40h/week |
| Longer horizon | 24 weeks, same inputs, report 12- and 24-week outcomes |

The compound profiles are deliberate stress scenarios, not an empirical joint probability distribution. Do not call equal grid weighting a forecast. The longer horizon tests dependence on startup and endpoint, not steady state. Further combinations or interpolation motivated by the results are exploratory and must be separated from this protocol. Life-cycle growth in maintenance, organisation-wide harness repair contention, learning and permanent changes to agent quality are not captured by these static capacity stresses.

## 5. Replication, measurement and decision rules

### 5.1 Before any outcome runs

1. Review and freeze this protocol in Git. It is not a claim of institutional preregistration. GitHub commit SHA is the time-stamped reference.
2. Produce an executable model, exact configuration manifest generated from sections 2-4 (including any noted duplicate cases), and deterministic seed specification. Commit those and a machine-readable protocol-to-test mapping to a separate commit **before outcome execution**. If implementation requires a new assumption not settled here, record the choice and rationale in that pre-run commit; do not silently fill gaps after inspecting results.
3. Verify with hand-worked tiny deterministic cases and invariants: candidate/release accounting, capacity, no double-booking, risk gate order, WIP admission, queue and deadline accounting, absence/handovers and pooled context costs. Test the matcher and deliberate failure cases. Unit tests only, not hypothesis evaluation. Freeze model hash and test log; record software versions.
4. Replication budget: 100 matched independent seeds for every distinct configuration, integers 3101001 through 3101100 inclusive. These are fresh relative to Phase 1, predetermined rather than selected for outcome. Use the same keys across paired policies. This controls simulation noise only; it is not field-study power. No outcome-dependent stopping, rerunning poor seeds, or increasing sample size selectively. If execution cannot complete, report all failures and unrun cells; rerun only for documented technical failures using original seeds after a versioned correction. Run all compared arms after a common engine correction, and preserve the original logs.
5. The base factorial grids contain 444 nominal cells (18+24+81+36+45+144+96), before additional diagnostics and robustness profiles; deduplicate exact configurations with an explicit cross-reference and report the exact manifest count before execution. Several factors are not fully crossed by design. No LLM inference or external data needed. The simulation design is not a random sample of enterprises.

### 5.2 Endpoints

- Primary throughput: number of released packages in the fixed 60-working-day window, plus per-week and per-Pair counts. Do not treat all features as equal customer value.
- Lead time: exogenous arrival to exposure, including upstream queue. Report completed-only P50/P90 clearly labelled as such and counts; do not ignore unfinished packages. A mature cohort consists of external arrivals in days 1-40 (or first horizon minus 20 days under longer horizon); report proportion released by age 20 working days, proportion discarded by that age and proportion still incomplete. Discards are competing outcomes, not successful releases or unobserved completions. Endogenous feedback work separately.
- WIP: time-weighted upstream backlog, admitted pre-release inventory, combined waiting/inventory, queue age, blocked time by workflow stage, resource and cause, and unfinished work at weeks 6/12 (also 24 if run). External wait tracked separately from staff-resource waiting.
- Bottleneck diagnosis: fractional attribution of time a waiting card is blocked by multiple unavailable resources, integrated throughout horizon and final five working days separately. Proposed resource-capacity perturbations distinguish this operational diagnostic from a marginal throughput constraint. Report both, including disagreement.
- Council: count of due review attempts (deadline occurred before horizon), late completions and pending overdue divided by due attempts, by tier; early completions whose deadline would fall after horizon reported separately. Review wait distribution and separate pending counts/ages; reserved versus actually used hours by voter and presenting PO.
- Work and continuity: hours per role/individual and attended week, individual workload distribution including zero-attendance weeks reported separately, unavailable hours, staffing gap duration, blocked work, coordination/switch/maintenance/handovers, direct payroll ratios. Occupancy includes charged work and overhead, not unattended leave or protected capacity. 90% is a descriptive previous-study comparison, not clinical or acceptance threshold.
- No quality, safety, correctness, user adoption, ROI, or burnout endpoint is inferred. Guardrails in the simulation are required gate and effort accounting, not demonstrated real-world assurance.

### 5.3 Analysis and evidence labels

Compute paired differences within same configuration and seed, retaining all run-level records. For each predeclared contrast report treatment and comparator mean, median, P10/P90, paired mean and absolute difference, relative difference where comparator nonzero, paired P10/P90, and the count of positive/zero/negative differences. For each paired mean calculate a 95% Monte Carlo percentile bootstrap interval by resampling paired seeds with replacement 2,000 times, deterministic analysis seed 3101999. These intervals describe finite simulation sampling precision conditional on the specified model; they are not uncertainty about real organisational effect, and are not simultaneous hypothesis tests. No p-value or population-significance claim.

Interpret each endpoint direction:
- **Simulation evidence in the predicted direction:** interval wholly in that direction for the paired mean.
- **Simulation evidence in the opposite direction:** interval wholly in the opposite direction.
- **Direction inconclusive:** interval includes zero, or relevant endpoint undefined. This is not equivalence or proof of no effect.

Classify the *hypothesis* only conditional on the outcome profile and required dimensions (e.g., H2 requires waiting and throughput to be considered; H5 coverage, intensity and cost separately). If critical dimensions disagree, report a trade-off rather than a positive overall verdict. Display all predefined comparison cells, not a selected favourable subset. Multiple comparisons are descriptive maps: no familywise significance claim or arbitrary "80% of configurations" acceptance threshold. The 95% interval is a reporting convention, not a minimum business effect. Any later practical noninferiority margin or minimum worthwhile benefit must come from an explicit stakeholder objective or external evidence, be recorded in advance of its own test, and not be tuned against these results.

For each family plot paired effects against varied assumptions. Identify discrete adjacent grid points with opposing directions and show the interval between them; if a crossover is not resolved, report that, and if no crossing appears, state "not found within tested range." Report observed nonmonotonicity. For multi-objective comparisons show nondominated point-estimate choices (e.g., throughput higher, queue shorter, and cost no higher) and flag uncertainty; do not collapse into an arbitrarily weighted score. Prefer a conditional design rule over universal acceptance/rejection. Record null, adverse and unexpected findings. Hypotheses about value judgments such as worthwhile payroll are not settled by simulation alone.

## 6. Deliverables and limitations

After freezing and running:
- code, exact manifest, seed and dependency information, test log and integrity checks;
- per-run metric output and independent aggregation; plots and crossover/boundary tables for H1-H7; descriptive Phase 2 evidence labels and uncertainty;
- analysis of sensitivity to input and model structure, not merely repeated seeds;
- a versioned paper revision structured as hypothesis -> comparator/intervention -> metrics -> results (including negative results) -> conditional conclusion -> framework implication;
- separate recommendations marked as design options, not mandatory amendments, for author and practitioner review.

No private client histories, proprietary records or actual LLM outputs are to be committed. No public claim of model validity beyond computational verification and synthetic robustness. A real departmental pilot must measure effort, arrival, wait, rework and quality, calibrate on one period and evaluate on an untouched held-out period against simple queue/calendar baselines. Agent fault injection, eval effectiveness, independent cross-Pair review correctness, Scribe support, cultural simulation and product adoption require separately designed experiments with ground truth and appropriate consent.

## 7. Protocol amendments

This protocol has been informed by Phase 1 outcomes and a public framework, not blind to earlier evidence. Do not change a hypothesis, parameter range, endpoint or interpretation rule based on Phase 2 outcomes and present it as planned. Any departure must have a dated Git diff, reason, affected cases and explicit planned-versus-exploratory label. The original protocol commit must remain citable. The executable configuration and model hash must be frozen before any Phase 2 outcome runs. A Git commit is a transparent record, not an independently reviewed preregistration or a guarantee against bias.

**No Phase 2 results are included in this document.**
