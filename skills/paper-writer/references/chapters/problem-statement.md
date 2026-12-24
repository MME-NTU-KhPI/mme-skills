# Problem statement: aim, tasks, novelty, scope

Read `common.md` first. This brief serves the pair `paper-problem-writer` and `paper-problem-reviewer`.

## 1. What it is for, and where it stands

The Problem statement fixes what the paper promises: one aim, four or five tasks, the novelty, and the assumptions that bound them. The Conclusions answer the tasks in the same order, so this chapter is the contract of the paper. Three of the model papers (P9, LNCS, HAIT) and the template have it; the other two (P37, VIB) and the journal articles of the reference set state the aim at the end of the Introduction and have no task list. A paper written with this skill follows the template and keeps the full Problem statement (a rule of this skill).

## 2. What the writer needs and returns

Needs, from the paper brief: the aim, the tasks and the novelty as the authors agreed them (this chapter writes them out; a change of their content is a proposal for the author, not an edit); the glossary; the materials and data sets that the study trained on; the reference models that the tasks name. Returns the chapter as `common.md`, section 12, says.

## 3. The moves

1. **The aim**, one sentence: "The objective of this work is to develop ...". Model forms: "The objective of this work is to develop an algorithmic framework and implement a software pipeline" (P9 p. 2); "The main goal of the work is to create a surrogate model" (HAIT p. 2). The template's example: "To develop a neural model that quickly predicts the distribution of local stresses in a polycrystal under any load while staying consistent with the physics of the problem."
2. **The tasks**: the lead sentence "To achieve this objective, the following tasks must be addressed:" (P9 p. 2), then 4 or 5 numbered tasks, each an imperative verb phrase ("Develop ...", "Formulate ...", "Perform ..."). The template's example: "1. Build microstructure datasets and compute their stress fields with the solver. 2. Establish the accuracy reachable without training as a reference. 3. Build a neural model and study how its architecture affects accuracy. 4. Compare ways to impose stress equilibrium during training. 5. Assess the model's accuracy and speed against the solver." The two examples of the template were written before the mentor's comments of 2026-11-06 and 2026-11-08. A task of the user's paper names the solver by its type (M22) and never says "without training" (M33), as section 4 says.
3. **The novelty**, one or two sentences that show it without the label "The scientific novelty of this work lies in ..." (a rule of the user, 2026-12-24: the label is too direct). Two forms: "Unlike the earlier works, this work ..." (first name what the earlier works cover) or "This study proposes ...". An invented example of the first form: "Unlike the earlier models of flat plates, the model of this work describes a curved shell under both bending and torsion." The label stays only when the venue asks for these words.
4. **The assumptions and the scope**, before the methods, so the reader knows the limits from the start: the limits of the physics, and the materials and data sets that the paper reports.

Possible subsections (the template): Physical setting (for example: the elastic periodic polycrystal cell; the coordinate system, the cell and the grid, the notation and the units, stated once here or at their first use, M12); Learning problem; Assumptions and scope. When the paper puts the physical setting with its equations here, those paragraphs follow the parts "The reasons" and "Equations and conventions" of `chapters/methods.md`, section 4, and the pair of this chapter reads those parts.

## 4. The rules of this chapter

- The novelty is stated affirmatively, with no "novel" and no hedge ("to our knowledge", "for the first time"; the choice of this skill, 2026-11-05). "We propose ..." is allowed in this sentence (a rule of the user, 2026-12-24), and "This study proposes ..." keeps the impersonal voice.
- A contrast names what the earlier works cover, and each named gap has its source card (C7).
- The aim names the predicted quantity by a name that the Introduction has explained with its use; a short name that stands in the objective without that explanation is not understood (M23; the mentor wrote "I do not understand" under one).
- A task that names a reference model or a baseline ("truncated iterations of the solver") names one that the methods define in its own sentence (M10); the task says what is compared with what and by which measure. A baseline never appears first in a task.
- A method name in a task gets its plain sentence, or the task avoids the name (M21). The mentor circled "B-bar" in a task and wrote "what is this? 3D?".
- A solver in a task is named by its type: "the finite-element solver of the ground truth" (M22; "FEM or FFT?").
- A task builds "a U-Net-like network", not "a U-Net" (M19), and "a data set", not "a corpus" (M26).
- A reference model in a task is named by what it is, never "without training" (M33).
- Every material or data set that the study trained on is reported in the Results with the same metrics; when the paper leaves one out, this chapter says so with the reason (M4).
- A scope statement says what follows from it for the reader (M15): when the discrete solution is the reference, the paper gives its discretization error with its number, here or in the methods.
- The aim and the scope follow the practical use that the Introduction gives (R1), and the scope names the objects, materials or shapes that the results cover (R2).

## 5. What the reviewer checks

- **A2.** The chapter has the aim ("The objective of this work is to ..."), 4 or 5 numbered tasks in the imperative and the novelty as a contrast with the earlier works or as "This study proposes ..." (the user, 2026-12-24). Each task can be answered by a result: name the task that no chapter can answer.
- **A3.** The assumptions and the scope stand here, before the methods.
- **A8**, for the tasks: no reference model or baseline first appears in a task or in a side clause (M10); none is "untrained" (M33).
- **A9.** Every trained material or data set is in the scope, or the chapter names the left-out one with the reason (M4).
- The aim, the tasks and the novelty agree word for word with the paper brief; the novelty claims nothing that the Results do not show (C7).
- The common checks of `common.md`, section 11.

## 6. What belongs elsewhere

The reasons of the methods, the data story and the definitions of the reference models belong to the methods. No result and no number of the study stands here, except a count that defines the scope (the number of materials). The review of earlier work belongs to the literature review; the novelty sentence does not repeat it.
