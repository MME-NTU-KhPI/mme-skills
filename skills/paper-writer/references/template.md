# The chapter template: chapters, what each holds, usual subsections

Source: a paper skeleton for a study that trains a neural surrogate of a numerical solver, checked against three of the model papers (HAIT 2022, CEUR 2026, Springer LNCS 2026). A paper follows this order. The topic examples below (polycrystals, a microstructure generator, a stress solver) show the level of detail: for another topic, keep the chapters and the moves, and replace the examples. A venue may rename a chapter (HAIT: "ANALYSIS OF LITERARY DATA", "THE PURPOSE AND OBJECTIVES OF THE RESEARCH"; LNCS merges Results and Discussion); keep the content and use the venue's names.

## The chapters in the reference papers (survey of 2026-11-09)

The roster of the chapter roles comes from this survey of 12 papers: the five model papers (keys in `common.md`) and seven other articles and preprints of the same field. The headings were read in each PDF.

| paper | review of the literature | aim and tasks | background of its own | method chapters | results | discussion | end matter |
|---|---|---|---|---|---|---|---|
| P37, CEUR 2026 | "Related Work", own chapter | aim in the Introduction | no | "Microstructure Modeling"; "Numerical Analysis and Homogenization"; "Fiber distribution analysis and microstructure heterogeneity" | "Result and Discussion" | merged | Acknowledgements; Declaration on Generative AI |
| P9, CEUR 2026 | in the Introduction | "Problem Statement" (aim, 4 tasks, novelty) | no | "Software Framework and Algorithmic Implementation"; "Algorithms for Tensor Processing in the Computing Core" | "Results" | inside the results | Acknowledgements; Declaration on Generative AI |
| LNCS, ICoRSE 2026 | in the Introduction | "Problem Statement" | no | two chapters on the software and on the tensor processing | "Results and Discussion" | merged | Acknowledgements |
| HAIT 2022 | "Analysis of literary data", own chapter | "The purpose and objectives of the research" | no | "Construction of a surrogate model" | "Investigation of the model learning process"; "The results of the model" | inside the results | Acknowledgment; conflict statement; authors' bios |
| VIB, MDPI 2026 | in the Introduction | aim in the Introduction | a subsection | "Mathematical Modeling and Experimental Methods" | "Results and Discussion" | merged | Author Contributions; Data Availability; Conflicts of Interest; Abbreviations; Appendix |
| Int. J. Mech. Sci. 2024 (rank-one approximation of local strain) | in the Introduction | aim in the Introduction | "Mathematical background" | "Development of rank-1 approximation method" | "Results" | inside the results | CRediT statement; competing interest; data availability; Appendix |
| CMAME 2025 (physics-informed 3D surrogate for polycrystals) | in the Introduction | aim in the Introduction | "Computational homogenization in linear elasticity" | "Stochastic 3D model of virtual polycrystals"; "Physics-informed surrogate model ..." | "Results and discussion" | merged | CRediT statement; competing interest; data availability |
| CMAME 2027 (Fourier neural operator, stress hotspots) | in the Introduction | aim in the Introduction | no | "Methods" (8 subsections) | "Results and discussion" (10 subsections) | merged | Funding; CRediT statement; competing interest; data availability; 7 appendices |
| Integr. Mater. Manuf. Innov. 2022 (rank-one approximation, crystal elasticity) | in the Introduction | aim in the Introduction | two sections on low-rank approximation and localization | "Methodology" | "Numerical Results" | inside the results | data availability; declarations; Appendix |
| Int. J. Numer. Meth. Engng 2017 (FFT-based homogenization on hexahedral elements) | in the Introduction | aim in the Introduction | "The overall response of a composite with complex microstructure" | "Micro finite element approximation"; "An FFT-based FEM solver ..." | "Numerical investigations" | inside the results | 2 appendices; Acknowledgements |
| arXiv 2211.16190 (physics-informed network for dynamic stress) | "Related Works", own chapter | contributions listed in the Introduction | "Background" | "Method" | "Experiments and Results"; "Ablation Studies" | inside the results | Acknowledgment |
| arXiv 1910.03193 (DeepONet) | in the Introduction | aim in the Introduction | no | "Methodology" | "Simulation results" | inside the results | Acknowledgments |

