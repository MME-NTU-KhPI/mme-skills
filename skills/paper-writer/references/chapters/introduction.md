# Introduction

Read `common.md` first. This brief serves the pair `paper-introduction-writer` and `paper-introduction-reviewer`.

## 1. What it is for, and where it stands

The Introduction leads a reader from the importance of the object to the need that this paper meets. All 12 reference papers have one. In 9 of them it also holds the review of the literature; the template and three papers keep the review in a chapter of its own. The paper brief says which form this paper has. When the review stands inside the Introduction (Visnyk, most journals), its paragraphs follow `chapters/literature-review.md` and are written by the literature pair; this brief then covers the paragraphs before and after them.

## 2. What the writer needs and returns

Needs, from the paper brief: the venue and the form of the review; the aim and the tasks, so that the need matches them; the glossary; the facts of the application (the studies that need the model, with their sources); the predicted quantity and its use. Returns the chapter as `common.md`, section 12, says.

## 3. The moves

1. **The importance of the object, or a field trend.** "Fiber-reinforced composites are among the most important modern structural materials" (P37 p. 1); "Machine learning is getting deeper into various industries" (HAIT p. 1).
2. **The problem**, after "However,": the computation that such studies need, and what it costs.
3. **The gap in one sentence.** "Nevertheless, spatial microstructural characteristics such as inter-fiber distances, local fiber density, and the degree of non-uniform fiber distribution remain insufficiently investigated." (P37 p. 3) Other gap forms: "Despite substantial progress, most existing studies focus on predicting individual material properties or local stress fields." (P9 p. 2); "remains under-explored, particularly concerning the role of slip system activation" (LNCS p. 2).
4. **The need.** "Therefore, there is a clear need for methods that combine numerical modeling with quantitative microstructure analysis." (P37 p. 3)
5. **What this work does**, in one or two sentences: "This study proposes an approach that combines computer vision techniques with numerical modeling" (P37 p. 2).

The template names the usual themes, here for a paper on a neural surrogate of polycrystal stresses: the microstructure and the local stresses in polycrystals; the probabilistic yield surfaces and the need for mass computations; the software that makes the data and its solver; machine learning as a way to accelerate the computations. The takeaway is that the cost of direct computation limits such studies, so a fast method is needed.

## 4. The rules of this chapter

- **The predicted quantity is explained with its use before the aim** (M23, 2026-11-08). The Introduction says what the model predicts and why that quantity serves the application (for a linear problem: every load is a combination of six unit strains, so six fields per microstructure give the stress under every load). The short name of the quantity ("the six unit-strain stress fields") appears only after this explanation. Say that the fields are the stress per unit strain, so that their sum weighted by strain components is a stress and not an energy (M44). The mentor wrote "I do not understand how six unit strains as a basis help us further" under a draft that named the quantity without the use.
- **The practical use** (R1, 2026-12-14). The Introduction says why the problem matters in practice: the objects or the users that the result serves and the field of application of the results, each with a source where one exists, and why the chosen method suits that use. When the paper offers speed as a benefit, it says where the time of a result matters (who waits for it, and how often it is needed); without that sentence, speed is not a benefit of the paper.
- If the Introduction presents a tool chain (a generator, a commercial solver), the data block of the methods says which of these programs made the data of this paper and which did not (M2). Do not write here that a program made the data unless the paper brief says so.
- The model papers P37 and VIB state the aim inside the Introduction and have no task list. The user's papers follow the template and keep the full Problem statement, so the Introduction ends on what this work does, not on the tasks.
- The first citations are by bracket number only (M6); each carries a claim.

## 5. What the reviewer checks

- **B4.** The chapter moves from the importance of the object to "However," the gap, "Therefore, there is a clear need for ...", and what this work does.
- **A10.** The predicted quantity is explained with its use before the aim names it (M23). Fix: one or two sentences that tie the quantity to the use, and the short name only after them.
- **A13.** The practical use of the result, its field of application and the fit of the method to that use stand in the Introduction (R1). A claim of speed with no sentence on where the time matters is a finding.
- The gap is one sentence, specific, and the same gap that the review argues and the tasks answer (the paper brief holds the aim and the tasks).
- Each fact about the application is at its source (the cited paper, the study record); list every one that was not checked.
- The common checks of `common.md`, section 11.

## 6. What belongs elsewhere

The comparison of earlier works belongs to the literature review. The aim, the tasks and the novelty belong to the Problem statement. No result and no number of this paper appears here, except a fact of the application (the count of solutions that a study needs). The methods are not described here.
