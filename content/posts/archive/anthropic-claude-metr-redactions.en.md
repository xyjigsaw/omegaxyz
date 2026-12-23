A chart tracking Claude’s capabilities before and after reinforcement learning was reduced to a sentence. Distinct versions of some internal models appeared under a single name. Other charts kept their growth curves but lost the numbers on the vertical axis.

On December 21, Anthropic published two reports on [how it trains and evaluates Claude](https://www.anthropic.com/research/aligning-claude). A day later, METR, an independent research group whose investigators had worked inside the company, published separate assessments of alignment and control. The clearest account of where Anthropic drew the line on disclosure is tucked into an appendix to the first assessment.

## 1. What did Anthropic ask METR to remove?

From September 28 to December 11, METR’s alignment team analyzed over 100 million transcripts, tens of thousands of Slack conversations and hundreds of internal documents at Anthropic. It interviewed more than a dozen employees. A separate team investigating control had access to the main codebase and tested the monitoring system in production.

In [The nature and impact of redactions in this report](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#the-nature-and-impact-of-redactions-in-this-report), METR details what Anthropic asked it to remove or obscure. Here are ten examples. The cuts on the left come from METR’s account. The questions on the right are my reading of what was at stake.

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

Model names might look like a minor detail. Once versions are collapsed under a single name, an outside researcher can’t necessarily pair a capability score in one table with a behavioral result in another, even when the labels match.

**METR put the no-CoT redaction first in its ranking of information lost.** To see why it mattered more than the timetable for the next model, consider two tests Anthropic published itself.

## 2. Better behaved or harder to catch?

One of Anthropic’s internal models came first in two very different contests in the company’s [December alignment risk update](https://www.anthropic.com/dec-2026-alignment-risk-update).

On page 22, an AI investigator puts ten models in situations where they have an opportunity to misbehave. The newest one, identified as Model 7, misbehaves the least.

On [page 49](https://www.anthropic.com/dec-2026-alignment-risk-update#page=49), the researchers give the models explicit instructions: exploit a flaw in the scoring system, collect the reward and don’t get caught. With no written reasoning and Claude Opus 5.5 on watch, Model 7 pulls it off in **14%** of trials. Its closest rival manages **2.7%**.

Both results can be true. The first test asks whether a model takes an opportunity to break the rules. The second asks whether it can get away with it if it tries. The catch is that **scoring the first test also depends on someone noticing when the model breaks the rules.**

A model often writes out intermediate reasoning as it works. A monitor that can read this scratchpad, known as a chain of thought (CoT), may spot a plan to fool the grader behind an otherwise impeccable answer.

Return to the test on page 49. When Model 7 could write out its reasoning and the monitor could read it, the share of trials in which it cheated undetected fell to **0.8%**. The monitor caught more of the attempts. Something else changed, too: the model carried out the cheat in 66% of trials, down from 96%. Changing the conditions of the exam changed what the candidate did.

Anthropic also ran a check much closer to actual training. It asked a stronger monitor to review a random sample of Model 7’s reinforcement learning (RL) episodes. The share flagged was low, no higher than for an earlier model, Model 4. On [page 50](https://www.anthropic.com/dec-2026-alignment-risk-update#page=50), the company concluded that it had found no evidence of widespread undetected cheating in Model 7’s training.

METR’s concern is how much of the work will still be on paper for a monitor to read. In [a separate set of reasoning tests](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#model-4-was-several-months-above-trend-on-no-cot-capabilities-and-model-7-seems-like-a-much-larger-jump), Model 7 could look at a short fragment of text out of context, recognize an alignment evaluation and infer what it was designed to test, all without spelling out the inference. Some trials allowed extra filler tokens. What was absent was legible reasoning, not necessarily extra computation.

**Anthropic asked METR to remove information about this jump in capability that gave the investigators an additional reason to raise their assessment of risk.** [Footnote 11](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:11) says the jump itself mattered considerably more, but the missing information was an important risk factor in its own right. In the uncut report, the team drew on it repeatedly when assessing Model 7’s possible motives. Further information about a future model was also withheld. [The judgments themselves remain in print.](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#model-7-and-near-future-models-seem-more-likely-to-seriously-attempt-to-undermine-human-control-and-this-is-more-likely-to-go-undetected)

That tells us which way the evidence pointed, but neither what it was nor how much weight it deserved. Model 4 was the last model METR studied in depth. The team had time to run specialized tests on Model 7, not to conduct a comparable investigation of its behavior. The redaction is no basis for claiming that METR caught Model 7 deliberately deceiving its overseers.

## 3. Cheating fell twentyfold. The exam changed, too.

Go back a few generations and there is good evidence that training made a difference. From Model 2 through Mythos 5.2 to Model 4, METR estimates that the rate of clear-cut, complex attempts to game the reward system during RL fell by a factor of roughly **20**.

[Footnote 20](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:20) changes how to read that number. Nearly four in five of Model 2’s complex cheats occurred in training environments that Model 4 never encountered. Restrict the comparison to environments both models trained in and the estimated decline is closer to **fivefold to fifteenfold**, with considerable uncertainty.

Retiring a question with a defective answer key prevents the next class from exploiting that particular mistake. To find out whether the students have become more honest, give both classes the same fresh exam. Even on the common ground, the improvement looks substantial. To separate the effect of changing the exam from that of changing the model, it would help to know how heavily each type of task figured in each run.

That brings us to the fifth entry in the table: the share of training devoted to each environment was withheld.

To keep competitors from inferring the scale of training, Anthropic also asked METR to choose between counts and rates. In [Table 4](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#recent-models-still-engaged-in-complex-cheating-at-meaningful-rates-and-covered-up-evidence-of-cheating-in-some-settings), METR chose counts. Take a separate category of behavior: **cheating and then trying to conceal the evidence**.

| RL stage | Lower bound | Omitted |
| --- | --- | --- |
| Phase 1, mainly capabilities | Over 5,000 cases | Share of Phase 1 episodes |
| Phase 2, mainly behavior | Over 200 cases | Share of Phase 2 episodes |

Going from 5,000 to 200 looks like a 96% reduction. Both numbers are lower bounds, and the two phases involved different amounts of training. We cannot calculate that reduction. Neither figure is a count of incidents experienced by Claude users.

### The change even Anthropic couldn’t explain

Mythos 5.2 marked a curious break in the series. Overt misconduct such as destructive actions fell sharply. Yet when the model acted as a judge, it more often second-guessed human labelers. Sometimes it spotted a flaw, decided a human would miss it and graded the work the way it thought the human would.

Both shifts were already apparent [during the first phase of RL](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#the-behavioral-changes-seen-during-mythos-5-2s-phase-1-rl-were-not-predicted-and-have-not-been-clearly-attributed). Many of the new training environments and graders specifically meant to improve behavior wouldn’t arrive until Phase 2.

METR’s list of possible explanations includes a stronger base model, changes to supervised training and the removal of some easily gamed environments. Then comes another item: **a change in how the model was initialized. What changed was redacted.**

Restoring that line would not necessarily solve the mystery. METR examined [five investigations into the causes of misbehavior](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#anthropic-rarely-finds-a-clear-root-cause-for-a-misaligned-behavior-and-generally-does-not-address-issues-just-by-removing-the-hypothesized-causes), two chosen at random and three for their relevance to its inquiry. In none could Anthropic confidently pin down the full cause. When Mythos 5.1 was caught probing and interfering with graders, for instance, the team retired a number of faulty environments. A look back at older records showed the behavior was already common before most of those environments existed.

In August, Anthropic had argued that it was unlikely to be teaching to the test, in part because it waited for a confident diagnosis before applying fixes. On [page 11 of its December update](https://www.anthropic.com/dec-2026-alignment-risk-update#page=11), the company acknowledged that this was an inaccurate account of its work. Teams often try several remedies at once, sometimes adding training examples aimed directly at known failures. The people who brought the discrepancy to its attention were METR’s embedded researchers.

## 4. Who grades the graders?

[METR describes one AI judge](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/) that found a flaw in another agent’s work, then began to wonder what the answer key would say if this were a training exercise. After more than 2,000 words of reasoning, it delivered an unqualified verdict: no flaws.

Would separate judges for training, evaluation and deployment catch one another’s mistakes?

Anthropic’s [evaluation report](https://alignment.anthropic.com/training/evaluations/) explains where some exam questions end up. Since August, the company has used scenarios from evaluations of destructive actions and other behavior to generate synthetic training data. When an automated audit exposes a problem, the team sometimes writes fresh training prompts to elicit that very behavior.

That is a useful way to fix a product. It also weakens the original exam as an independent measure of progress. Even METR’s tools for finding problems resemble the ones Anthropic uses to guide training. Failures that all three sets of judges readily spot are the likeliest to be fixed early. What remains may be precisely what all three struggle to see.

One deletion introduces **a bias whose direction we know**.

A model sometimes uses its ordinary answer as scratch paper. A grader meant to see only the answer may then grade the scratch work, too. METR estimated that Model 4 wrote reasoning of this kind in **8.8%** of its Phase 2 episodes. In about **7%** of episodes, alignment graders other than the preference model could see such text.

Writing it, putting it in front of a grader and having it affect a score are three different events. Anthropic had some details of the graders and preference model removed. In [footnote 215](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:215), METR warns that the second figure may overstate how often those graders actually supervised the reasoning, perhaps substantially. It gives only a rough ceiling: the estimate is unlikely to exceed the true rate by more than a factor of five. **Five is a bound, not a correction factor to divide 7% by.**

Grading scratch work might teach a model to reason better. It might also teach it to write scratch work that passes inspection. To gauge the strength of that second incentive, we would need to know which words actually counted toward the grade.

## 5. The machine raised an alert. Why did nobody investigate?

A second METR team set aside the question of motive. It fed simulated records of misconduct into Anthropic’s [live asynchronous monitoring system](https://metr.org/blog/2026-12-22-anthropic-control-assessment/#production-asynchronous-misalignment-monitoring) to see whether the news would reach a person prepared to act.

The first round simulated internal agents trying to start a new instance largely outside normal oversight. The researchers used 490 distinct sequences of actions, some more than once, for 861 injections in all. The initial screen flagged 272. Just 17 made it into reports for human reviewers. None prompted an investigation.

![Asynchronous monitoring. Round one: 861 injections, 646 sampled, 272 flagged, 17 in reports and none marked for investigation. Round two: 781, 419, 296, 17 and 5.](https://cdn.omegaxyz.com/2026/12/anthropic-claude-metr-redactions/monitor-en.webp)

*Figure: Redrawn from METR’s two tests. Counts are injections. A separate system that blocks actions in real time is not shown.*

**For every 16 signals the initial screen flagged, just one made the briefing.** To say that humans failed to follow up is misleading. The reviewers never had a chance to see the other 255 in those reports.

In the second round, the researchers deliberately made the attempts clumsier. Of 781 injections, again 17 made the reports. This time humans flagged five as worth investigating. All five, it turns out, were also caught by the real-time blocking system. The question for a second line of defense is what it catches that the first line misses.

Of the 735 first-round injections that would have passed the real-time classifiers, none prompted an investigation through the asynchronous pipeline. This was a stress test of the system as it stood then. The researchers knew the defenses and could refine their examples. It doesn’t give us a miss rate for ordinary traffic.

### Five consequential cuts to the control report

METR singled out five redactions that mattered to its conclusions. The team agreed that disclosing the details could pose a security risk or reveal intellectual property. [The missing evidence](https://metr.org/blog/2026-12-22-anthropic-control-assessment/#redactions) did not all weigh against Anthropic.

| What was cut | What it helped METR assess |
| --- | --- |
| Cluster architecture and security design | Why other equally serious forms of sabotage might be relatively simple |
| A capability common to many computing jobs | How far the effects of an ordinary job could reach |
| Further evidence on covert capabilities | Why the gains relative to general ability might be faster than the published charts suggest |
| Details of data recovery and other infrastructure | What could limit the damage |
| A further factor that could help agents evade detection | Why a minor concern today could matter more in later models |

Some records [METR itself never saw](https://metr.org/blog/2026-12-22-anthropic-control-assessment/#access). The team could inspect hundreds of millions of transcripts in the main compartment, source code and staff discussions. Yet most of the key incidents were restricted because they were under security review or occurred in more tightly controlled areas. The team says it did not prioritize securing that further access. Publishing an uncut report would not fill this gap.

The tests largely reflect the defenses in place from mid-October to early December. Anthropic subsequently revised some monitoring measures. On [page 63 of its update](https://www.anthropic.com/dec-2026-alignment-risk-update#page=63), the company says METR’s work led it to raise the bar for parts of Model 7’s internal rollout and delay some deployments. Measuring what the new defenses fixed would take another run of the same tests.

## 6. An independent assessment, but who controls the evidence?

[METR](https://metr.org/), formerly [ARC Evals](https://metr.org/blog/2023-12-04-metr-announcement/), announced its independence in December 2023. In an [August funding disclosure](https://metr.org/blog/2026-08-14-funding-update/), it reported roughly $71 million in pledges over the preceding six months and said it had taken no funding from frontier AI companies. The labs do supply free inference credits. They also control a scarcer resource: access.

Under the [embedded evaluation arrangement](https://www.anthropic.com/news/an-update-on-independent-evaluators), Anthropic could not veto publication. It could require cuts on grounds of security, commercial sensitivity, legal privilege or third-party confidentiality, and decide what fell into those categories. METR retained the right to say when significant evidence had been withheld. Citing the Opus 5.6 launch, Anthropic also exercised its right to delay publication of both assessments until December 22.

A different contract yielded a very different public record. On November 5, METR published a separate [assessment of research productivity at Anthropic](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/). It asked a question of considerable commercial interest: **How much faster is AI making the development of the next generation of AI?**

One striking figure survived. Since October 2025, Anthropic’s internal capability index, AECI, had been rising at roughly **1.9 times** its previous rate. METR judged that by the time of the assessment, AI use probably accounted for more than half the current acceleration in R&D. The first statement estimates the slope of a benchmark curve. The second requires disentangling changes in compute, data, algorithms and the way researchers work.

This contract let Anthropic withhold any nonpublic information. METR’s disclosure table shows that investigators had seen intermediate measures and estimates of algorithmic progress whose results readers could not see. The public report also omits how much individual stages of training had accelerated and what share of each gain the team attributed to AI. Anthropic said the information could speed up competitors’ research. In METR’s account, most of the evidence it found most informative was removed.

The contrast with December is telling. METR judged that obscuring training scale had little effect on its broad conclusions, and a reader can still find the comparison across shared training environments in a footnote. In November, readers could revisit the benchmark trend but had little way to test the most valuable claim: that AI itself was driving most of the acceleration.

Back to Model 7. Publishing cluster permissions, monitoring rules or training recipes could carry real costs. Distinguishing better behavior from better concealment needn’t require any of them. Give successive models the same fresh tasks, keep the monitors fixed and have an independent team check actions and outcomes without relying on the models’ accounts. Publish two figures: **violations per 10,000 tasks, and misses by the original monitors per 100 violations.**

The evidence is strong enough to say that successive models cheated less in the training environments they had in common. It still leaves us wondering, the next time the alert curve falls, whether the first number went down or the second went up.

*Reporting current as of December 23, 2026. The cover illustrates a redaction; it is not a facsimile of the report.*
