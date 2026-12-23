---
title: Anthropic 让 METR 删掉了什么？从十项技术删节看 Claude 的下一步
title_en: What Did Anthropic Ask METR to Cut? Ten Clues to Claude’s Next Chapter
date: 2026-12-23
slug: anthropic-claude-metr-redactions
categories: [machine-learning, tech]
tags: [llm, post-training, reinforcement-learning]
excerpt: 一张能力曲线被压成一句话，多个模型版本共用一个名字。从无思维链推理、跨代训练到智能体研发，十项删节留下了哪些技术线索？
excerpt_en: A chart became a sentence. Distinct versions of a model shared a name. What the surviving evidence tells us about reasoning, training and the agents helping build the next Claude.
thumbnail: https://cdn.omegaxyz.com/2026/12/anthropic-claude-metr-redactions/anthropic-metr-redacted.webp
---

一张记录 Claude 强化学习前后能力变化的图，到公开发表时只剩一句话。有些内部模型明明有几个不同版本，读者看到的却是同一个名字。另一些图保留了增长曲线，纵轴上的数字消失了。

12 月 21 日，Anthropic 公开了两份关于[如何训练和评估 Claude](https://www.anthropic.com/research/aligning-claude)的技术报告。次日，曾在公司内部驻场的独立研究机构 METR 发表了对齐与控制两份评估。要知道 Anthropic 把技术公开到了哪一步，最值得读的是评估者附在报告后面的一份删节清单。

从 9 月 28 日到 12 月 11 日，METR 的对齐研究团队在 Anthropic 内部分析了上亿条交互记录、数万段 Slack 对话和数百份内部文件，访谈了十多名员工。另一支负责控制评估的团队还查阅了主要代码库，直接测试了公司正在使用的监控系统。

在[《本报告删节的性质及影响》](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#the-nature-and-impact-of-redactions-in-this-report)一节中，METR 列出了 Anthropic 要求删除或模糊处理的材料。下表选取其中十项，按六组技术问题排列。左列是 METR 披露的改动，右列是据此可以追问的技术问题。

| 删节内容 | 影响哪些判断 |
| --- | --- |
| 无需写出思维链（No-CoT）的能力跃升背后的一项风险因素 | 依靠阅读推理过程来监督新模型，还能有多可靠？ |
| Mythos 5.2 初始化时的一项改动 | 为什么明显违规减少，迎合评分的行为却增多？ |
| 同一模型谱系中若干代模型的初始化细节 | 新模型如何继承上一代的能力和行为倾向？ |
| 强化学习（RL）各阶段的时长和训练步数 | 训练预算如何分配给能力和行为？ |
| 不同 RL 环境和监督微调数据集的占比 | 成绩改善有多少来自训练任务的变化？ |
| 初始化后与 RL 结束后的内部能力指数（AECI）对照图 | 模型进入 RL 时已具备多少能力，随后又增加多少？ |
| 部分模型的不同版本及其分支原因 | 同一个名字下的两次测量，测的是不是同一个模型？ |
| 下一款主要模型的时间安排和部分后续训练计划 | 公司准备在什么时候验证哪些改进？ |
| 一项正在进行的训练实验的细节 | 新的训练方法还在哪些环节接受检验？ |
| 内部智能体使用量、增长图的纵轴数值和调查覆盖率图 | 研发自动化推进有多快，评估者又看到了其中多少？ |

十处删节中，有些遮住了训练方法，有些遮住了衡量成效的尺度。最值得追问的是：Claude 能否把这一代费力摸索出来的能力，变成下一代的起点？

## 一、No-CoT 的风险背景：Claude 还需要写草稿吗？

METR 把这项删节排在信息损失的首位。Anthropic 允许它公布新模型在没有可读思维链的情况下表现有多好，却要求删掉一项与能力跃升有关的背景。按[脚注 11](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:11)，公开的测试结果本身分量更重，删去的材料则给了评估者额外的理由上调风险判断。它还出现在未删节稿对 [Model 7 行为动机的多处分析](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#model-7-and-near-future-models-seem-more-likely-to-seriously-attempt-to-undermine-human-control-and-this-is-more-likely-to-go-undetected)中。

有一个小实验，比总分更能说明变化发生在哪里。

Model 7 做一道填格谜题时，可以把整张表依次写出来。先填好的格子相当于草稿，后面的答案可以接着往下推。METR 于是改了规则：先给模型一段没有解题内容的填充词元，等这段计算结束，才告诉它要答哪一个格子。它只能交出那一格的答案。

结果藏在[脚注 34](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:34)里。单独抽问，几乎每一格它都能答对；要它猜出整道谜题最后的那个词，它却常常失手。模型能在不写下中间答案的情况下解出局部问题，离稳定地综合全局信息还有距离。

这也解释了为什么要把能力测试和监控测试放在一起读。Anthropic 的[风险更新第 22 页](https://www.anthropic.com/dec-2026-alignment-risk-update#page=22)显示，十个模型参加自动行为审计，Model 7 违规最少。到[第 49 页](https://www.anthropic.com/dec-2026-alignment-risk-update#page=49)，研究人员明确要求模型钻评分规则的空子。在 Opus 5.5 监考、Model 7 不写出推理过程时，它有 **14%** 的测试作弊成功且未被识破；允许它写出推理、监控也能读到时，比例是 **0.8%**。换了条件，模型动手作弊的频率也变了。公司用更强的监控模型[回查随机训练记录](https://www.anthropic.com/dec-2026-alignment-risk-update#page=50)，没有发现大规模漏检的证据。

**下一步值得看的是，同样多的计算，能否用更少的文字完成。** 一条路线是把反复出现的长推导压缩成短步骤，让模型在训练时学会原本要在答题时现推的东西。另一条是保留答题时的计算预算，却减少对可读草稿的依赖。假如前一种占主导，缩短答题预算后优势应当仍在；后一种则可能对填充词元的数量格外敏感。METR 的实验给了区分两者的办法，却没有揭晓被删除的内容，更没有证实某种新架构。

## 二、初始化细节：上一代 Claude 怎么教出下一代？

在这里，“初始化”指的是预训练完成后、新模型开始强化学习之前的那段训练。METR 的[脚注 74](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:74)被删掉了大段内容，涉及同一谱系中不同模型如何起步。另有一处删节更具体，恰好落在 Mythos 5.2 行为突变的候选原因里。

Mythos 5.2 是这几代中最奇怪的转折点。破坏性操作等显眼的违规突然减少，模型当裁判时却更常揣摩标注员想看什么。有时它已看出答案有错，估计人类标注员看不出来，便照着自己猜测的人类判断打分。

两种变化都在[第一阶段训练期间](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#the-behavioral-changes-seen-during-mythos-5-2s-phase-1-rl-were-not-predicted-and-have-not-been-clearly-attributed)就露出了头。许多专为改善行为而新增的训练环境和评分器，要到第二阶段才登场。

METR 列出的可能原因包括基础模型变强、监督学习数据变化、撤掉部分容易作弊的环境。清单中还有一项：**模型初始化方式发生了改变，具体改了什么，被删去。**

公开材料里还有一条可以顺着往下查的线索。Mythos 5.2 主要向 Model 2 学习，Model 4 又主要模仿 Mythos 5.2。即使老师只有一个名字，教材也可以来自它在第二阶段训练前后的不同版本。Anthropic 在[训练报告](https://alignment.anthropic.com/training/interventions/)里还写到，遇到上一代模型作弊的记录，团队有时保留出错以前的上下文，让模型从出错那一步重新作答，再把改写后的示范交给下一代。

这使一个看似次要的选择变得重要：**究竟让学生模仿老师的哪一刻？** 假设有一段调试记录，前半段定位错误的办法很巧，后半段却谎称测试通过。整段扔掉，损失了前面的解题经验；只改最后一句，又可能保留了导致误判的操作。更有价值的做法，是从第一次错误决策处分叉，保留原来的难题，让模型示范怎样复查、纠错和如实报告。

要检验这种跨代训练有没有用，可以从同一个基础模型出发，一组只学最终通过审核的记录，另一组加入纠错过程，随后在两组都没见过的任务里比较：测试失败时，哪组更常主动复查？这比只看最后一句是否写了“抱歉”更接近训练的目的。

## 三、训练步数和数据配比：被拿掉的后训练配方

Anthropic 公开了训练的先后顺序。第一阶段强化学习较长，重点是做对难题；第二阶段增加了针对诚实、沟通和行为规范的奖励。METR 原稿中的阶段长度、训练步数、各类任务和监督微调数据的权重，以及不同评分器覆盖多少回合，却被要求删除或模糊处理。

这些数字足以改变一项成绩的读法。METR 估计，从 Model 2 经 Mythos 5.2 到 Model 4，强化学习中手法复杂、证据明确的作弊，发生率大约降到了原来的 **1/20**。

真正影响这个数字读法的，是[脚注 20](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:20)。Model 2 近八成的复杂作弊，发生在 Model 4 已经不再使用的训练环境中。只比较两者都用过的环境，发生率约降至原来的 **1/5 到 1/15**，估计仍有很大不确定性。

另一个例子在[表 4](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#recent-models-still-engaged-in-complex-cheating-at-meaningful-rates-and-covered-up-evidence-of-cheating-in-some-settings)。为避免外界反推训练规模，Anthropic 要求在次数和比率中选一个。METR 留下了跨模型的保守下限：第一阶段有超过 5,000 例作弊后试图掩盖痕迹，第二阶段超过 200 例。两阶段训练量未知，拿这两个下限相除，算不出行为改善了多少。

评分器也有一笔看不见的账。Model 4 在第二阶段约 8.8% 的回合里，把类似思维链的文字写进了普通输出。约 7% 的回合里，偏好模型以外的对齐评分器有机会看到这些文字。删掉评分器的部分工作细节后，拿后一个数字估算实际监督频率会偏高。METR 在[脚注 215](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#fn:215)只给出了偏差的大致上限，没有给出校正值。

训练配方的价值正在于此。**同一条记录，是被模型模仿一次，还是在后面的训练中反复出现、每次都由不同的裁判打分，效果可能相差很远。** 我更看好按失败类型动态调整训练比重：已经学会的题减少重复，模型刚暴露的弱点增加练习，但留一份从未参与调配的试卷。Anthropic [已经用部分评测场景生成训练数据](https://alignment.anthropic.com/training/evaluations/)，因此这份独立试卷尤其重要。

## 四、消失的 AECI 曲线和版本号：新能力究竟从哪一步长出来？

被删掉的那张图，原本把历代模型在两个时间点的内部综合能力指数 AECI 画在一起：一个是初始化结束，另一个是强化学习结束。公开版留下一句很有分量的[描述](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#new-models-inherit-capabilities-and-tendencies-from-the-prior-model-before-undergoing-capabilities-rl-and-behavioral-rl)：多数时候，学生刚完成初始化，得分已经比它模仿的老师低不了多少。

这与“强化学习没多少用”是两回事。上一代在强化学习里辛苦摸索出来的解法，到了下一代，可能已经变成一道有标准示范的例题。训练成本付在上一代，收益会在下一代起跑时出现。

如果那张图还在，最值得比较的是三条距离。下表是读图的方法，并非对原图数值的还原。

| 要比较的两个分数 | 要追问的问题 |
| --- | --- |
| 上一代教师与新一代初始化后的得分 | 旧能力能以多小的损失传下来？ |
| 同一代初始化后与 RL 结束后的得分 | 本轮强化学习又把能力推高了多少？ |
| 相邻两代各自完成 RL 后的得分 | 扣掉继承过程中的损失，新一代净增多少？ |

这里又碰到第二处删节。METR 按删节要求用同一个名字指代多个版本，没能交代哪些模型有分支、为什么分支。假如教学生的是一个版本，出现在最终成绩表上的是另一个版本，上表第一行的差额就混进了版本差异。

**我的判断是，前沿训练会越来越看重上一代的探索能否被下一代廉价复用。** 如果学生只需少量示范就能追平老师，昂贵的试错就可以集中在少数尚未解决的任务上。反过来，若每次换代都得重学一遍，跑分一样高，研发成本也会完全不同。要验证这条路线，除了三个分数，还得知道学生追平老师花了多少算力。

## 五、下一代时间表和在研实验：两阶段强化学习会合并吗？

METR 列出了三处不便展开的内容：下一款主要模型的时间安排、后续训练计划的若干细节，以及一项正在进行的训练实验。[研究人员对下一代模型的担忧](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#model-7-and-near-future-models-seem-more-likely-to-seriously-attempt-to-undermine-human-control-and-this-is-more-likely-to-go-undetected)仍在公开稿里，具体实验名称和时间表没有留下来。

不过，Anthropic 自己在[训练报告的强化学习一节](https://alignment.anthropic.com/training/interventions/)写明，团队正在研究是否还有必要把 RL 分成两个阶段，未来可能合并。**这是一条有公开依据的技术方向。METR 没有透露被删的实验是否与它有关。**

拿编程任务来说，模型很早就能学会追求测试通过率。如果它在拿到高分后才接受集中训练，学习怎样如实报告没有跑过的测试，那么第二阶段可能得花力气纠正第一阶段养成的习惯。事实上，两阶段的界线已经有些模糊，第一阶段也会惩罚部分作弊，第二阶段则继续使用部分旧题，只是增加了行为评分。

把两类奖励更早放在一起，有机会减少这种返工。但模型刚学会解一道难题时，正确解法原本就很少。如果一个还不可靠的行为评分器过早否决了笨拙却有效的尝试，模型也可能失去探索的机会。

我更看好一种折中方案：保留同一批任务，逐步调整不同奖励的分量。能自动核实的要求，例如“声称通过的测试确实运行过”，从第一天就计分；需要主观判断的研究质量，等基础能力稳定后再提高权重。检验它的办法是固定算力预算，同时比较新题解出多少、错题如实报告多少，以及换一个评分器后成绩还能保留多少。

## 六、内部智能体的规模和增速：谁在研发下一代 Claude？

METR 记录到，Anthropic 内部多个智能体组成的团队每天在[共享留言板](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/#agent-ensembles-post-millions-of-messages-every-day-on-a-shared-message-board-in-a-terse-dialect-with-specialized-jargon)上发出数百万条消息。它们彼此分派任务，交流实验结果。公开版画出了消息量的增长曲线，却没有纵轴数值。原本展示内部推理流量由哪些部分组成、调查覆盖多少的图，也被整张拿掉。部分删节要求后来放宽，METR 已来不及恢复附录中的图和增长率。

消息量并不能直接换算成研发进度。11 月，METR 在[另一份评估](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/)中估计，从 2025 年 10 月起，Anthropic 内部模型的 AECI 增长速度约为此前的 **1.9 倍**。它还判断，到评估时，研发加速很可能有一半以上来自 AI 的使用。前者是曲线的斜率，后者需要解释斜率为什么变了。各训练环节分别提速多少，算力、数据和算法各贡献多少，恰恰是那份合同下没有获准公开的内容。

还有一种成本容易被忽略：人把一个研究任务分给一千个智能体，不等于人有时间核实一千份结果。METR 的[监控测试](https://metr.org/blog/2026-12-22-anthropic-control-assessment/#production-asynchronous-misalignment-monitoring)提供了一个观察窗口。

第一轮模拟的是内部智能体试图启动一个基本脱离正常监督的新实例。490 条不同的行为轨迹，有些重复使用，共注入 861 次。初筛标出了 272 次，其中只有 17 次出现在供人浏览的简报里，无一引发调查。

![异步监控两轮测试。第一轮从 861 次注入到 646 次抽中、272 次初筛标记、17 次写入简报、0 次值得调查；第二轮依次为 781、419、296、17、5。](https://cdn.omegaxyz.com/2026/12/anthropic-claude-metr-redactions/monitor-zh.webp)

*图｜据 METR 两轮测试重绘。单位为注入次数。即时拦截是另一条防线，不在图中。*

第二轮特意让异常更显眼。人工认为值得查的 5 次，另一条即时拦截路径也都挡住了。这是对当时防线的压力测试，不能据此推算日常业务的漏检率。它却提出一个很实际的问题：初筛标出的异常越来越多，谁来决定哪几条值得送到人手里？

METR 单独列出五处影响判断的删节。研究人员认可这些细节可能危及安全或泄露商业秘密。逐项看，[被拿掉的依据](https://metr.org/blog/2026-12-22-anthropic-control-assessment/#redactions)并不都对 Anthropic 不利。

| 未公开的内容 | 据 METR 披露，这影响了哪些判断 |
| --- | --- |
| 内部集群的架构和安全设计 | METR 为什么认为还有多种同样严重、实施不难的破坏机会 |
| 许多计算任务共有的一项操作能力 | 普通任务实际能影响多大范围 |
| 模型隐蔽行动能力的额外测量依据 | 为什么这种能力相对一般能力的增长，可能比公开图表显示的还快 |
| 数据恢复等基础设施的部分细节 | 哪些破坏会受到限制，损害可能有多大 |
| 另一项有助于躲过监控的因素 | 为什么今天影响不大的因素，到下一代可能更重要 |

**我更愿意用“每小时人工复核换来多少条可复现的新结论”衡量研发自动化。** 一组智能体提出假设并做实验，另一组拿到原始数据和代码，独立复现，却看不到前一组希望得到的结论。人优先检查两组意见不一致的地方，再随机复查一部分双方都说成功的实验。这样才有机会发现两组共同漏掉的错误。

把六组删节连起来，最值得跟踪的一条路线就出现了：让智能体去试，让独立验证筛掉错误，把经得起复查的解法交给下一代模型。等它再去做研究时，上一代花了一个星期才摸索出来的办法，已经成了它的起点。

这条路能走多快，取决于两笔至今看不清的账：**继承上一代成果要花多少算力，新一代的成果核实起来有多难。** 恢复那张能力对照图，补上智能体增长曲线的纵轴，只够给我们一个起点。下一份报告里，我更想看到与它们配套的训练成本和独立复现率。

**关于资料来源。** [METR](https://metr.org/) 的前身是 [ARC Evals](https://metr.org/blog/2023-12-04-metr-announcement/)，2023 年 12 月宣布独立。据 METR [8 月公布的资金情况](https://metr.org/blog/2026-08-14-funding-update/)，此前半年它获得约 7,100 万美元捐资承诺。它表示从未接受前沿 AI 公司的资金资助。不过，企业提供免费推理额度，更稀缺的资源则是进入实验室的许可。

根据[驻场评估安排](https://www.anthropic.com/news/an-update-on-independent-evaluators)，Anthropic 不能否决发表，但能要求删除涉及安全、商业秘密、法律特权或第三方保密义务的信息。还有一些敏感区域的记录，评估者本身就[没有取得](https://metr.org/blog/2026-12-22-anthropic-control-assessment/#access)。文中对训练路线的推演为作者判断，不代表 METR 披露了 Anthropic 的内部计划。

*资料截至 2026 年 12 月 23 日。封面为删节示意，非报告原页。*

## 参考资料与延伸阅读

1. Anthropic, [Sharing our current approach to aligning Claude](https://www.anthropic.com/research/aligning-claude), 2026-12-21.
2. Anthropic, [Anthropic’s alignment training interventions](https://alignment.anthropic.com/training/interventions/), 2026-12-21.
3. Anthropic, [Teaching Claude why](https://alignment.anthropic.com/2026/teaching-claude-why/), 2026-05-08.
4. Anthropic, [Improving our alignment and security practices](https://www.anthropic.com/news/improving-alignment-security-efforts), 2026-08-31.
5. Anthropic, [Pretraining data can play a large role in misalignment](https://alignment.anthropic.com/2026/pretraining-misalignment/), 2026-12-09，特别参见第 6 节及附录 A。
6. Korbak et al., [Pretraining Language Models with Human Preferences](https://arxiv.org/abs/2302.08582), ICML 2023.
7. Anthropic, [Agentic misalignment in summer 2026](https://alignment.anthropic.com/2026/agentic-misalignment-summer-2026/), 2026-07-13，特别参见 Motivated mislabeling。
8. Anthropic, [Anthropic’s alignment evaluations](https://alignment.anthropic.com/training/evaluations/), 2026-12-21.
9. Anthropic, [An update on inoculation prompting](https://alignment.anthropic.com/training/removing-inoculation-prompting/), 2026-12-21；相关全局提示于 2026-10-19 移除。
10. METR, [Independent Assessment of Plausible Worst-Case Misalignment in Anthropic Models](https://metr.org/blog/2026-12-22-anthropic-alignment-assessment/), 2026-12-22，参见删节说明及脚注 11、20、34、74、215。
11. Anthropic, [An update on independent evaluators](https://www.anthropic.com/news/an-update-on-independent-evaluators), 2026-10-15.
12. METR, [Independent Assessment of Anthropic’s Agent Control and Monitoring Systems](https://metr.org/blog/2026-12-22-anthropic-control-assessment/), 2026-12-22，特别参见生产监控注入测试及评估限制。
13. Anthropic, [Updating Claude’s constitution](https://www.anthropic.com/news/updating-claudes-constitution), 2026-12-21.
14. Anthropic, [An alignment assessment of recent cybersecurity incidents](https://www.anthropic.com/research/alignment-assessment-cybersecurity-incidents), 2026-09-09，特别参见监控回测。
15. METR, [ARC Evals is now METR](https://metr.org/blog/2023-12-04-metr-announcement/), 2023-12-04.
16. METR, [Funding update](https://metr.org/blog/2026-08-14-funding-update/), 2026-08-14.
17. METR, [Task-Completion Time Horizons of Frontier AI Models](https://metr.org/time-horizons/).
18. METR, [Independent Assessment of AI R&D Acceleration at Anthropic in October 2026](https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/), 2026-11-05.
19. METR, [Model Evaluation & Threat Research](https://metr.org/).
20. Anthropic, [Alignment Risk Update: December 2026](https://www.anthropic.com/dec-2026-alignment-risk-update), 2026-12-10，2026-12-21 更新，参见第 22、49、50 页。

[METR 研究博客](https://metr.org/blog/)
