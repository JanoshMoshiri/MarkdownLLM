# Learning loops and independent verification in organisations, quality management, software practice and science

Scope: does the human learning loop take the form record → analyse → decide → change → VERIFY → record? Is VERIFY the stage most often skipped? Is independent checking (someone other than the author) a recurring requirement? Empirical findings are kept apart from frameworks and opinion throughout. Sources marked *(bibliographic, not fetched this session)* are well-known primary works cited from the literature record. Their content was not re-read in this session.

## 1. Does the loop structure recur? (PDCA/PDSA, double-loop, Kolb, OODA, Senge)

### Takeaway
Every major human learning framework has a closing stage that compares the result against an expectation and feeds that comparison back in. This holds at the individual scale (Kolb), the team/process scale (Shewhart/Deming), the organisational scale (Argyris & Schön, Senge) and the scientific scale (Popper). These are frameworks, not empirical findings: the convergence is evidence that the structure recurs in how people *describe* learning, not proof that it works. Deming's own insistence on "Study" over "Check" puts the emphasis squarely on the verify stage.

### Cited Findings
**Frameworks (opinion/theory, not empirical):**
- Moen & Norman (Quality Progress, Nov 2010, "Circling Back") trace the cycle's history: Shewhart's specification → production → inspection cycle (1939), the Deming wheel (1950), the Japanese recasting into PDCA, and Deming's PDSA (1986–1993). — [ELFT copy of Circling Back](https://qi.elft.nhs.uk/wp-content/uploads/2026/02/ron-cliff-circling-back.pdf); [Moen, Foundation and History of the PDSA Cycle](https://businesswales.gov.wales/sites/main/files/documents/Foundation%20and%20the%20history%20of%20the%20PDSA%20cycle.pdf)
- Deming rejected "Check" because in English it means "to hold back". In a 1990 letter to Moen he wrote "Be sure to call it PDSA, not the corruption PDCA". He also said the Japanese PDCA and his cycle "bear no relation to each other". (These quotations are reported in secondary summaries of Moen's papers; I could not read the full 2010 article.) — [Moen & Norman summary via search; leanblog guest post](https://www.leanblog.org/2013/01/guest-post-words-matter-why-i-prefer-pdsa-over-pdca/); [Moen PDSA history](https://www.scribd.com/document/450698956/pdsa-history-ron-moen-pdf)
- Moen's own summary: PDCA and PDSA are related only through the scientific method. In PDSA, "Study" means comparing results against a **prediction** made during Plan, which is a hypothesis test and not a conformance inspection. — [Moen slides, SlideShare](https://www.slideshare.net/slideshow/04-foundation-andhistoryofthepdsacyclermcln102309/9070562)
- Argyris & Schön, *Organizational Learning: A Theory of Action Perspective* (1978). Single-loop learning corrects actions against fixed governing variables. Double-loop learning revises the governing variables themselves. *(bibliographic, not fetched this session)*
- Kolb, *Experiential Learning* (1984): concrete experience → reflective observation → abstract conceptualisation → active experimentation. *(bibliographic, not fetched)*
- Boyd's OODA loop (observe–orient–decide–act; briefings from the 1970s–80s, chiefly "Patterns of Conflict", 1986). Here the feedback runs from acting back into observing, and "orient" is the model-update stage. *(bibliographic, not fetched)*
- Senge, *The Fifth Discipline* (1990): systems thinking, feedback loops and mental models as organisational learning. *(bibliographic, not fetched)*

### Inferences
- The hypothesised loop maps almost one-to-one onto PDSA: record/analyse ≈ Plan (with a prediction), change ≈ Do, VERIFY ≈ Study, back into record ≈ Act. Deming's renaming of Check to Study is itself a historical case of the verify stage being recognised as the one that gets degraded, from "compare against a prediction" down to "inspect".
- Double-loop learning adds a second level to the hypothesis: verifying whether the *change* helped is single-loop, while verifying whether the *criteria* were right is double-loop. A system with only the first can keep optimising the wrong target.
- The recurrence across individual, team, organisation and science scales supports the "fractal" claim as a description. The claim remains a convergence of frameworks, not a measured law.

### Gaps
- I did not read the primary texts (Argyris & Schön 1978, Kolb 1984, Boyd, Senge) in this session. The characterisations are standard but not re-verified.
- I found no empirical study that tests whether organisations that run *complete* loops outperform those that don't across domains. The healthcare PDSA literature (section 2) comes closest.

## 2. Is VERIFY the stage most often skipped?

### Takeaway
Yes, with good empirical support in three independent settings. Healthcare PDSA cycles rarely include prediction, iteration or regular measurement. NASA's lessons-learned systems were filled but not used. Postmortem action items are often never finished, and the original SRE book reviews the postmortem *document*, not whether the fix worked. The evidence is strongest for healthcare QI and NASA. It is weak (practitioner blogs) for software postmortem completion rates.

### Cited Findings
**Empirical:**
- Taylor et al., "Systematic review of the application of the plan–do–study–act method to improve quality in healthcare", *BMJ Qual Saf* 2014;23:290–298. Of 409 articles screened, 73 met inclusion criteria and 47 documented cycles in enough detail to analyse. "Less than 20% (14/73) fully documented the application of a sequence of iterative cycles." Many studies did not follow core features: iterative cycles, small-scale testing, frequent use of data. — [Europe PMC record PMC3963536](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=PMCID:PMC3963536&resultType=core&format=json); [Imperial repository](https://spiral.imperial.ac.uk/entities/publication/2d92a31a-f8c7-4869-8651-2699eec032e0)
- A 2019 follow-up by the same group reviewed 421 PDSA cycles. Fidelity improved modestly and significantly, but "overall fidelity remained low". — [PMC6560463](https://pmc.ncbi.nlm.nih.gov/articles/PMC6560463)
- GAO-02-195 (Jan 2002), "NASA: Better Mechanisms Needed for Sharing Lessons Learned". A survey of program/project managers found weaknesses in collecting and sharing lessons agency-wide. Barriers included lack of time and a perception that mistakes are not tolerated. Managers were *required* to review the Lessons Learned Information System (LLIS). — [GAO product page](https://www.gao.gov/products/gao-02-195); [govinfo full text](https://www.govinfo.gov/content/pkg/GAOREPORTS-GAO-02-195/html/GAOREPORTS-GAO-02-195.htm)
- NASA OIG IG-12-012 (Mar 2012), *Review of NASA's Lessons Learned Information System*. LLIS was "not an effective tool for capturing and sharing lessons learned" and was underutilised. Glenn Research Center received $470,000 for LLIS-related activities in 2008–2010 and contributed five reports. NASA's chief engineer replied that lessons-learned spending was 0.04% of the budget. — [OIG report PDF](https://www.oversight.gov/sites/default/files/oig-reports/IG-12-012.pdf); [Route Fifty coverage](https://route-fifty.com/digital-government/2012/03/is-nasas-knowledge-management-program-obsolete/281059)
- NASA OIG IG-10-024 (2010) found a NASA corrective-action tracking system "significantly underutilized" and not an effective tool for managing corrective action plans. This is the verify-the-fix stage specifically. — [IG-10-024 PDF](https://www.oversight.gov/sites/default/files/oig-reports/IG-10-024.pdf)
- Google SRE book (2016), ch. 15: postmortem drafts are reviewed by senior engineers for completeness and for whether the action plan is appropriate, and "An unreviewed postmortem might as well never have existed." The chapter does not describe verifying that action items were completed or that they helped. — [SRE book ch. 15](https://sre.google/sre-book/postmortem-culture/)
- SRE Workbook (2018), ch. 10: without a formal tracking process, postmortem action items "are often forgotten, resulting in outages". Its worked bad example has only one action item with a tracking bug. — [SRE Workbook ch. 10](https://sre.google/workbook/postmortem-culture/)
- Lunney, Lueder & Beyer, "Postmortem Action Items: Plan the Work and Work the Plan" (USENIX ;login:, Spring 2017) describes Google's later practice of classifying and prioritising action items so they get done. — [USENIX ;login:](https://www.usenix.org/publications/login/spring2017/lunney)

**Practitioner/anecdotal (weak, not peer-reviewed):**
- One engineer's analysis of 200 postmortems: of 94 with follow-up data, 67% left at least a third of their action items uncompleted. Items that lived only in the document had near-zero completion. 13% of incidents were traceable to an unfinished prior action item. — [aws.plainenglish.io blog](https://aws.plainenglish.io/we-analyzed-200-production-incident-postmortems-heres-what-we-found-12d7b7f324b7)
- Unsourced claims of ~30% or <40% industry completion rates. Treat them as anecdote. — [DEV post](https://dev.to/solobuilder/why-nobody-completes-postmortem-action-items-and-how-to-fix-it-37ee)
- Incident.io data on 14,000 follow-ups: median completion time is 7 days. This measures speed, not the share left undone. — [incident.io](https://incident.io/blog/where-does-the-time-go-after-you-resolve-an-incident)

### Inferences
- The failure has a consistent shape: organisations perform record and analyse (they write the PDSA plan, the lessons-learned entry, the postmortem) and often decide and change, but skip or degrade the step that checks whether the change produced the predicted effect. Writing the record gets mistaken for closing the loop.
- There are two distinct skip points: (a) the change is never made (unfinished action items, unused lessons) and (b) the change is made but its effect is never measured (PDSA without prediction or regular data). Both count as a missing VERIFY, but they need different mechanisms. (a) needs a tracker that won't let items vanish. (b) needs a prediction recorded *before* the change and a measurement after it.
- The SRE book's evolution from 2016 (review the document) to the 2018 Workbook and the 2017 ;login: article (track the action items) is a single organisation discovering the skipped stage in its own loop.
- NASA's case shows a *mandated* review of a lessons database did not produce use. A rule that someone should verify is not the same as a mechanism that makes it happen.

### Gaps
- I found no peer-reviewed study measuring postmortem action-item completion or effectiveness across organisations. The Learning from Incidents community (Allspaw and others) argues that action items are an over-weighted output of incident analysis, but I did not retrieve a primary source this session.
- I did not obtain the exact Taylor 2014 percentages for use of prediction and regular data over time, because the full text was blocked. Only the iterative-cycles figure (14/73) is verified.
- There is no direct comparative evidence that VERIFY is skipped *more* than other stages. The evidence shows it is frequently skipped. "Most often" is an inference from the pattern.

## 3. Is independent checking a recurring requirement, and does it work?

### Takeaway
Independent checking recurs across finance (segregation of duties), safety-critical engineering (NASA IV&V), software (code review, testing the tests) and science (replication, peer review, pre-registration). The strongest empirical evidence that author self-verification fails comes from science and medicine. Original authors reported 97% significant results, but independent replications reproduced 36%. Pre-registered studies report positive results at about half the rate of the standard literature. Physicians' self-assessments mostly fail to track external measures. In software, independent review correlates with fewer defects, but its actual output is mostly not defect-finding.

### Cited Findings
**Empirical, science:**
- Open Science Collaboration, "Estimating the reproducibility of psychological science", *Science* 2015. 97% of the 100 original studies reported significant results, against 36% of the independent replications. Replication effect sizes were about half the originals. Pooling original and replication left 68% significant, but only under a no-bias assumption. — [Dundee copy of paper](https://discovery.dundee.ac.uk/ws/files/7385883/RPP_SCIENCE_2015.pdf); [Nature news](https://www.doi.org/10.1038/nature.2015.18248)
- Scheel, Schijen & Lakens, "An Excess of Positive Results", *AMPPS* 2021. The first hypothesis was supported in 96% of standard psychology papers (n=152), against 44% of Registered Reports (n=71). Excluding replications, it was 96% against 50%. The authors caution that this is not a direct causal test, since RRs include more replications. — [APS journal page](https://www.psychologicalscience.org/journals/ampps/25152459211007467/); [TU/e record](https://research.tue.nl/en/publications/an-excess-of-positive-results-comparing-the-standard-psychology-l/)

**Empirical, self-assessment:**
- Davis et al., *JAMA* 2006;296(9):1094–1102, systematic review: of 20 comparisons, 13 showed little, no or inverse relationship between physicians' self-assessment and external assessment. Accuracy was worst among the least skilled and the most confident. The authors recommend leaning on external assessment. — [PubMed 16954489](https://pubmed.ncbi.nlm.nih.gov/16954489/)

**Empirical, software:**
- Bacchelli & Bird, ICSE 2013 (Microsoft; observation, interviews, comment classification). Finding defects is developers' top stated motivation for review, but defect-related comments are a small share of actual review feedback. Knowledge transfer, team awareness and alternative solutions dominate. — [Microsoft Research](https://microsoft.com/en-us/research/?p=164195); [PDF](https://web.eecs.umich.edu/~weimerw/2018-481/readings/codereview.pdf)
- McIntosh, Kamei, Adams & Hassan, MSR 2014 (Qt, VTK, ITK). Low review coverage and low participation are associated with up to roughly 2 and 5 extra post-release defects per component. Coverage was significant in only 2 of 4 releases, so *participation* (engaged reviewers, not rubber-stamps) carried more weight. — [paper PDF](https://rebels.cs.uwaterloo.ca/papers/msr2014_mcintosh.pdf)
- Shimagaki et al. (ICSE 2016, Sony Mobile) did *not* replicate the coverage/participation–defect link, though context-aware review measures were associated with defects. — [paper PDF](https://rebels.cs.uwaterloo.ca/papers/icse2016_shimagaki.pdf)
- Petrović & Ivanković, "State of Mutation Testing at Google", ICSE-SEIP 2018. Diff-based mutation analysis covered more than 70,000 diffs and 1.1M mutants, and surfaced 150,000 actionable findings in code review. Developer-rated usefulness rose from 20% to 80% as the tool was tuned on developer feedback. Mutation testing is an independent check on whether the tests (the author's own verification) actually detect faults. — [Google Research](https://research.google/pubs/state-of-mutation-testing-at-google/); [PDF](https://web.eecs.umich.edu/~weimerw/2022-481W/readings/mutation-google.pdf)
- Petrović et al., "An Industrial Application of Mutation Testing" (ICSTW 2018), with Just et al.: over 30,000 developers and 1.9M change sets. — [PDF](https://people.cs.umass.edu:443/~rjust/publ/industrial_mutation_icst_2018.pdf)

**Frameworks/requirements (institutional practice, not effect evidence):**
- DeMillo, Lipton & Sayward, "Hints on Test Data Selection: Help for the Practicing Programmer", *IEEE Computer* 1978. This is the origin of mutation analysis: judge test adequacy by whether the tests kill deliberately injected faults. *(bibliographic, not fetched)*
- Segregation of duties / four-eyes principle in financial controls (COSO; SOX §404 internal control assessments, with management's assessment attested by an external auditor). *(bibliographic, not fetched this session)*
- NASA Independent Verification & Validation (IV&V) Program: technical, managerial and financial independence from the developer. *(bibliographic, not fetched)*
- Popper, *Logik der Forschung* (1934; English 1959): claims must be falsifiable and survive attempts at refutation. Science treats scrutiny by others as the test. *(bibliographic, not fetched)*

### Inferences
- The independence requirement is recurring and mostly *institutional*: auditors, IV&V, replications, peer review, code review. Each institution appeared after a field found that authors' own checks were biased by the same assumptions that produced the work. Authors' 97% against replicators' 36% is the cleanest quantified case.
- A second form of independence is *mechanical*: mutation testing and pre-registration don't need a second person. They need a check the author cannot shape after seeing the result. Mutants are generated by the tool, and predictions are locked before the data. Here independence means the check is fixed before or outside the author's influence, not merely that a different human runs it.
- The code-review evidence says independence alone is not enough. What counts is engaged participation (McIntosh), and what review actually produces is often not verification at all (Bacchelli & Bird). A second pair of eyes that does not look is a ritual.

### Gaps
- I found no empirical effect sizes this session for SOX/segregation of duties or NASA IV&V. Their role as requirements is well documented, but their measured effectiveness was not checked.
- I did not retrieve "rubber-stamp review" studies (for example, review speed against defect detection). The concept is supported only indirectly, by McIntosh's participation finding.
- I did not retrieve peer-review limitation studies, such as reviewers missing deliberately inserted errors (BMJ studies by Godlee/Schroter). These are known in the literature but not verified here.

## 4. Counter-evidence: where self-assessment suffices, verification costs, and checks that became ritual

### Takeaway
There is real disconfirming evidence. Mandated checks without engagement can show no effect (Ontario surgical checklists). Independent checks cost resources and may not pay back (NASA's lessons-learned spending was defended as only 0.04% of the budget, yet produced little). Code-review and mutation results do not replicate uniformly across organisations. The defensible claim is not that independent verification works. It is that a verify stage with a pre-committed criterion and real engagement outperforms self-report, while ritualised verification can fail to deliver its benefit.

### Cited Findings
- Urbach et al., *NEJM* 2014 (101 Ontario hospitals, natural experiment). A mandated surgical safety checklist was not associated with a significant reduction in mortality (0.71% → 0.65%, OR 0.91, 95% CI 0.80–1.03, P=0.13) or complications (3.86% → 3.82%, P=0.29). This contrasts with the 2009 WHO study. Leape's editorial argued effectiveness depends on local adaptation and team engagement, not mandate; Gawande raised methodological concerns. — [PubMed 24620866](https://pubmed.ncbi.nlm.nih.gov/24620866/); [PSNet](https://psnet.ahrq.gov/issue/introduction-surgical-safety-checklists-ontario-canada)
- Shimagaki et al. 2016: the code-review-coverage benefit did not replicate at Sony Mobile. — [PDF](https://rebels.cs.uwaterloo.ca/papers/icse2016_shimagaki.pdf)
- Mutation testing at Google needed heavy filtering ("arid" line heuristics) and a feedback loop before usefulness rose from 20% to 80%. Naive independent checks generate noise that developers ignore. — [Google Research](https://research.google/pubs/state-of-mutation-testing-at-google/)
- Full mutation analysis is too expensive at Google's scale, hence the diff-based approach. Verification costs force the check to be scoped. — [Google Research](https://research.google/pubs/state-of-mutation-testing-at-google/)
- Self-assessment is not uniformly useless: Davis 2006 found 7 of 20 comparisons showed a positive association between self- and external assessment. — [PubMed 16954489](https://pubmed.ncbi.nlm.nih.gov/16954489/)
- Scheel et al. caution that the RR/standard gap may partly reflect RRs containing more replications, not only bias removal. — [APS](https://www.psychologicalscience.org/journals/ampps/25152459211007467/)
- The OSC 2015 pooled estimate (68% significant) shows the original literature was not mostly false. The 36% figure measures a failed independent re-check, not a 64% falsehood rate. — [Dundee copy](https://discovery.dundee.ac.uk/ws/files/7385883/RPP_SCIENCE_2015.pdf)

### Inferences
- Ritualisation is the recurring way independent checks fail: the checklist ticked, the review approved without reading, the lessons database populated but never queried, the postmortem reviewed for completeness but not followed up. The common factor is that the check verifies the *artefact's existence or form* rather than the *outcome against a prediction*. That is the PDCA "Check" degradation Deming objected to, repeated across fields.
- Verification has a cost and a noise budget. Where a check produces many low-value findings (early mutation testing at 20% usefulness), people learn to ignore it. A verify stage has to be tuned for signal, or it decays into ritual.
- For the hypothesis: the evidence supports the claim that the loop recurs and that VERIFY is the commonly skipped or degraded stage. It also supports the claim that independence (human, or mechanical through pre-commitment) recurs as a requirement. It does *not* support treating independence as sufficient. Engagement, a pre-recorded prediction, and checking outcomes rather than artefacts are the conditions under which it worked in these sources.

### Gaps
- I did not find a cost-benefit study of independent verification (for example, IV&V return on investment) in this session.
- I did not find formal evidence on when self-assessment *is* adequate, beyond the minority of positive comparisons in Davis 2006. The self-assessment literature on simple, frequently fed-back tasks would be the place to look.
- I did not retrieve direct evidence on rubber-stamp code review rates.
