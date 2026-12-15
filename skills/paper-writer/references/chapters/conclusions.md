# Conclusions

Read `common.md` first. This brief serves the pair `paper-conclusions-writer` and `paper-conclusions-reviewer`.

## 1. What it is for, and where it stands

The Conclusions answer each task of the Problem statement: what was obtained, how accurate and fast the model is, what the physics adds, what comes next. All 12 reference papers have them ("Conclusions", "Conclusion and outlook", "Summary and conclusion"). They are written after the Results and the Discussion are final.

## 2. What the writer needs and returns

Needs: the tasks, word for word, from the paper brief; the finished Results and Discussion; the facts ledger. Returns the chapter as `common.md`, section 12, says, with a line for each task that names the result which answers it.

## 3. The moves

1. **Restate what was done**: "This study investigated ..." or "The present work implemented an end-to-end computational pipeline" (P9 p. 10).
2. **Answer the tasks in their order**, one paragraph or one part of a paragraph each, with the key numbers and the conditions under which they hold: "for the investigated composite with a fiber volume fraction of 40% and a maximum fiber displacement of 15%, the regular model provides sufficiently accurate predictions" (P37 p. 13).
3. **One limit**: "Despite the robustness of the framework, the current implementation is primarily optimized for specific crystallographic symmetries" (P9 p. 12). Keep the pattern and drop the word "robustness".
4. **One sentence of future work**: "Future development will focus on addressing these limitations" (P9 p. 12).

## 4. The rules of this chapter

- Prose in 3 to 6 paragraphs, in the order of the tasks. The past for what this work did, the present for its claims.
- **Nothing new appears here**: no parameter, result, method or claim that the earlier chapters lack. The fiber fraction of 40% first appears in the Conclusions of P37, which a reviewer marks.
- Every number is the number of the Results, with its unit, its data set and its condition.
- The names are those of the body: the solver by its one name and type (M32; the mentor wrote "??? FFT?" at "the energy of the finite-element model" in a conclusion), a reference model by what it is, never "without training" (M33).
- A negative result that answers a task stays, in plain words; a task that the study could not answer is said to be open.
- **How far each result extends** (R2, 2026-12-14). Each main result says to which other objects, materials, shapes or architectures it transfers, with the reason, and to which it does not or is not tested. Each key number says whether it is expected to hold under other conditions or holds for the tested conditions only. The reason comes from the Results or the Discussion, so nothing new enters here.

## 5. What the reviewer checks

- **A2.** The Conclusions answer each task, in order. Make the table: task, the paragraph that answers it, the result it rests on. A task without an answer, or an answer without a task, is a finding.
- **A14.** Each main result says how far it extends, and each key number whether it holds beyond the tested conditions (R2).
- **B9.** Prose in task order: the setup restated, the key numbers, the conditions of validity, one limit, one sentence of future work.
- **C5. Nothing new.** No parameter or result appears here for the first time: search each number and each name of the chapter in the earlier chapters.
- **The information.** Each number equals the Results and the facts ledger, with the same unit, data set and condition (C4); each claim is as strong as the result behind it and no stronger (C7).
- The common checks of `common.md`, section 11.

## 6. What belongs elsewhere

The interpretation and the full list of limits belong to the Discussion. The values of the comparisons belong to the Results; the Conclusions repeat only the key ones. The aim and the tasks are restated in a clause, not copied.
