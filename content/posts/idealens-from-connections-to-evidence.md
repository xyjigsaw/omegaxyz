---
title: IdeaLens：DeepReport 找到连接之后，怎样判断它值不值得研究？
title_en: IdeaLens: After DeepReport Finds a Connection, Is It Worth Investigating?
date: 2026-12-01
slug: idealens-from-connections-to-evidence
categories: [machine-learning, knowledge-graph]
tags: [deepreport, idea-generation, academic-big-data, llm]
excerpt: 知识图谱可以把两个概念连起来，但这条线还不是研究问题。IdeaLens 把论文原句、待检验的假设和写作时采用的证据放回同一条研究路径。
excerpt_en: A link on a knowledge graph is a lead, not a research question. IdeaLens connects that lead to paper abstracts, a test that could prove it wrong, and a record of the evidence used to write it up.
thumbnail: https://cdn.omegaxyz.com/idealens/releases/2026-08/idealens-overview-en-poster.jpg
---

把图像分类模型训练好的权重随机化，再给它看同一张照片。如果用来解释预测的热力图仍然勾勒出清晰的物体轮廓，它解释的究竟是模型学到了什么，还是照片本来就有哪些边缘？

这听起来像个值得做的实验。但如果打算把它写成开题报告，最好先读一篇 2018 年的论文。Adebayo 等人在 [《Sanity Checks for Saliency Maps》](https://arxiv.org/abs/1810.03292) 中就检验过这件事：一些显著性方法即使在模型或数据发生变化后，仍能给出看似合理的解释图。一篇有用的旧论文，足以让一个“新点子”换个问法。

[DeepReport](/zh/2026/05/29/deepreport-ai-assisted-idea-generation/) 从学术文献的概念共现网络出发，寻找可能出现的连接，再用语言模型把连接表述成研究设想。它的延伸项目 [IdeaLens](https://idea.acemap.cn/) 把工作往后推进了一步：有了线索，研究者怎样查明哪些部分已经有人做过，哪些部分才值得动手？

![IdeaLens 项目演示视频封面](https://cdn.omegaxyz.com/idealens/releases/2026-08/idealens-overview-en-poster.jpg)

## 一条线索，要能走回论文

在 IdeaLens 里，围绕一个主题展开的对话、概念图和论文列表属于同一次研究会话。图谱适合用来找路：沿着“模型可解释性”可以挑出值得细读的概念；切到论文视图，看到的则是具体题名和摘要。两种视图回答不同的问题：图上的连线能解释为什么把两篇论文放在一起读，却不能替作者说明实验得出了什么结论。

要把线索写成研究问题，工作区会把已知证据、尚未解决之处，以及能区分不同解释的检验分开，并要求问题能对应到摘要中的原句。回到热力图的例子，读过那篇论文后，与其再问“随机化有影响吗”，不如先问：“某种新的解释方法是否也会失效？在相同模型和输入上，用什么指标才能看出差别？”这是沿已有结果往前走的一种问法，不是 IdeaLens 已经做出的实验。

## 两张图很像，不等于机制相同

显著性图与边缘检测图可能都描出物体轮廓，但边缘检测不必知道分类器学到了什么。若要进一步主张两种方法的工作机制相同，光把两幅图并排放置是不够的。

IdeaLens 的机制类比工具可以比较会话里的两篇论文。它把宽泛的“相似”拆成更具体的判断：两边的哪一步操作可以对应？各自摘要中的哪句话支持这个对应？如果换掉一个前提，两种方法会不会就此分道扬镳？当摘要只描述了相似的结果，却没交代产生结果的操作时，比较可以停在“证据不足”。对准备设计实验的人，这个空白反而有用：它指明了下一步该去翻哪一节方法，而不是又给出一个相似度分数。

## 写报告时，先定下用的是哪一批证据

文献还在增加，报告却总要在某个时刻落笔。IdeaLens 的做法是在起草前保存一份会话快照：当时采用的论文、图谱中的观察和仍待检验的设想分别记录。生成报告时，引用标记要能对应到这份快照里的参考文献。此后即使继续探索，新加入的论文也不会悄悄变成旧稿的引文。研究者可以修改具体章节，再通过浏览器导出 PDF。

导出报告和审阅自己的稿件是两个不同的入口。已经有初稿的人可以从 Draft Lab 选入 PDF、Markdown 或纯文本，把分析起点换成自己的主张：问题是否清楚，方法究竟检验了什么，还有哪句话说得比证据更远。引文能在书目中找到，只说明引用有出处；原论文是否真支持那句话，仍要回到原文判断。

可以从 [IdeaLens 工作区](https://idea.acemap.cn/) 开始，也可以先看[英文演示视频](https://cdn.omegaxyz.com/idealens/releases/2026-08/idealens-overview-en-1080p.mp4)。想了解证据快照和报告如何生成，可读 [IdeaLens 技术报告（PDF）](https://cdn.omegaxyz.com/idealens/releases/2026-08/idealens-technical-report-2026-08.pdf)。
