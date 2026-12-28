# Results

Read `common.md` first. This brief serves the pair `paper-results-writer` and `paper-results-reviewer`.

## 1. What it is for, and where it stands

The Results answer the tasks with numbers: the model against its references, the effect of each choice that the methods announced, example fields and the speed. They report the final model (M50), and the application of the model, when the paper has one, is one of their sections (M49). All 12 reference papers have them. Five papers name the chapter "Results and discussion" and interpret each result where it stands; the others keep a results chapter ("Results", "Numerical results", "Experiments and Results") with the interpretation inside it; none has a separate Discussion. The template keeps Results and Discussion apart. The paper brief says which form this paper has. When they are merged, the interpretation of `chapters/discussion.md` follows each result here, and this pair reads that brief too.

## 2. What the writer needs and returns

Needs, from the paper brief: the tasks; the list of figures and tables with their data sets; the facts ledger with every value and its source; the glossary; the displays of the methods that define each compared quantity. The figures exist already; never render or replace one. A display that stands in the Results follows the part "Equations and conventions" of `chapters/methods.md`, section 4, and this pair reads that part then. Returns the chapter as `common.md`, section 12, says; a change that a figure needs is described and listed for the user.

## 3. The moves

For each comparison, in this order:

1. **The question** that the comparison answers, in one sentence (M39).
2. **The lead into the figure or table** by its number, and what it shows: "Figure 5 presents the histogram of the average distances to the four nearest neighboring fibers." (P37 p. 8)
3. **The few numbers that answer the question**, each with its unit and a reference value.
4. **One sentence on what it means**: "This indicates that random displacements of fiber centers do not significantly affect the average mechanical properties of the composite." (P37 p. 11)

**The order of the chapter** (M50, 2026-11-28): first the final model against its references; then the component study; then the fields, the other data and the speed of the final model; then the application as a section of this chapter (M49).

**The component study** is one table: a row for each component of the final model, with the choice of the final model, the alternative that the study tried, the metric of each on a named data set, and the difference in percent. Each alternative gets one sentence or one display before the table. The text under the table gives the two or three differences that matter and what they mean, not a paragraph for each row.

Possible subsections (the template): the accuracy of the reference models; linear and nonlinear networks and the effect of the receptive field; the effect of the equilibrium treatment; the stress fields for a test microstructure; the speed. Possible figures (the template): a scheme of the pipeline from the generator to the prediction; an example microstructure; a scheme of the network architecture; the error against the receptive field; slices of the equivalent stress (prediction, solver, difference); the distributions of the stress over the voxels.

## 4. The rules of this chapter

- **A comparison states its purpose first** (M39). A results paragraph opens with the question that the comparison answers, then gives the few numbers that answer it (about six; the rest stay in the table). This sentence has its actor first, in the form of level B2 (M46): "Table 4 shows how ...", "This test asks whether ..."; never a clause as the subject ("Whether ... is judged by ..."). A measurement without such a sentence is cut. When or why a measurement was added is log content and stays out. The mentor wrote "why do we need this comparison?" and "hard to read" along paragraphs full of numbers.
- **One scalar, in percent** (a rule of this skill). Two variants are compared by one scalar, as a relative difference in percent; a bound is given as "does not exceed": "even in this case the difference does not exceed 1.1%." (P37 p. 12)
- **Values that a table holds stay in the table**; the text gives the differences and the conclusion (a rule of this skill). A result that its table or figure makes clear gets its lead and one sentence of meaning, no more (M48).
- **The results show the final model** (M50). Every table and figure shows the final model, except the alternatives of the component table. A value that was measured with an earlier variant is measured again for the final model, or its caption and its sentence name the variant; the author decides which, so list each such value.
- **Precision**: percentages with one or two decimals, properties with three or four significant digits; SI units with a space before the unit; one form of "%" in a paper (no space in P37 and VIB, a space in HAIT). A range in the prose reads "0.87 to 1.07" (the model papers use an en dash; a rule of this skill, 2026-11-07 replaces it).
- **Every trained material or data set is reported**, with the same metrics and in the same tables (M4). A data set that the paper leaves out is named in the Problem statement with the reason, not dropped in silence.
- **Each table and figure caption names its data set**: the set, the material, the number of samples ("the 40 test volumes of copper"; M4).
- **A reference level is justified where the results first use it** (M40). When the model is compared with one setting of a reference ("one solver iteration"), the first such sentence says why that setting: equal time, equal cost, or the stopping rule of the reference ("where does one iteration come from?"). Before the steps of two methods are compared, the text says what one step does in each, what it costs (in operations or in time), and why the number of steps is a fair axis; otherwise the comparison is made at equal time or at equal cost (M40, second rule line, 2026-12-14).
- **A table of compared values cites the display of the value** in its header ("Error (17), %") and, where a row stands for a formula, in the row ("energy-only (14)"; M37).
- **A table column whose values spread widely gets a sentence that explains the spread, and a column that the text never uses is removed** (M41).
- **An error map has a reference for its scale** (M42), and two samples in one layout are two figures or two lettered blocks named in the caption (M43); `common.md`, section 7, holds the other rules of figures and tables.
- **The result itself is shown** (M56, 2026-12-14). The result that the title, the aim or a task promises (a cloud of points, a field, a curve, a surface) has a figure of its own, before or beside the figure of its agreement with a reference. A parity plot or an error bar does not replace it. An iterative method shows its field, or the error of its field, after some of its steps, in panels with one scale. A missing figure is described for the user, not rendered.
- **Fair comparisons.** Each result has a reference value or a baseline, and the text says why the comparison is fair: the same data, the same budget, the same hardware for times.
- No boosters ("perfectly", "fundamentally", "demonstrates high stability") and no claim about people without a count ("All experts agreed" gives no number of experts). A claim follows the data: a "noticeable linear tendency" at R² = 0.030 is a defect.

