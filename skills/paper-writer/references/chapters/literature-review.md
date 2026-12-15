# Literature review

Read `common.md` first. This brief serves the pair `paper-literature-writer` and `paper-literature-reviewer`.

## 1. What it is for, and where it stands

The review shows why this paper is needed: how the problem was solved before, what was not done, and therefore what this work does. Three of the 12 reference papers keep it in a chapter of its own ("Related Work", "Analysis of literary data", "Related Works"); the other nine run it inside the Introduction. The template keeps a chapter. The paper brief says which form this paper has. When the venue has no separate chapter (Visnyk), the moves run inside the Introduction in the same order, one paragraph per move.

The model papers list the literature, one study per sentence: "In [6], a hybrid approach was proposed in which FEM results were employed to improve the accuracy of an analytical model" (P37 p. 2). On 2026-11-06 the mentor asked for an argument instead: "no deep analysis of how it was done before, how it was not done, and therefore why we are here ... shorter but deeper" (M1). The comment outranks the pattern.

## 2. What the writer needs and returns

Needs, from the paper brief: the aim and the tasks; the glossary; the list of the works to cite, with what each showed and where its PDF or record is; the criteria of a solution. The paper brief says where the PDFs at hand are. A gap is checked in the paper before it is written, never from memory: read the PDF, or the record at its DOI or arXiv number, and say in the return which works were read in full, which as an abstract and which as metadata only. A work that could not be read gets no "was not" statement. Returns the chapter as `common.md`, section 12, says, with the reading level of each cited work.

## 3. The moves

1. **The criteria.** One or two sentences: what a solution of this paper's problem must do (accuracy against what, cost, the data it needs, what it must respect), tied to the need of the Introduction. Every approach is judged by them.
2. **The approaches.** One paragraph per family of methods: what it does, what it achieves (a number or a property, from a cited work), what it costs or cannot do, by the criteria. A family gets a range or a list ("hybrid approaches that combine governing physical equations with artificial neural networks [9–11]", VIB p. 2); a claim gets the one work that showed it. End the paragraph with the consequence for this paper.
3. **The closest works.** Two to five works, one or two sentences each: what was done and what was not done that this paper needs. Each "was not" is specific and checkable (not compared with a solver of the same discretization; a different output; two dimensions only; no equilibrium in the model), never "did not consider".
4. **The authors' earlier work.** Its own paragraph (the template asks for it): what it established, which part of the question it leaves open. Cite it like any other work ("In [4], ..." or "in previous works [4, 5]"); never introduce it as "the group's own work" or "our earlier work" (a rule of this skill, 2026-11-07).
5. **The open question and the answer.** One or two sentences: the question that remains, in the words of the criteria, and what this paper does about it, in the words of its tasks.

The themes of the moves for a paper on a neural surrogate of a mechanics solver (the template): numerical homogenization and localization methods (the approach that gives the ground truth, and its cost); surrogate models of the stress state (the fast approach, and what its error is measured against); physics-informed and physics-guided models (what the physics in the loss or in the model buys, at what cost); the open questions and the contribution of this work.

The shape in general form (A and B are families, N and E placeholders; copy the moves, not the sentences):

> A model of the field serves the studies of the Introduction only if its error is measured against the solver of the same discrete problem and its time lies below that of the solver. Methods of family A compute the field to the tolerance of the solver [1–3]. However, their cost grows with the grid and sets the limit of a statistical study, so this work uses family A only to compute the ground truth. Methods of family B predict the field in one evaluation, N times faster [4, 5]. However, their error is reported against the data they were trained on, so a solver that reaches the same error in fewer iterations is not excluded, and this work makes that comparison. In [6], B was applied to the object of this paper in two dimensions and reached an error of E, and in [7] the physics entered the loss, which removed the need for solutions at the cost of a longer training. However, neither work treated the three-dimensional cell or compared its model with the solver at equal error, which this work does. In [8, 9], B gave the equivalent stress of composites N times faster than the finite-element method. However, both works return one scalar field, so the stress field of a polycrystal with its equilibrium was left open, and this work predicts it. Therefore, the open question is whether a model of family B reaches the error of the solver at a lower cost on the three-dimensional problem, and whether the physics in the loss changes that error. This work answers it by tasks 2, 4 and 5 of the Problem statement.

