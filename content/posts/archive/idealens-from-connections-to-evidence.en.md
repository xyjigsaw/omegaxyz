Randomize the trained weights of an image classifier, then give it the same photograph. If the heat map explaining its prediction still traces a crisp outline of the object, what is it explaining: something the model learned, or edges that were in the photograph all along?

It sounds like a good experiment. Before writing it up as a proposal, though, it pays to read a paper from 2018. In [*Sanity Checks for Saliency Maps*](https://arxiv.org/abs/1810.03292), Adebayo and colleagues tested this very intuition. Some saliency methods still produced plausible-looking explanations despite changes to the model or the data. Finding that paper does not end the investigation. It changes the question worth asking.

[DeepReport](/en/2026/05/29/deepreport-ai-assisted-idea-generation/) searched a network of concepts that appear together in the scientific literature for connections that might emerge next. A language model then turned a candidate connection into a research idea. [IdeaLens](https://idea.acemap.cn/) takes up the next part of the job: once you have a lead, how do you tell which part is already in the literature and which part is worth an experiment?

![Cover of the IdeaLens project walkthrough](https://cdn.omegaxyz.com/idealens/releases/2026-08/idealens-overview-en-poster.jpg)

## Follow a connection back to a paper

The conversation, concept graph and paper list in IdeaLens belong to the same research session. Start with model interpretability and the graph can help you choose two concepts to investigate together. Switch to the papers view and you have titles and abstracts to read. The distinction matters: an edge can suggest why two papers belong on the same reading list, but it cannot tell you what either experiment established.

The research-questions view separates what the abstracts support, what remains open and what test could distinguish competing explanations. A proposed question needs a passage from an abstract to ground it. In the saliency example, that changes “Does randomization matter?” into something more useful: “Does this newer explanation method fail the same test, and what measurement would reveal the difference on the same model and inputs?” That is a possible follow-up to the paper, not an experiment IdeaLens claims to have run.

## Looking alike is not working alike

A saliency map and an edge detector may both outline an object. Only one of them purports to explain a classifier's decision. Putting the images side by side is a reason to investigate the resemblance, not evidence that the two methods work the same way.

IdeaLens lets a researcher compare two papers in a session at the level of their mechanisms. Which operation in one method corresponds to which operation in the other? What passage in each abstract supports the match? Under what change in conditions would it break down? If the abstracts describe similar results but say little about the operations that produced them, “insufficient evidence” is a useful outcome. It tells you exactly what to look for in the methods sections before borrowing the idea.

## Fix the evidence before drafting the report

A reading list keeps growing; a report has to be written at a particular moment. Before drafting, IdeaLens takes a snapshot of the session, keeping the selected literature distinct from observations about the graph and hypotheses that still need testing. Citation markers in the draft are checked against the bibliography in that snapshot. A paper found tomorrow does not silently become a source for a paragraph written today. The researcher can revise individual sections and export the report to PDF through the browser.

Exporting a report is different from bringing in your own manuscript. Draft Lab starts from a PDF, Markdown or plain-text draft and turns the questions back on the author's argument: Is the research question clear? What does the method actually test? Which claim goes further than the evidence? Matching a citation to a bibliography entry settles where to look, not whether the paper supports the sentence. That last check still calls for reading the source.

Visit the [IdeaLens workspace](https://idea.acemap.cn/) or watch the [narrated overview](https://cdn.omegaxyz.com/idealens/releases/2026-08/idealens-overview-en-1080p.mp4). The [IdeaLens technical report (PDF)](https://cdn.omegaxyz.com/idealens/releases/2026-08/idealens-technical-report-2026-08.pdf) describes the evidence snapshot and the pipeline that turns it into a report.