## 5. What the reviewer checks

- **A4. Fair comparisons.** Each result has a reference value or a baseline, and the text says why the comparison is fair. A comparison of the time of a learned model with the solver that made its data counts the full cost (R3; `chapters/methods.md`).
- **A9. Every trained material or data set is reported** (M4), with the same metrics.
- **A12. The final model and its components** (M50). The chapter opens with the final model against its references. The component study is one table with a row for each component (the choice, the alternative, the metric of each, the difference in percent, the data set). List every result outside this table that shows another model than the final one, every component of the methods without a row, and every row whose two values come from different data sets or networks without a note.
- **B1**, for the Results (M49): the application of the model is a section of this chapter, not a chapter of its own.
- **A11. A comparison states its purpose** (M39). Each results paragraph opens with the question that its comparison answers; a measurement with no such sentence is listed for cutting. Fix: one sentence of purpose with its actor first (M46), then the few numbers that answer it.
- **A15. The result itself is shown** (M56). Each result that the title, the aim or a task promises has a figure of its own, not only a figure of its agreement with a reference; an iterative method shows its field after some of its steps. Fix: name the figure and its data; its render needs the user's word.
- **A8**, for the Results: where the model is compared with one setting of a reference, the first such sentence says why that setting (M40). Where the steps of two methods are compared, the text first says what one step does and costs in each and why the comparison is fair.
- **B7.** After its sentence of purpose, each comparison leads into its figure or table by number ("Figure N presents ..."), gives each value with its unit and a reference value, adds one sentence on its meaning, compares by relative differences in percent and leaves table values in the table. Count the numbers in each paragraph: more than about six is a finding (M31).
- **C8. Captions, columns and blocks** (M4, M41, M42, M43), with the rules of `common.md`, section 7.
- **C14. Figure axes and units** (R5, R6, R7), with the rules of `common.md`, section 7.
- **C16 to C18. The figure explains itself, a specialized renderer draws it, and its file, size and colours follow one form** (rules of the user, 2026-12-18 to 2026-12-24), with the rules of `common.md`, section 7.
- **C20. No figure and no table repeats another** (M58; a rule of the user, 2026-12-28; `common.md`, sections 7 and 11). Mark a table whose columns stand in another table, a field that two figures show for the same state, and two figures of one result in two projections where one would answer the question. A table and a curve of the same values both stay only when the text uses values of the table and the course of the curve. Fix: one table with the columns of both, or one figure with the panels of both, with the list "fact, new place".
- **B20, B21**, for the Results (M47, M48): no sentence repeats its table or figure; a set of values in prose that a table can hold is a finding; `common.md`, section 11, holds the checks.
- **C10**, for the tables: a table of compared values cites the display of the value in its header and, where a row stands for a formula, in the row (M37).
- **The information.** Every number of the text and of the tables is in the facts ledger with the same value, unit and data set (C4, C6); every percentage is recomputed from the two values it compares; every sentence of meaning follows from its numbers (C7). Spot-check the values that carry a claim at their sources and say which were checked.
- Every quantity, model and data set of the chapter is defined in the methods, and each compared quantity has its numbered display (M37): list each one that is not.
- The common checks of `common.md`, section 11.

## 6. What belongs elsewhere

The definitions of the models, the metrics and the reference models belong to the methods; a result does not introduce a method. The physical interpretation, the limits and the uses belong to the Discussion when the paper keeps it apart; here a value gets one sentence of meaning. The answers to the tasks belong to the Conclusions. The history of the study (which run came first, what was added later) belongs nowhere in the paper.
