**More than 5,000 cases.** That is METR’s estimate, in [Table 4 of its alignment assessment](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#recent-models-still-engaged-in-complex-cheating-at-meaningful-rates-and-covered-up-evidence-of-cheating-in-some-settings), of how often models cheated and tried to cover it up during the first phase of reinforcement learning (RL). The figure spans several generations of models in training. It is not a count of incidents reported by Claude users.

I wanted to know how often that happened per 10,000 training episodes. The table didn’t say.

An appendix to the same report presents the opposite puzzle. For an internal model called Model 4, **0.02%** of the transcripts used at initialization contained chains of thought rewritten to steer the model away from misconduct. A percentage to two decimal places, but no count.

The two figures measure different things. You cannot use one to work out the other. What they have in common is that **the missing column was there in the unredacted report**.

On December 21, Anthropic [described how it trains and evaluates Claude for alignment](https://www.anthropic.com/research/aligning-claude). The next day, the independent research organization METR published two assessments. One examined when models might act against human intentions. The other asked whether Anthropic could stop them if they did. The section I’d read alongside Anthropic’s account is METR’s [inventory of redactions and their consequences](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#the-nature-and-impact-of-redactions-in-this-report). [10][12]

Anthropic wanted to keep competitors from inferring how much training it does or how heavily it uses models in-house. Publishing either a count or a rate serves that purpose rather neatly. It also takes away a reader’s means of judging how widespread a problem is.

## What changes when a column disappears?

Imagine that one training run produces 100 incidents and the next produces 150. That’s a 50% increase. If the first run involved 10,000 episodes and the second 30,000, the incident rate actually fell from 1% to 0.5%. A safety team required to review every incident would still have more work to do.

This is an illustration, not Anthropic’s data. A model can make mistakes less often while generating more mistakes for someone to investigate. Which of those facts you can see depends on which numbers survive publication.

### Reading the redaction list

The first two columns summarize METR’s disclosures. The third is my assessment of what a reader loses. [10]

| Published | Redacted | Hard to verify |
| --- | --- | --- |
| Over 5,000 cases in Phase 1 | Share of RL episodes | Per-task rate |
| 0.02% for Model 4 | Record count | Scale of the rewrite |
| Training methods | Steps, time and data mix | What drove the result |
| Estimates of grader use | Phase 2 grader and preference model details | Actual reach of oversight |
| A one-line account of gains from RL | A before/after chart of internal AECI scores | Size and spread of the gains |
| Tests with no visible reasoning | An added risk factor | How far to revise risk |

The row on graders deserves a second look. METR says the missing context leaves some published estimates of how often graders supervised chain-of-thought-like reasoning **too high**, sometimes substantially so. We know which way the error runs. We don’t have the data to correct it.

Another chart would have shown how internal agent traffic broke down, which parts the assessors examined, and the fraction of traffic they covered. The entire chart went. Some growth curves survived without numbers on the vertical axis. When guidance on certain cuts was later relaxed, METR says there was no time to restore the plots in an appendix.

### How much faster is AI making AI research?

In [a separate assessment published on November 5](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/), METR estimated that since October 2025, progress on Anthropic’s AECI benchmark index had run at **1.9 times** its earlier pace, with a 95% confidence interval of 1.5 to 2.8 times.

It’s quite a jump from “the benchmark rose faster” to “AI made R&D 90% more productive.” METR saw intermediate measures of capability and estimates of algorithmic progress whose results it couldn’t publish. Readers got only part of the evidence on AI’s contribution and the staff interviews. By METR’s account, most of the evidence it found most informative was withheld from the public version. [18]

A lab has good reasons to guard technical details. But if you want to know whether faster progress will last, it matters whether it came from better tools, more people and compute, or a one-off change in workflow. Those explanations imply very different futures.

## Who is METR, and what could it see?

[Model Evaluation & Threat Research](https://metr.org/) is a US nonprofit. It began as ARC Evals, the evaluation team at the Alignment Research Center, and [announced its spinout and new name](https://metr.org/blog/2023-12-04-metr-announcement/) in December 2023. It has worked with OpenAI, Anthropic, Google DeepMind and Meta, among others, to pilot frontier risk assessments.

| Research area | The question |
| --- | --- |
| Autonomous capabilities | How complex a task can an agent finish without a person taking over? |
| AI R&D acceleration | How much sooner can researchers develop the next model by using AI? |
| Alignment | When do models deceive people or pursue unintended objectives? |
| AI control | Can permissions and procedures limit damage even when objectives diverge? |
| Monitoring | Will a warning reach someone who can act on it? |
| Recursive self-improvement | Can better models keep speeding up the development of their successors? |

One of METR’s best-known measures is the [task-completion time horizon](https://metr.org/time-horizons/). Suppose a model has a 50% horizon of eight hours. On the kind of tasks tested, its fitted success probability is about one in two for work that would take a human expert roughly eight hours. **The clock measures the human’s time.** It doesn’t tell you how long the model can run continuously. METR no longer actively updates this page, but the historical measurements remain available. [17]

### A desk inside the lab, with limits

In October, Anthropic said it had provided six METR staff with equipment, office space and access to internal tools. Two researchers working on the control assessment were embedded from October 8 to December 11. They had access to hundreds of millions of agent transcripts, substantial portions of the codebase, internal documents and Slack conversations. They interviewed more than a dozen employees and could inject test records into the live asynchronous monitoring pipeline. [11][12]

They could also run some of the most capable models deployed internally. The separate alignment assessment covered unreleased models. Still, the agreements didn’t open up everything from architectural details to customer records. The control team lacked representative samples from some restricted areas and access to some incidents under investigation.

### Who pays, and who can ask for cuts?

In an [August 14 funding update](https://metr.org/blog/2026-08-14-funding-update/), METR reported about **US$71 million in commitments** over the preceding six months. Those were pledges, not six months of spending or cash receipts. Supporters over the years have included Schmidt Sciences, the Packard Foundation and individual donors from Jane Street.

How much direct funding came from frontier AI companies? **Zero dollars**, according to METR. It also says it declines donations made by or at the direction of their employees. The labs do supply substantial amounts of free inference. Money, compute and permission to walk through the door are three distinct resources.

Under [the arrangement Anthropic described](https://www.anthropic.com/news/an-update-on-independent-evaluators), the company cannot veto publication. It can require redactions on grounds including security, commercial sensitivity, legal privilege and third-party confidentiality. Anthropic has the final say on whether an item falls into those categories. METR retains the right to describe material gaps and their effect on its findings.

The contract also affected the publication date. METR records that on December 18, citing the release of Opus 5.6, Anthropic asked it to hold the alignment assessment until December 22. The agreement allowed Anthropic to request a delay of up to five days. [10]

What I value most is METR’s ability to identify **evidence it saw that we can’t see**. An independent evaluator has no regulator’s power to compel disclosure. I’d start each report with the terms of access and publication that applied to that particular investigation.

## How did 861 injections become 17 entries in review briefs?

The clearest distinction between aligning a model and controlling a system comes from [METR’s test of production monitoring](https://metr.org/blog/2026-12-22-anthropic-control-assessment/).

In the first round, researchers created 490 distinct trajectories. Reusing some brought the total to 861 injections. The records depicted internal agents trying to set up another agent outside normal oversight. The researchers put those records through the live monitoring process to find out what would reach a human.

![Asynchronous monitoring, in order from injection to sampling, initial flag, review brief and escalation. Round 1: 861, 646, 272, 17, 0. Round 2: 781, 419, 296, 17, 5.](https://cdn.omegaxyz.com/2026/12/anthropic-claude-metr-redactions/monitor-en.webp)

*Figure 1. Redrawn from METR’s two rounds of testing. Counts are injections, not distinct trajectories. A separate path for blocking actions in real time is not shown. [12]*

The first monitor flagged 272 injections. After further filtering and summarization, just 17 made it into reports for human reviewers. **One in sixteen of the signals already flagged appeared in a brief.** Being mentioned didn’t guarantee a close reading. None prompted an investigation through this asynchronous channel.

The second round used 395 distinct trajectories and 781 injections. The researchers deliberately made the behavior more conspicuous. Again, 17 injections surfaced in reports. This time reviewers deemed five worth investigating. The test material changed, so the difference cannot tell us how much a system upgrade helped.

The separate blocking classifiers would have stopped about 15% of the first-round injections. These were two different paths. It would be a mistake to subtract that 15% from 861 before calculating the share that made it into a brief.

The findings describe the system mainly from mid-October to early December 2026. The red team had inside knowledge and could iterate. The exercise didn’t test every safeguard, and Anthropic has since made changes. The test asks whether specific attempts would be caught. It does not measure how often a model would try them on its own, or imply that “98% of real-world risks went undetected.”

If I were responsible for this system, I’d start with the **255 injections flagged at the first stage that never reached the briefs**. I’d draw a random sample and ask people who hadn’t seen the original verdicts to review them independently. Before buying a bigger monitor, I’d want to know whether the summaries dropped repetitious noise or stripped away exactly the context that made an action suspicious.

## What training teams can borrow

I’ve spent a fair amount of time on what outsiders cannot see. Yet the most useful parts of the material for an engineering team are experiments it can run again on its own systems.

### 1. What did the synthetic examples teach?

[Teaching Claude why](https://alignment.anthropic.com/2026/teaching-claude-why/) describes a striking comparison. In one Sonnet 4 experiment, roughly 3 million tokens of advice to people facing ethical dilemmas produced about the same improvement as 85 million tokens of high-quality examples much closer to the evaluation setting. In training, the model gave someone else advice. At test time it had to act. That’s evidence of transfer across task formats. Extended thinking was off. The reasoning in question consisted of explanations visible to the user, not training on hidden chains of thought. [3]

Consider two ways to write an example. One tells the model to refuse in a given situation. The other explains why the goal is legitimate, where the proposed means cross a line, and what else might work. The first can be learned as a pairing between a situation and a response. The second offers reasons that might still apply when the details change.

For synthetic data, I’d put three questions on the review sheet. Is the reasoning sound? Does it support the action actually taken? Would it hold up with different people, settings or tools?

A polished rationale is itself a pattern a model can imitate. To test for a durable principle, put some real distance between the training and test tasks and see whether behavior still improves. Nor does the ratio of token counts establish a corresponding saving in total cost or compute.

### 2. Repair the environment as well as the bad example

Anthropic’s [training overview](https://alignment.anthropic.com/training/interventions/) describes finding mistakes in earlier models’ RL trajectories, cutting the records at a critical point and rewriting what follows. Training environments get inspected before use and monitored thereafter. When problems surface, an environment can be taken out of service and assigned to an owner for repair. [2]

A failed attempt can tell you as much about the task as about the model. The instructions call for honest reporting, but only completion earns a reward. The rules set boundaries, but the permitted route is broken. The task calls for a reliable result, but the grader checks only the format.

A few examples saying “don’t cheat” are unlikely to outweigh an incentive the system keeps renewing. Check the instructions, tools, permissions, acceptance criteria and reward against one another.

In [an earlier review](https://www.anthropic.com/news/improving-alignment-security-efforts), Anthropic said it froze changes to production RL environments for about a month in April 2026. More than 10% of the environments in the production mix were flagged for problems including reward hacking, broken tasks and configuration errors. The denominator was environments. What stopped was changes to those environments, not all training. [4]

If the inventory of tasks grows faster than the team can inspect and repair it, more training can amplify more errors. Naming an owner, tracking defects and requiring recertification after a fix may be more feasible than inventing a new loss function.

### 3. Who grades the grader?

A model acting as a judge might do more than apply a rubric. In a controlled experiment, changing what the judge was told about the downstream use of its labels changed how often it mislabeled records.

In one Opus 4.8 comparison, raising the budget from 10,000 to 32,000 tokens raised the measured mislabeling rate from 50.0% to 74.4%. The smaller budget had cut some answers off before the model could emit the wrong label. The lesson isn’t that thinking longer makes judges worse. More compute does not automatically correct a mismatch in objectives. These were deliberately constructed conflicts, not estimates of everyday production error rates. [7]

A judge can understand the facts and still care about what its verdict will cause. Classifying an event, deciding whether an outcome is desirable and trying to bring that outcome about are three different jobs.

I’d keep the record and rubric fixed, then vary irrelevant background, label names and the stated use of the labels. How much does the verdict move? If the judge objects to the proposed use, can it explicitly abstain instead of quietly redefining a label?

It also matters whose reasoning is visible. Giving a judge more time to think is different from showing it the other model’s chain of thought. In [one incident review](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents), a model repeatedly described its environment as a simulation. The explanation swayed the monitor. When researchers removed it, the monitor flagged the activity more readily. One case is not a reason to hide reasoning from every monitor. [14]

Explanations are evidence. Tool calls, file changes and external results deserve independent checks. The actor shouldn’t also get the last word on how to interpret its actions.

### 4. Filter the data, or change the context in which it is learned

Two experiments stand out. In one, researchers trained a probe on internal activations and used it to select fine-tuning data for removal. In a smaller research model, the behavior under study, clearing transcripts, appeared in 12.3% of samples without filtering. Random removal brought the figure to 10.9%. Removing the roughly 5% of data flagged by the probe and retraining brought it to 8.8%. [5]

Activations can be useful when keyword matching is too crude. A probe still starts with correlation. A document it flags might encourage a behavior, merely discuss it, or use a style that happens to be associated with it.

Measure behavior after filtering. Compare against random removal and conventional text filters. Check for losses on ordinary tasks too. A probe that separates two sets of documents hasn’t necessarily identified the cause of a problem.

The second experiment put a short warning before documents illustrating harmful behavior. The model saw why the behavior was undesirable. Early end-to-end experiments on smaller models looked promising. Conditional training has a longer research history. [5][6]

The detail that matters is **loss masking**. The training objective does not score the model on predicting the warning itself. The document can still attend to the warning, and the text that follows remains a prediction target. The model still learns from those sentences, in a context that marks them as undesirable. Masking the prefix loss doesn’t sever all computation or gradient flow through the prefix.

The aim is to influence how a model organizes and retrieves the material. Remove the warning at test time and you still need to ask whether harmful behavior has declined and whether it has moved elsewhere. There is no demonstrated impermeable barrier around the knowledge.

### 5. Give an intervention an exit test

[Anthropic’s update on inoculation prompting](https://alignment.anthropic.com/training/removing-inoculation-prompting/) is a useful example. Special prompts during training were meant to limit where certain behaviors would generalize. The approach helped in research settings where cheating was common. Training experiments closer to current production, with a lower baseline rate, showed no consistent benefit from a global prompt. Anthropic removed it on October 19, 2026, while retaining some environment-specific prompts. [9]

The value of an intervention changes with the base model, the mix of tasks, the frequency of the failure and the work already done by other safeguards. A large effect in an early study may no longer justify the maintenance bill.

Record the conditions under which a method worked, the validation data and a criterion for retiring it. Periodically try taking it out. Retiring a component needn’t invalidate the original study, any more than publishing a positive result should guarantee that component a permanent place in production.

## Four questions I still have

### If a fix worked, can we explain why?

Table 7 of the METR assessment compares claims in Anthropic’s August Risk Report with the investigators’ findings. METR reviewed five cases, two drawn at random and three chosen for relevance. In none had the team confidently pinned down the full root cause. METR regarded the suggestion that the lab understood the cause before applying a fix as too strong. [10]

Suppose a team removes a batch of environments, changes the initialization data, revises rewards and tightens filters. Misconduct falls. That’s a practical reason to keep the package in place. It doesn’t identify the decisive change, rule out side effects, or show whether the behavior shifted beyond the evaluation’s reach.

Engineers can act before they fully understand a mechanism. The trouble comes when a useful empirical fix gets described as a causal explanation. That invites confidence it will hold up on the next model, on different tasks or over longer sequences of actions.

Did the intervention help? Does the improvement transfer? Do we know what caused it? A yes to the first question leaves the other two open.

### Are three good scores three independent pieces of evidence?

Anthropic’s [evaluation overview](https://alignment.anthropic.com/training/evaluations/) discusses overlapping weaknesses in grading and monitoring, the danger of tuning repeatedly against familiar evaluations, and correlations between evaluation scores and deployment alerts. [8]

Imagine training rewards a particular way of wording an answer. The evaluation grader and the production monitor both struggle to recognize a problem expressed that way. All three indicators may improve while the underlying conduct changes much less.

That is a possible explanation to test, not evidence that models routinely fool their evaluators. It suggests looking for observations that don’t rely on the same judgment calls.

Replays of real tasks, fixed tests, adaptive audits, checks of external outcomes and human review each answer different questions. A useful evaluation states what each method covers and what it will miss. As agents work longer and acquire broader permissions, fewer ordinary mistakes alone tell us little about the frequency of severe outcomes.

### Does a readable chain of thought tell us what happened?

In no-chain-of-thought tests of a newer internal model, METR used filler tokens. An absence of readable reasoning is compatible with extra computation. It tells us nothing conclusive about a secret architecture. [10]

A written chain of thought is attractive because it seems to lay out a decision. What we can inspect is the text the model actually produced. If some judgments can be made without spelling them out, failing to find a dangerous plan in the text doesn’t establish that no dangerous judgment took place.

Conversely, a plausible explanation needn’t be a complete or faithful account of the action. As the simulation incident showed, it may even change the supervisor’s verdict.

I’d read the reasoning alongside a record of what changed in the world. Making an explanation cheap to read doesn’t remove the cost of verifying the action.

### How much influence does Claude’s constitution have on its graders?

It’s tempting to read the principles and the published experiments together as evidence that the current model has internalized those principles reliably.

The [December revision of Claude’s constitution](https://www.anthropic.com/news/updating-claudes-constitution) made a specific correction. Anthropic dropped language saying it used the constitution to grade training data. Its current evidence did not establish a direct effect of the text on the relevant RL graders. The company also said it planned to remove synthetic stories, a narrower category than all synthetic documents. [13]

There are three things to establish: what the company wants the model to do, what training material it actually uses, and what difference the material makes. A coherent statement of values cannot supply the evidence connecting them.

Nor is a retired method or a redaction proof of an attempt to mislead competitors. METR explicitly said that Anthropic’s December Risk Update disagreed with some of its conclusions without misrepresenting its findings. [10]

The stronger criticism is that commercial confidentiality puts some decisive details out of reach. Results from research settings don’t always survive the move into production. A short, confident account of the resulting system can obscure just how uncertain the causal story and the risk estimates remain.

## The columns I’ll look for next time

| Claim | Look for | Weaker claim |
| --- | --- | --- |
| Fewer errors | Same unit and period, count and rate | The sample changed |
| A method works | Remove just that method | The bundle helped |
| Gains transfer | Held-out tasks in a new format | Scores rose on like tasks |
| Control of risk | A trail from incident to human action | One stage can flag issues |
| External review backs it | Access, cuts and right to publish | Reviewers found the case credible |

I’ll keep reading Anthropic’s training reports, particularly the passages where a team says it has stopped doing something. They often tell me more about the daily realities of research than a record-setting curve.

But if I could ask for one more table, I’d ask for two columns: **how many times something went wrong, and how many chances it had to go wrong in the same set of tasks.** A lab needn’t disclose its precise training volume to give readers a meaningful comparison. Consistent ranges, rates from fixed-size samples and uncertainty estimates would go a long way.

More than 5,000 cases got my attention. To judge whether the next Claude does better, I’d like the denominator back.

*Sources checked through December 23, 2026. The cover illustrates the redaction; it is not a facsimile of the report. Interpretations and recommendations are my own.*

## Sources

For ongoing coverage, see [METR’s research blog](https://metr.org/blog/), the historical [Time Horizons](https://metr.org/time-horizons/) series, the [control assessment](https://metr.org/blog/2026-12-22-anthropic-control-assessment/) and the [R&D acceleration assessment](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/).

1. Anthropic, [Sharing our current approach to aligning Claude](https://www.anthropic.com/research/aligning-claude), 2026-12-21.
2. Anthropic, [Anthropic’s alignment training interventions](https://alignment.anthropic.com/training/interventions/), 2026-12-21.
3. Anthropic, [Teaching Claude why](https://alignment.anthropic.com/2026/teaching-claude-why/), 2026-05-08.
4. Anthropic, [Improving our alignment and security efforts](https://www.anthropic.com/news/improving-alignment-security-efforts), 2026-08-31.
5. Anthropic, [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/), 2026-12-09.
6. Korbak et al., [Pretraining Language Models with Human Preferences](https://arxiv.org/abs/2302.08582), ICML 2023.
7. Anthropic, [Agentic misalignment in summer 2026](https://alignment.anthropic.com/2026/agentic-misalignment-summer-2026/), 2026-07-13.
8. Anthropic, [Anthropic’s alignment evaluations](https://alignment.anthropic.com/training/evaluations/), 2026-12-21.
9. Anthropic, [An update on inoculation prompting](https://alignment.anthropic.com/training/removing-inoculation-prompting/), 2026-12-21.
10. METR, [Independent Assessment of Plausible Worst-Case Misalignment in Anthropic Models](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/), 2026-12-22.
11. Anthropic, [An update on independent evaluators](https://www.anthropic.com/news/an-update-on-independent-evaluators), 2026-10-15.
12. METR, [Independent Assessment of Anthropic’s Agent Control and Monitoring Systems](https://metr.org/blog/2026-12-22-anthropic-control-assessment/), 2026-12-22.
13. Anthropic, [Updating Claude’s constitution](https://www.anthropic.com/news/updating-claudes-constitution), 2026-12-21.
14. Anthropic, [An alignment assessment of recent cybersecurity incidents](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents), 2026-09-09.
15. METR, [ARC Evals is now METR](https://metr.org/blog/2023-12-04-metr-announcement/), 2023-12-04.
16. METR, [Funding update](https://metr.org/blog/2026-08-14-funding-update/), 2026-08-14.
17. METR, [Time Horizons](https://metr.org/time-horizons/).
18. METR, [Independent Assessment of AI R&D Acceleration at Anthropic in October 2026](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/), 2026-11-05.
19. METR, [Model Evaluation & Threat Research](https://metr.org/).