The example has four groups (family A, family B, the works [6] and [7], the works [8, 9]) and four contrast sentences, each with its tie to this work. It joins no two clauses with a semicolon or a colon.

## 4. The rules of this chapter

- **One claim per citation**: a sentence says what the cited work showed, not that it exists. "Several studies [4–9]" with no claim is a list. A work the argument does not need is left out, however good it is (M1).
- **By bracket number only**, in the past passive. No author names in the running text; the mentor crossed out every one (M6). The exception is a method named after a person: "The method proposed by I. Yoshida [21]" (VIB p. 8).
- **One theme per paragraph**, a new paragraph at each turn (a new family, the closest works, the authors' earlier work, the open question). The mentor writes "Абзац" ("paragraph") in the margin where the theme changes inside one (M7).
- **The contrast after every group** (a rule of this skill, 2026-11-07, repeated after a draft that stated the gaps without the contrast and the tie). After every group of two or three related works, in the same paragraph, one sentence opens with "However," or "but" and says what none of them did, and the same or the next sentence says what this work does instead ("..., which this work predicts"; "This work therefore ..."): "However, in [a], [b] and [c] the cell is two-dimensional, and [d] returns one scalar field, so none of them gives the six fields of a three-dimensional cell, which this work predicts." The reader must see three things in a row for every group: what they did, what none of them did, what this work does about it. Count the groups and the contrast sentences in the finished review: they are equal, and the authors' earlier work gets one too. The gap is specific and checkable (a dimension, an output, a loss, a material, a comparison that was not made). A group of citations without this sentence is a list, however good the works are; it is what the mentor called "listing random papers" (M1).
- **Each paragraph opens with its link** to the previous paragraph or to the paper's own method ("An alternative to the finite-element solution of the cell is the spectral method [7]"), never with a bare fact (M27).
- **Each criticism of prior work is specific**: "important parameters such as the number of finite elements, finite element type, discretization method ... are not reported" (HAIT p. 2). The same demand applies to the user's own methods section.
- **Shorter rather than longer.** 300 to 600 words in a workshop paper or a Ukrainian journal, up to about 1,000 in an MDPI paper, unless the paper brief gives a size. Depth is the number of "was not" statements that the open question rests on, not the number of citations.
- Nothing is used before it is said here as in every chapter (`common.md`, section 4): the review does not use a symbol or a name that the paper defines later.
- The authors' own works are cited where they carry a fact that the paper uses, like any other work (`common.md`, section 8). A referee marked a self-citation share of 20.69 % as a shortcoming (R9).

## 5. What the reviewer checks

- **A6. The review argues** (M1). It states the criteria, what each approach achieves and costs, what each of the closest works did not do, the authors' earlier work (cited like any other work), and the open question in the words of the tasks. No sentence only lists works; every cited work carries a claim that the argument needs. Count the groups of related works and the contrast sentences: a group without its contrast sentence, or a gap stated as a flat fact without the tie to this work, is a listing. Fix: read the papers, then write the contrast, the gap and the tie, never from memory.
- **B5. The form**: by bracket number only, no "X et al. [n]" in the running text (M6); the past passive; one theme per paragraph with a break at each turn (M7); each paragraph opens with its link (M27); the authors' earlier work in its own paragraph; the open question at the end; the size that the paper brief gives, or, without one, 300 to 600 words in a workshop paper or a Ukrainian journal and up to about 1,000 in an MDPI paper.
- **The information.** For each "was not" statement and each number taken from a cited work, open the work (its PDF, or its record) and confirm it. Rate each one confirmed, wrong or not checked, with the reason. A wrong statement about another paper is the most costly defect of a review, because a referee who wrote that paper reads it.
- **C2** for the citations of this chapter: each bracket points to the entry that the sentence describes.
- The common checks of `common.md`, section 11.

## 6. What belongs elsewhere

The importance of the object and the need belong to the Introduction. The aim, the tasks and the novelty belong to the Problem statement; the review ends on the open question in their words and does not restate them. No result of this paper stands here, and the own method is named only in the tie sentences.
