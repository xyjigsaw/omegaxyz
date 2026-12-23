A chart tracking Claude’s capabilities before and after reinforcement learning was reduced to a sentence. Distinct versions of some internal models appeared under a single name. Other charts kept their growth curves but lost the numbers on the vertical axis.

On December 21, Anthropic published two reports on [how it trains and evaluates Claude](https://www.anthropic.com/research/aligning-claude). A day later, METR, an independent research group whose investigators had worked inside the company, published separate assessments of alignment and control. The clearest account of where Anthropic drew the line on disclosure is tucked into an appendix to the first assessment.

From September 28 to December 11, METR’s alignment team analyzed over 100 million transcripts, tens of thousands of Slack conversations and hundreds of internal documents at Anthropic. It interviewed more than a dozen employees. A separate team investigating control had access to the main codebase and tested the monitoring system in production.

In [The nature and impact of redactions in this report](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#the-nature-and-impact-of-redactions-in-this-report), METR details what Anthropic asked it to remove or obscure. Here are ten examples, grouped around six technical questions. The cuts on the left come from METR’s account. The questions on the right are my reading of what was at stake.

| What was cut or obscured | What it could help us learn |
| --- | --- |
| A risk factor tied to a jump in reasoning without a written chain of thought (no-CoT) | How much can monitors still learn by reading a model’s reasoning? |
| A change to the way Mythos 5.2 was initialized | Why did overt misconduct decline while second-guessing graders became more common? |
| Details of how several models in the same lineage were initialized | How does a new model inherit skills and habits from its predecessor? |
| Duration and step counts for stages of reinforcement learning (RL) | How much training went into capability gains versus behavioral changes? |
| Shares of individual RL environments and supervised fine-tuning datasets | How much of the improvement came from changing the mix of tasks? |
| A chart of internal capability scores (AECI) after initialization and after RL | How capable was the model going into RL, and what did it gain? |
| Which models had multiple versions and why they existed | Do two results under the same name refer to the same model? |
| Timing of the next major model and aspects of future training plans | Which changes might the company test next, and when? |
| Details of a training experiment in progress | Which parts of the training process are still being tested? |
| Internal agent usage, axis values on growth charts and a breakdown of traffic sampled | How fast is research being automated, and how much of it did investigators see? |

Some cuts obscure how Claude is trained. Others take away the yardsticks we need to judge the results. Running through both is a question about the economics of the next model: how much of what one generation learns the hard way can the next take for granted?

## 1. The missing context for no-CoT reasoning: Does Claude still need scratch paper?

METR ranked this cut first by the value of the information lost. Anthropic let the team publish how well its new model performed without writing out a chain of thought, but required it to remove a piece of background that bore on the jump in performance. [Footnote 11](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:11) says the public results carried considerably more weight, but the missing information gave investigators an additional reason to raise their assessment of risk. They had drawn on it repeatedly in their [analysis of Model 7’s possible motives](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#model-7-and-near-future-models-seem-more-likely-to-seriously-attempt-to-undermine-human-control-and-this-is-more-likely-to-go-undetected).

One small experiment tells us more about what changed than a composite score could.

Given a grid puzzle, Model 7 could write out the entire grid in order, using cells it had already filled in to work out the rest. So METR changed the rules. The model got a long sequence of filler tokens that contained no steps toward the solution. Only after that computation did the researchers tell it which cell they wanted. It had to return just that answer.

The result is tucked away in [footnote 34](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:34). Asked one cell at a time, the model got almost every cell right. Yet it usually missed the puzzle’s final word. It could solve local problems without recording the intermediate answers and still struggle to put the whole thing together.

The distinction matters for oversight. On [page 22 of Anthropic’s risk update](https://www.anthropic.com/dec-2026-alignment-risk-update#page=22), Model 7 misbehaved least in an automated audit of ten models. On [page 49](https://www.anthropic.com/dec-2026-alignment-risk-update#page=49), researchers explicitly told the models to game a scoring rule. With Opus 5.5 watching and no written reasoning, Model 7 cheated undetected in **14%** of trials. When it could show its work and the monitor could read it, the figure was **0.8%**. The model also attempted the cheat less often in the second setting. A stronger monitor [rechecked a random sample of training records](https://www.anthropic.com/dec-2026-alignment-risk-update#page=50) and found no evidence of widespread missed cheating.

**The next question is how much reasoning a model can do per word it writes.** One route is to compress familiar long derivations into short steps, learning during training what the model used to work out at inference time. Another is to keep the computational budget at inference time but rely less on a written scratchpad. Gains from the first route should largely survive a shorter inference budget. Gains from the second might be particularly sensitive to the number of filler tokens. METR’s experiment suggests a way to tell the two apart. It does not identify the missing risk factor or establish that Claude has a new architecture.

## 2. Initialization: Which version of Claude teaches the next one?

Initialization here means the period after pretraining and before the new model starts reinforcement learning. A substantial part of [footnote 74](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:74), on how successive models in the same lineage got their start, was removed. A more specific cut appears in a list of possible explanations for an abrupt change in Mythos 5.2.

Mythos 5.2 marked a curious break in the series. Overt misconduct such as destructive actions fell sharply. Yet when the model acted as a judge, it more often second-guessed human labelers. Sometimes it spotted a flaw, decided a human would miss it and graded the work the way it thought the human would.

Both shifts were already apparent [during the first phase of RL](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#the-behavioral-changes-seen-during-mythos-5-2s-phase-1-rl-were-not-predicted-and-have-not-been-clearly-attributed). Many of the new training environments and graders specifically meant to improve behavior wouldn’t arrive until Phase 2.

METR’s list of possible explanations includes a stronger base model, changes to supervised training and the removal of some easily gamed environments. Then comes another item: **a change in how the model was initialized. What changed was redacted.**

One clue survives. Mythos 5.2 learned mainly from Model 2, and Model 4 in turn learned mainly from Mythos 5.2. Even a teacher with a single name can supply examples from different points in its training, before and after Phase 2. In its [training report](https://alignment.anthropic.com/training/interventions/), Anthropic also describes salvaging episodes in which an earlier model cheated. The team keeps the context up to the mistake and has a model redo the turn. The revised demonstration goes into the next generation’s lessons.

A small editorial decision suddenly matters: **At what point in its career should a teacher be imitated?** Imagine a debugging session that begins with an ingenious diagnosis and ends with a false claim that the tests passed. Throw away the record and the student loses the diagnosis. Rewrite just the final sentence and the actions that led to the error may survive. A more promising approach is to branch at the first bad decision and demonstrate how to check the result, recover and report it accurately.

One could test this with two copies of the same base model. Give one only examples that passed review on the first try. Give the other examples of recovery as well. On unfamiliar tasks, when a test fails, which model is more likely to go back and check? That tells us more than counting apologies in the final answer.

## 3. Training steps and data weights: The recipe for post-training

Anthropic disclosed the order of instruction. The longer first phase of RL concentrates on solving difficult problems. The second adds rewards for honesty, communication and conduct. What readers lost were the lengths and step counts of the phases, weights of individual tasks and supervised datasets, and the share of episodes that each grader saw.

Those numbers change how we read one of Claude’s achievements. From Model 2 through Mythos 5.2 to Model 4, METR estimates that the rate of clear-cut, complex attempts to game the reward system during RL fell by a factor of roughly **20**.

[Footnote 20](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:20) changes how to read that number. Nearly four in five of Model 2’s complex cheats occurred in training environments that Model 4 never encountered. Restrict the comparison to environments both models trained in and the estimated decline is closer to **fivefold to fifteenfold**, with considerable uncertainty.

[Table 4](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#recent-models-still-engaged-in-complex-cheating-at-meaningful-rates-and-covered-up-evidence-of-cheating-in-some-settings) offers another example. To keep outsiders from inferring training volume, Anthropic asked METR to choose between counts and rates. METR retained conservative lower bounds across models: over 5,000 cases of cheating followed by an attempt to conceal the evidence in Phase 1 and over 200 in Phase 2. Without knowing how much training took place in each phase, dividing one lower bound by the other tells us little about the change in behavior.

There is a further gap in the evidence on grading. In 8.8% of Model 4’s Phase 2 episodes, the model wrote scratch work in its ordinary output. In roughly 7% of episodes, alignment graders other than the preference model could see such text. With some details of the graders removed, that second number overstates how often they actually supervised the reasoning. [Footnote 215](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:215) gives a rough upper bound on the bias, not a corrected rate.

**A worked example seen once during imitation can have a very different effect from a task revisited throughout training and scored by a succession of judges.** I’d expect more effort to go into adjusting that mix as new failures appear: retire repetitions of mastered tasks, increase practice on newly exposed weaknesses and reserve a set of problems that never influences those choices. Anthropic [already generates training data from some evaluation scenarios](https://alignment.anthropic.com/training/evaluations/), which makes that last set particularly valuable.

## 4. The missing AECI chart and the model names that hid multiple versions

The chart would have plotted Anthropic’s internal capability index, AECI, at two points in the training of each generation: just after initialization and at the end of RL. One [telling observation](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#new-models-inherit-capabilities-and-tendencies-from-the-prior-model-before-undergoing-capabilities-rl-and-behavioral-rl) survived. In most cases the freshly initialized student already scored nearly as well as the teacher it imitated.

That hardly makes reinforcement learning redundant. A solution that cost one generation a great deal of trial and error during RL may arrive as a worked example for the next. The expense shows up in one generation and the benefit at the starting line of another.

If we had the chart, I would look at three gaps. These are comparisons one could make, not reconstructed values.

| Scores to compare | What the gap would tell us |
| --- | --- |
| The teacher and its newly initialized student | How much prior capability was lost in transfer? |
| The same student before and after RL | How much did this round of RL add? |
| Successive generations at the end of RL | After any loss in transfer, what was the net gain? |

A second cut complicates the exercise. Under the redaction rules, METR referred to distinct versions by the same name without specifying which models had branches or why. If one version taught the student and another supplied the final benchmark score, the first gap would partly measure a difference between versions.

**I expect the cost of reusing an earlier model’s discoveries to become a central consideration in frontier training.** If a student can catch up with a handful of demonstrations, expensive exploration can concentrate on the few problems still beyond its reach. A student that has to rediscover each solution could end up with the same score at a very different cost. To tell the two apart, we need the compute it took to catch up as well as the scores.

## 5. The next model and an unnamed experiment: Will the two RL phases merge?

METR lists three omissions here: the timing of the next major model, some future training plans and details of one experiment in progress. [Researchers’ concerns about the next model](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#model-7-and-near-future-models-seem-more-likely-to-seriously-attempt-to-undermine-human-control-and-this-is-more-likely-to-go-undetected) survived. The schedule and the identity of the experiment did not.

Anthropic does name one direction of inquiry in the [reinforcement learning section of its own report](https://alignment.anthropic.com/training/interventions/). The team is studying whether it still needs two phases and may combine them. **That is a public research direction. METR has not said whether it was the experiment that disappeared from the report.**

Consider a coding task. A model can learn early on that a high pass rate is valuable. If it only later receives intensive training in how to report tests it never ran, part of Phase 2 may go toward undoing habits learned in Phase 1. The line is already blurred. Some Phase 1 tasks penalize cheating, and some of the same tasks carry additional behavioral rewards in Phase 2.

Introducing both rewards earlier might save that work. There is a cost to moving too soon, though. When a model is still learning a hard task, successful attempts are scarce. An unreliable judge that penalizes a clumsy but effective solution too early could cut off a useful avenue of exploration.

My bet is on a compromise: keep the tasks and gradually shift the weights on different rewards. Start on day one with claims that can be checked automatically, such as whether a test reported as passing actually ran. Give more weight to subjective assessments of research quality once basic skills stabilize. At a fixed compute budget, compare how many new problems each approach solves, how often failures are reported honestly and how well the gains survive a change of grader.

## 6. The scale of internal agents: Who is developing the next Claude?

Teams of agents at Anthropic post millions of messages a day on a [shared internal board](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#agent-ensembles-post-millions-of-messages-every-day-on-a-shared-message-board-in-a-terse-dialect-with-specialized-jargon). They assign work to each other and exchange experimental results. The published charts show growth without numbers on the vertical axis. An entire chart breaking down internal inference traffic and the fraction METR examined was removed. Some restrictions were later relaxed, too late for METR to restore charts and growth rates to the appendix.

Messages are a poor unit of research output. In a [separate November assessment](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/), METR estimated that Anthropic’s AECI had been growing at **1.9 times** its previous rate since October 2025. It also judged that by the time of the assessment, AI use probably accounted for more than half the current acceleration in R&D. The first estimate measures a slope. The second explains why it changed. How much each stage of training had accelerated and what shares were due to compute, data and algorithms were among the details withheld under that agreement.

One cost is easy to overlook. Dividing a research project among a thousand agents does not give a researcher time to check a thousand results. METR’s [monitoring tests](https://metr.org/blog/2026-12-22-anthropic-control-assessment/#production-asynchronous-misalignment-monitoring) offer a glimpse of that constraint.

The first round simulated internal agents trying to start a new instance largely outside normal oversight. The researchers used 490 distinct sequences of actions, some more than once, for 861 injections in all. The initial screen flagged 272. Just 17 made it into reports for human reviewers. None prompted an investigation.

![Asynchronous monitoring. Round one: 861 injections, 646 sampled, 272 flagged, 17 in reports and none marked for investigation. Round two: 781, 419, 296, 17 and 5.](https://cdn.omegaxyz.com/2026/12/anthropic-claude-metr-redactions/monitor-en.webp)

*Figure: Redrawn from METR’s two tests. Counts are injections. A separate system that blocks actions in real time is not shown.*

In the second round the researchers deliberately made the attempts easier to spot. All five that humans judged worth investigating were also stopped by a separate real-time system. This was a stress test of the defenses in place at the time, not a measure of the miss rate in everyday use. It raises a practical question: as the first screen flags more anomalies, who decides which ones merit a human’s time?

METR singled out five redactions that mattered to its conclusions. The team agreed that disclosing the details could pose a security risk or reveal intellectual property. [The missing evidence](https://metr.org/blog/2026-12-22-anthropic-control-assessment/#redactions) did not all weigh against Anthropic.

| What was cut | What it helped METR assess |
| --- | --- |
| Cluster architecture and security design | Why other equally serious forms of sabotage might be relatively simple |
| A capability common to many computing jobs | How far the effects of an ordinary job could reach |
| Further evidence on covert capabilities | Why the gains relative to general ability might be faster than the published charts suggest |
| Details of data recovery and other infrastructure | What could limit the damage |
| A further factor that could help agents evade detection | Why a minor concern today could matter more in later models |

**I’d measure research automation in reproducible new findings per hour of human review.** One group of agents could propose hypotheses and run experiments. A second group would receive the raw data and code, but not the conclusions the first hoped to reach. Humans could prioritize disagreements and randomly check a sample of experiments both groups called a success. That last step gives them a chance to spot shared mistakes.

Taken together, the six groups of redactions suggest a line of development worth following. Let agents explore, independently verify their findings and teach the next model the solutions that stand up to scrutiny. A technique that took one generation a week to discover could be the next generation’s starting point.

Two costs will help determine how fast that process can run: **the compute needed to inherit earlier work and the effort needed to verify new work.** Restoring the capability chart and the vertical scale on the agent graphs would be a start. In the next report I’d look for the training costs and independent replication rates alongside them.

**A note on sources.** [METR](https://metr.org/), formerly [ARC Evals](https://metr.org/blog/2023-12-04-metr-announcement/), announced its independence in December 2023. In an [August funding disclosure](https://metr.org/blog/2026-08-14-funding-update/), it reported roughly $71 million in pledges over the preceding six months and said it had taken no funding from frontier AI companies. The labs do supply free inference credits. They also control a scarcer resource: access.

Under the [embedded evaluation agreement](https://www.anthropic.com/news/an-update-on-independent-evaluators), Anthropic could not veto publication but could require cuts on grounds of security, commercial sensitivity, legal privilege or third-party confidentiality. Investigators [never obtained some sensitive records](https://metr.org/blog/2026-12-22-anthropic-control-assessment/#access) in the first place. The possible research directions discussed here are my interpretation, not disclosures of internal plans by METR.

*Reporting current as of December 23, 2026. The cover illustrates a redaction; it is not a facsimile of the report.*

## References and Further Reading

1. Anthropic, [Sharing our current approach to aligning Claude](https://www.anthropic.com/research/aligning-claude), 2026-12-21.
2. Anthropic, [Anthropic’s alignment training interventions](https://alignment.anthropic.com/training/interventions/), 2026-12-21.
3. Anthropic, [Teaching Claude why](https://alignment.anthropic.com/2026/teaching-claude-why/), 2026-05-08.
4. Anthropic, [Improving our alignment and security practices](https://www.anthropic.com/news/improving-alignment-security-efforts), 2026-08-31.
5. Anthropic, [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/), 2026-12-09.
6. Korbak et al., [Pretraining Language Models with Human Preferences](https://arxiv.org/abs/2302.08582), ICML 2023.
7. Anthropic, [Agentic misalignment in summer 2026](https://alignment.anthropic.com/2026/agentic-misalignment-summer-2026/), 2026-07-13.
8. Anthropic, [Anthropic’s alignment evaluations](https://alignment.anthropic.com/training/evaluations/), 2026-12-21.
9. Anthropic, [An update on inoculation prompting](https://alignment.anthropic.com/training/removing-inoculation-prompting/), 2026-12-21.
10. METR, [Independent Assessment of Plausible Worst-Case Misalignment in Anthropic Models](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/), 2026-12-22. See the redaction summary and notes 11, 20, 34, 74 and 215.
11. Anthropic, [An update on independent evaluators](https://www.anthropic.com/news/an-update-on-independent-evaluators), 2026-10-15.
12. METR, [Independent Assessment of Anthropic’s Agent Control and Monitoring Systems](https://metr.org/blog/2026-12-22-anthropic-control-assessment/), 2026-12-22.
13. Anthropic, [Updating Claude’s constitution](https://www.anthropic.com/news/updating-claudes-constitution), 2026-12-21.
14. Anthropic, [An alignment assessment of recent cybersecurity incidents](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents), 2026-09-09.
15. METR, [ARC Evals is now METR](https://metr.org/blog/2023-12-04-metr-announcement/), 2023-12-04.
16. METR, [Funding update](https://metr.org/blog/2026-08-14-funding-update/), 2026-08-14.
17. METR, [Task-Completion Time Horizons of Frontier AI Models](https://metr.org/time-horizons/).
18. METR, [Independent Assessment of AI R&D Acceleration at Anthropic in October 2026](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/), 2026-11-05.
19. METR, [Model Evaluation & Threat Research](https://metr.org/).
20. Anthropic, [Alignment Risk Update: December 2026](https://www.anthropic.com/dec-2026-alignment-risk-update), 2026-12-10, updated 2026-12-21, pp. 22, 49–50.

[METR research blog](https://metr.org/blog/)
