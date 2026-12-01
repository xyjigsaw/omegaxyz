Try entering “machine learning interpretability” in [IdeaLens](https://idea.acemap.cn/). The conversation stays on the left. On the right, you can follow a concept across a graph, read an abstract, or compare an operation in one paper with an operation in another. You need not decide what the report will say before you know which sources are worth keeping.

Figures 1, 2 and 4 follow one interpretability session documented in the [IdeaLens technical report](https://cdn.omegaxyz.com/idealens/releases/2026-08/idealens-technical-report-2026-08.pdf). Figure 3 comes from a public example you can open and inspect yourself. Each view is useful for a different decision.

## Where should I start reading?

The researcher in the report starts with *machine learning interpretability*. The Graph view places broad concepts such as “black box” alongside named methods such as LIME. A good first move is to pick a familiar node and one unfamiliar neighbour. Switch to Table to see how central a node is, how strongly concepts are connected and in which years. Switch to Papers when the question changes from “Why read these together?” to “What did the authors actually find?” An edge can suggest a reading order; a paper gives you something to cite.

[![The interpretability dialogue on the left and a network of methods and concepts in IdeaLens on the right](https://cdn.omegaxyz.com/2026/12/idealens-field-guide/concept-graph.webp)](https://cdn.omegaxyz.com/2026/12/idealens-field-guide/concept-graph.webp)

*Figure 1. The interpretability session in Graph. The researcher can switch between the original and updated graph. Select any screenshot to open it at full size.*

For a reading-group talk, Tree and Mindmap serve different purposes. Tree arranges the graph into an expandable hierarchy. Mindmap draws themes from a subset of the retrieved papers, a useful starting point for a talk outline. Follow Dataset for candidate experimental resources, Scholar for authors and representative papers, or Community for publication years, institutions and countries. Those counts describe the retrieved collection, not the field as a whole.

## Can a pair of concepts lead to a testable question?

One pair in the saved session is **LIME × deep learning**. In the report's Prediction view, a heuristic ranks pairs not already joined on the graph. Choosing a pair and asking the follow-up question opens New Idea: a proposed investigation, dataset suggestions and the model's own assessment. A missing edge is not a gap in the literature, and a high self-rating does not establish novelty.

[![The New Idea view for LIME and deep learning, with a proposal, suggested resources and a self-assessment radar chart](https://cdn.omegaxyz.com/2026/12/idealens-field-guide/idea-workspace.webp)](https://cdn.omegaxyz.com/2026/12/idealens-field-guide/idea-workspace.webp)

*Figure 2. The selected pair sits above the proposal. The dataset cards offer leads for an experiment; the radar chart reports a self-assessment, not an experimental result.*

Here is a follow-up to try: “Keep the image and classifier fixed. If I change only the random seed for LIME's perturbation samples, how many of its five top-ranked image regions stay the same?” Now there is a control, a variable and an outcome to compare. Research Questions lets you inspect the abstract passages behind a question and look for papers that support, challenge or already answer it. The random-seed test is a suggested design, not a result obtained in the pictured session.

## Do two papers really use the same mechanism?

Open the public [Dropout and DropEdge comparison](https://idea.acemap.cn/#/analogy-examples?case=dropout_dropedge). Selecting a highlighted node or edge reveals the passage behind the match. Both methods introduce random deletion during training. What they delete differs: Dropout removes neural-network units and their connections; DropEdge removes edges from the input graph. The example matches the deletion step. It leaves the resulting structures unmatched and makes no claim that the methods have the same effect.

[![Side-by-side operation graphs for Dropout and DropEdge with the training-time deletion step highlighted and the outputs left unmatched](https://cdn.omegaxyz.com/2026/12/idealens-field-guide/dropout-dropedge.webp)](https://cdn.omegaxyz.com/2026/12/idealens-field-guide/dropout-dropedge.webp)

*Figure 3. The public example viewer highlights the supported operation on each side. The grey third nodes are deliberately not matched.*

For a counterexample, open [dual-branch fusion](https://idea.acemap.cn/#/analogy-examples?case=dual_branch_fusion). One paper separates temporal and spectral features of EEG signals; the other uses global and local image branches. Both describe complementary features. In this comparison, the abstracts did not substantiate a matching sequence of operations. Reading the accepted and rejected comparisons together explains more than a single similarity score could.

## What can I hand to a collaborator?

Before drafting, IdeaLens freezes a snapshot of the session. A paper can become a reference; a dataset is a resource to investigate; centrality is an observation about the current graph; a proposed connection belongs among the open questions. The system plans sections, drafts them and checks citation markers against the frozen bibliography. If you find another paper tomorrow, the workspace flags the changed sources rather than silently attaching it to yesterday's draft.

[![A PDF preview of the interpretability review with a source-change notice above the document and controls for editing and export](https://cdn.omegaxyz.com/2026/12/idealens-field-guide/report-snapshot.webp)](https://cdn.omegaxyz.com/2026/12/idealens-field-guide/report-snapshot.webp)

*Figure 4. The source-change notice above the preview gives the researcher a choice: keep this version, revise an individual section, or regenerate from the new material before exporting a PDF.*

If you already have a manuscript, **Draft Lab** works in the opposite direction. Start with a PDF, Markdown or plain-text draft and interrogate its claims. Before a lab meeting, for example, ask: “Which paragraph makes a claim about generalization but gives results for only one dataset?” The PDF view turns an investigation into a draft; Draft Lab makes an existing draft the starting point.

[Open IdeaLens](https://idea.acemap.cn/) · [Watch the narrated walkthrough](https://cdn.omegaxyz.com/idealens/releases/2026-08/idealens-overview-en-1080p.mp4) · [Read the technical report (PDF)](https://cdn.omegaxyz.com/idealens/releases/2026-08/idealens-technical-report-2026-08.pdf). For the project's origins, see the [earlier DeepReport article](/en/2026/05/29/deepreport-ai-assisted-idea-generation/).