What the survey shows:

- An abstract, an Introduction, method chapters, results and conclusions stand in all 12 papers.
- The review of the literature is a chapter of its own in 3 papers and stands inside the Introduction in 9.
- A problem statement with the aim and the tasks stands in 3 of the model papers (P9, LNCS, HAIT), and in the template; the other 9 state the aim at the end of the Introduction.
- A background chapter of its own stands in 5 papers.
- The method chapters number one to three and carry the names of their topics.
- By their headings, 5 papers merge the results with the discussion; the other 7 interpret inside a results chapter. No paper has a separate Discussion; the template has one.
- The size of a chapter is not taken from these papers; the user gives it for each paper.

The eight chapter roles of the skill (front matter, introduction, literature review, problem statement, methods, results, discussion, conclusions) cover every form above: the literature review is written by its own pair wherever it stands, and the discussion pair runs only when the paper keeps a Discussion of its own.

## Front matter

- **Title**: a noun phrase of 12 to 16 words, with no verb, no colon and no acronym in it. List several candidate titles first; the authors pick one. Examples of the form: "Application of computational intelligence methods for the heterogeneous material stress state evaluation" (HAIT 2022); "Voxel-Based modeling of the effect of non-uniform fiber distribution on the elastic properties of fiber-reinforced composites" (P37).
- **Authors**: the order is the authors' decision; never set it. In three of the model papers the student is the first author and the supervisor the second. Affiliation: from the paper brief, in the form of the venue (the street address where the venue asks). ORCID as the venue asks.
- **Abstract** and **Keywords** (5 to 8 terms): see `chapters/front-matter.md`.

## 1. Introduction

About the section (template): the relevance of the object, the need for many computations in such models, the tool that produces the data, and the takeaway that the cost of direct computation limits such studies, so a fast method is needed.

Usual moves: the object and why it matters; the computational problem ("However, ..."); the tool chain of the study (for example, the program that generates the microstructures and the solver); machine learning as a way to accelerate the computations; what this work does in one or two sentences. If the Introduction presents a tool chain (a generator, a commercial solver), the data block of the methods says which of these programs made the data of this paper and which did not (M2).

Example subsections, for a paper on a neural surrogate of polycrystal stresses: Microstructure and local stresses in polycrystals; Probabilistic yield surfaces and the need for mass computations; The software that makes the data and its solver; Machine learning as a way to accelerate computations.

## 2. Literature review

About the section (template): a review of the approaches to the problem (classical numerical methods, machine-learning surrogates, physics-informed neural networks); the authors' previous work is shown separately; the section ends with the open questions that the paper answers.

Write it as the argument of `chapters/literature-review.md` (the mentor's comment M1 of 2026-11-06): the criteria; the approaches with what each achieves and costs; the closest works with what each did not do, and after every group of two or three works what none of them did and what this leaves open (a rule of this skill, 2026-11-07); the authors' earlier work (cited like any other work); the open question in the words of the tasks. The example subsections of the template are the themes of the moves, one paragraph or subsection each: Numerical homogenization and localization methods (the approach that gives the ground truth, and its cost); Surrogate models of the stress state (the fast approach, and what its error is measured against); Physics-informed and physics-guided models (what the physics in the loss or in the model buys, at what cost); Open questions and the contribution of this work (the authors' earlier work, the open question, the tasks that answer it). Cite only the works that the argument needs; a family that the paper does not compare with stays out (M1). When the venue has no separate chapter (Visnyk), the same moves stand inside the Introduction.

## 3. Problem statement

The aim, the numbered tasks and the novelty, in this form:

- Aim: "The objective of this work is to develop ..." (one sentence). Template example: "To develop a neural model that quickly predicts the distribution of local stresses in a polycrystal under any load while staying consistent with the physics of the problem."
- Tasks: "To achieve this objective, the following tasks must be addressed:" then 4 or 5 numbered tasks, each an imperative verb phrase. Template example: "1. Build microstructure datasets and compute their stress fields with the solver. 2. Establish the accuracy reachable without training as a reference. 3. Build a neural model and study how its architecture affects accuracy. 4. Compare ways to impose stress equilibrium during training. 5. Assess the model's accuracy and speed against the solver." These are examples; a task names the solver by its type (M22) and does not say "without training" (M33).
- Novelty: "Unlike the earlier works, this work ..." or "This study proposes ..." (one or two sentences, stated affirmatively, with no "novel" and no hedge; a rule of the user, 2026-12-24, in place of the label "The scientific novelty of this work lies in ...").
- A task that names a reference model or a baseline ("truncated iterations of the solver") names one that the methods define in its own sentence (M10); the task says what is compared with what and by which measure.

Possible subsections (template): Physical setting (for example: the elastic periodic polycrystal cell; the coordinate system, the cell and the grid, the notation and the units, stated once here or at their first use, M12); Learning problem; Assumptions and scope: the limits, and the materials and data sets that the paper reports; when the study trained on one that the paper leaves out, say so here with the reason (M4). The assumptions and the scope belong here, before the methods, so the reader knows the limits from the start.

## 4. Materials and methods

The final model first, as a whole: its scheme, its architecture, its training and its settings, the last two in tables (M50, M47). Then one subsection for each block of the pipeline that needs more than a row of a table. The data block tells the data story once and in order, in one section with one table of the data sets (M2, M11, M48): which program made the microstructures (the generator, with its settings and seeds), which solver computed the ground truth (the element, the tolerance, the precision, the load cases), what any other program did (what it produced; what it only checked, on how many volumes, which quantity, with which result), and the discretization error of the ground truth with its number when the errors of the paper are measured against the discrete solution (M15). After this block a reader can say which program made which number. Template subsections and example methods for them (each method that the paper uses needs its reason, `reasoned-decisions.md`):

| subsection | possible methods (template) |
|---|---|
| Microstructure generation | periodic Voronoi tessellation, uniformly random grain orientations, several cubic materials of different anisotropy, fixed generator seeds for reproducibility |
| Ground truth from the solver | a spectral (FFT) solver or a finite-element solver, a set of unit loads, data quality checks (test problems with known answers, grid convergence with its number, reproducibility, a check against a commercial solver with its count and result) |
| Network architecture | a pooling-free 3D convolutional network, circular padding for the periodic cell, linear and nonlinear variants, residual connections, different receptive field sizes |
| Symmetry | data augmentation with cube symmetries, consistent normalization of inputs and outputs |
| Stress equilibrium | a spectral equilibrium measure, a loss penalty, adaptive loss weighting, training through a projection onto equilibrium fields |
| Training | the AdamW optimizer, learning-rate reduction on plateau, early stopping, rewinding to the best state on divergence, several initializations |
| Reference models | simple estimates that involve no network (named by what they are, never "untrained", M33), truncated solver iterations, the best linear model of the same reach; each defined in its own sentence at its first mention: what it is, what it reads, why the comparison is fair (M10) |
| Evaluation | relative field error, the split into between-grain and within-grain error, an equilibrium check, errors of equivalent and principal stresses, timing; the data set of every metric named (set, material, count) (M4) |
| Software | the library in Python and PyTorch, the integration with the generator, a prediction tool with plots and ParaView export |

## 5. Results

About the section (template): a comparison of the trained model with the references, the effect of the architecture and of the physics treatment, example fields and a speed comparison with the solver, for every material or data set that the study trained on (M4); each table and figure caption names its data set.

Possible subsections (template): Accuracy of untrained references; Linear and nonlinear networks, effect of the receptive field; Effect of the equilibrium treatment; Stress fields for a test microstructure; Speed.

Possible figures (template): a scheme of the pipeline from the generator to the prediction; an example microstructure; a scheme of the network architecture; the error against the receptive field; slices of equivalent stress (prediction, solver, difference); distributions of stress over the voxels.

## 6. Discussion

About the section (template): the interpretation of the results (why the accuracy is limited where it is, why one treatment has the largest effect, where the model falls short of the solver), the limitations, and future work.

Possible subsections (template): Physical interpretation of the results; Limitations of the model; Applications and further development.

## 7. Conclusions

About the section (template): short answers to each task of the problem statement: what was obtained, how accurate and fast the model is, what the physics adds, what comes next. Prose paragraphs in the order of the tasks (`chapters/conclusions.md`).

## Acknowledgment

The funding sentence names the funder and the research project with its registration number. Take the project title and the number only from the user; never fill them in from an earlier paper.

## References

Numbered in the order of first citation, in the format of the venue. Cite an earlier paper of the authors only where it supports a statement. Each work to cite has a source card in the folder that the paper brief names (`source-card.md`); check each entry at its source before citing.

Venue blocks that a paper may need (from the model papers): a Declaration on Generative AI (CEUR), Author Contributions, Funding, Data Availability, Conflicts of Interest and Abbreviations (MDPI), a conflict statement and the authors' bios (HAIT), a disclosure of interests (Springer LNCS). Write each only from facts that the user gives; otherwise leave a marked placeholder.

Notes of 2026-11-08 (the mentor's second round, `mentor-comments.md` M18 to M27): the Introduction explains the predicted quantity with its use before the aim names it (M23); the tasks name a solver by its type ("the finite-element solver of the ground truth", M22) and avoid a method name that the methods have not yet explained (M21); the scheme figure and its paragraph name the same blocks and arrows (M25); the set of samples is "the data set" (M26). Later the same day: the limits of displayed sums over and under the operator (M28); variables in the text and the captions typeset as in the displays (M29); "8-node element" (M30); a method named by what it does where its jargon name is unknown (M21); no semicolon between two clauses (a rule of this skill).

Notes of 2026-11-08, evening (the full read, `mentor-comments.md` M31 to M43): one name for the paper's solver (M32); no training adjective for a reference model, "stalled" and "counted" draws defined in the training section (M33); counts derived from their factors (M34); every compared loss, metric and scale a numbered display, cited in the tables (M37); the training protocol as numbered steps (M38); each results paragraph opens with its purpose and holds few numbers (M39, M31); a chosen constant with its origin (M36); table columns explained or dropped (M41); error maps with a reference for their scale (M42).

Notes of 2026-11-28 (the mentor's feedback on the structure plan of a journal paper, `mentor-comments.md` M47 to M50): figures, formulas and tables carry what they can, and the prose leads to them and says what they mean (M47); a section shows the final result, without water, and the creation of the data is one section (M48); the application of the model is a section of the results, not a chapter (M49); the methods present the final model first, and one table of the results gives the effect of each component against the alternative that the study tried (M50).

Notes of 2026-12-14 (the mentor's look at a whole journal draft, `mentor-comments.md` M51 to M57): a theory section says what the paper uses it for, and it is whole or cut to what is used (M51); the objective of the training stands first, as one formula with each term named (M52); the data section shows one or two samples with their fields, and statistics, in about a page (M53); the scheme of a process is a flowchart with a start, an end, inputs and outputs (M54); a load case has its physical name beside its symbol (M55); the result itself has a figure, not only its agreement with a reference (M56); the authors' own software is shown by its own pictures, with its link (M57).

Notes of 2026-12-28 (the mentor's marks on a printed journal draft, `mentor-comments.md` M58 to M65): a chapter with several schemes opens with its main idea and says what each scheme adds (M58); a table of symbols stands before the Introduction (M59); a quantity keeps the usual letter of its field (M60); the definitions stand directly below their formula (M61); a scheme has its begin and end, or its input and output, at every level (M62); no section for a few sentences, and a heading that names what the section evaluates (M63); the abstract in the order of IMRAD with a conclusion as its last sentence (M64); a product with its sign where it can be misread (M65).
