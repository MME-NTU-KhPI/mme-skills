# The review codes and the merged report

Each check of a mentor-style review has a code, so that the user can answer "fix A1 and C4". The full text of a check stands in the file that owns it: a chapter brief (`chapters/<role>.md`, section 5), `common.md` (section 11) or `whole-paper.md`. This page is the index of the codes and the form of the report that the main session merges from the reports of the chapter reviewers and of the whole-paper reviewer. The groups: A, what the mentor will ask; C, defects that a reviewer marks; B, style; D, venue and end matter.

## A. What the mentor will ask

| code | the check | owner |
|---|---|---|
| A1 | a reason for every choice in the methods | `chapters/methods.md` |
| A2 | aim, tasks and novelty in their forms; the Conclusions answer each task in order | `chapters/problem-statement.md`, `chapters/conclusions.md`, `whole-paper.md` |
| A3 | assumptions and scope stand before the methods | `chapters/problem-statement.md` |
| A4 | fair comparisons: a reference value or a baseline, and why it is fair; a time or cost comparison of a learned model counts its data, its training and its retraining (R3) | `chapters/results.md`, `chapters/methods.md` |
| A5 | enough to repeat the work | `chapters/methods.md` |
| A6 | the literature review argues; a contrast sentence after each group (M1) | `chapters/literature-review.md` |
| A7 | the data story, once and in order (M2, M11, M15); the data shown by one or two samples with their fields and by statistics (M53) | `chapters/methods.md` |
| A8 | reference models and baselines defined in their own sentence; one setting of a reference justified (M10, M33, M40) | `chapters/methods.md`, `chapters/problem-statement.md`, `chapters/results.md` |
| A9 | every trained material or data set is reported, or named as left out (M4) | `chapters/results.md`, `chapters/problem-statement.md` |
| A10 | the predicted quantity is explained with its use before the aim (M23) | `chapters/introduction.md` |
| A11 | a comparison states its purpose first (M39) | `chapters/results.md` |
| A12 | the final model first, as a whole; the effect of each component in one table against its alternative; the results show the final model (M50) | `chapters/methods.md`, `chapters/results.md`, `whole-paper.md` |
| A13 | the practical use: the objects or users of the result, the field of application, why the method suits that use, and where the time matters if the paper offers speed (R1) | `chapters/introduction.md`, `whole-paper.md` |
| A14 | how far each result extends: the other objects, materials, shapes or architectures, and the numbers that hold for the tested conditions only (R2) | `chapters/conclusions.md`, `whole-paper.md` |
| A15 | the result itself has a figure, not only its agreement with a reference; an iterative method shows its field at its steps (M56) | `chapters/results.md`, `whole-paper.md` |
| A16 | the own software that a result uses: its name, its purpose, its link and a picture of its own (M57) | `chapters/methods.md`, `common.md` section 7 |

## C. Evidence and consistency

| code | the check | owner |
|---|---|---|
| C1 | numbering and cross-references | `common.md` inside a chapter; `whole-paper.md` across the paper |
| C2 | citations point to the right entries; each entry is cited and real; each cited work has its source card (`scripts/cite_check.py`) | `chapters/literature-review.md`, `whole-paper.md` |
| C3 | each symbol defined once, with one meaning and one unit; one letter, one meaning in the whole paper, also as a subscript or an index (a rule of the user, 2026-12-14; `scripts/symbol_check.py`); the usual letter of the field (M60); a table of symbols at the start (M59) | `common.md`, `whole-paper.md`, `paper-brief.md` |
| C4 | numbers agree everywhere; one number of decimals for one kind of quantity (R4) | `common.md` inside a chapter; `whole-paper.md` across the paper |
| C5 | nothing new in the Conclusions | `chapters/conclusions.md` |
| C6 | every number from a named source (`scripts/number_trace.py`) | `common.md` |
| C7 | claims match the evidence; a statement about a cited work matches its card | `common.md` |
| C8 | captions, columns and blocks; a load case with its physical name beside its symbol (M4, M41, M42, M43, M55) | `common.md` section 7, `chapters/results.md` |
| C9 | one term for one thing | `common.md`, `whole-paper.md` |
| C10 | equations: introduced, derived, one relation per display, a "where" clause that only defines; compared quantities as numbered displays; procedures as steps; a theory with its purpose, whole or cut to what is used; the objective first, as one formula; the definitions directly below the display (M61); a product with its sign where it can be misread (M65) (M3, M13, M14, M37, M38, M51, M52) | `chapters/methods.md` |
| C11 | conventions once, with what follows from them (M12, M15) | `chapters/methods.md` |
| C12 | vectors and components in a display; limits over and under; a stress weighted by strains (M24, M28, M44) | `chapters/methods.md` |
| C13 | the scheme and its paragraph agree; the scheme of a process is a flowchart; begin and end, input and output at every level (M25, M54, M62) | `chapters/methods.md`, `common.md` section 7 |
| C14 | figure axes and units: a unit on every axis and colour bar, a unit that keeps the numbers short, a power of ten as ×10ⁿ and never the notation of a plotting program (R5, R6, R7) | `common.md` section 7, `chapters/results.md` |
| C15 | each known formula, notation and method cited at its first use (R8) | `common.md`, `chapters/methods.md`, `whole-paper.md` |
| C19 | each formula is correct: derived again or compared with its source, signs, units and ranges, a simple case with a known answer, the code that computed the results, and the same formula in every place (a rule of the user, 2026-12-25) | `chapters/methods.md`; `whole-paper.md` for the places across the paper |
| C16 | the figure explains itself and holds no more than that: the numbered steps of a process, the names, units and symbols inside the picture, no settings or rules in it, no obvious label (a rule of the user, 2026-12-19 and 2026-12-21) | `common.md` section 7, `chapters/methods.md`, `chapters/results.md` |
| C17 | a specialized renderer before a custom script; a screenshot of the view, not of the window; one image for views that fit together; a guide for each picture made by hand (a rule of the user, 2026-12-18 and 2026-12-19) | `common.md` section 7, `paper-brief.md`, `chapters/methods.md`, `chapters/results.md` |
| C18 | the file, the size and the colours of a figure: vector with embedded fonts for a drawn figure, text of 7 pt or more, visible arrows, one colour for one kind of block (rules of the user, 2026-12-20 to 2026-12-24) | `common.md` section 7, `paper-brief.md`, `chapters/methods.md`, `chapters/results.md` |
| C20 | no figure and no table repeats another: one question for each item, figure with figure, table with table, table with figure; similar schemes with their difference stated; a repeat is merged with a list "fact, new place" (M58; a rule of the user, 2026-12-28; `scripts/display_list.py`) | `common.md` sections 7 and 11, `chapters/methods.md`, `chapters/results.md`, `whole-paper.md`, `paper-plan.md`, `paper-brief.md` |
| C21 | no russian works: the language, the publisher and the affiliations of each cited work (a rule of the user, 2026-12-29; `scripts/cite_check.py`) | `common.md` sections 8 and 11, `chapters/literature-review.md`, `whole-paper.md`, `source-card.md` |

## B. Reads like the model papers

| code | the check | owner |
|---|---|---|
| B1 | the chapter order of the template or the venue; the application of the model as a section of the results (M49); no section for a few sentences, and a heading that names what the section evaluates (M63) | `whole-paper.md`, `chapters/results.md` |
| B2 | the title: a noun phrase of 12 to 16 words, no colon | `chapters/front-matter.md` |
| B3 | the abstract: relevance, aim, method steps, results with numbers, conclusion with the use; no gap, no citation (M64) | `chapters/front-matter.md` |
| B4 | the Introduction: importance, "However," the gap, the need, what this work does | `chapters/introduction.md` |
| B5 | the form of the review (M6, M7, M27) | `chapters/literature-review.md` |
| B6 | the methods as named blocks in the present passive | `chapters/methods.md` |
| B7 | the results lead with the figure, give values with references, compare in percent | `chapters/results.md` |
| B8 | the Discussion: interpretation, concrete limits, further development; no repeat of the Results (M31) | `chapters/discussion.md` |
| B9 | the Conclusions: prose in task order | `chapters/conclusions.md` |
| B10 | the impersonal voice; none of the "Never" list | `common.md` |
| B11 | sentence and paragraph length (M7, M45) | `common.md` |
| B12 | non-native errors fixed | `common.md` |
| B13 | no log content, no unexplained jargon (M16, M39) | `common.md` |
| B14 | terms: "the ground truth", the usual term of the field (M5, M8, M9) | `common.md` |
| B15 | nothing used before it is said | `common.md` inside a chapter; `whole-paper.md` across the paper |
| B16 | machine-text signs (M18, M19, M20, M26, M29, M30, M31, M34, M35, M36), the sentence forms, and the em dash and the minus outside a formula (rules of the user, 2026-12-24) | `common.md`; `whole-paper.md` for the patterns at length |
| B17 | method and solver names (M21, M22, M32) | `common.md` |
| B18 | the register: plain academic, neither a blog nor a treatise; defining inserts, chains of "of", textbook theory, coined names (M45; `scripts/register_check.py`) | `common.md`; `whole-paper.md` for the whole paper |
| B19 | the level: grammar and general words inside B2 of the CEFR, the terms of the field exempt; clause subjects, cleft sentences, inversion, words above B2 (M46; `scripts/register_check.py`) | `common.md`; `whole-paper.md` for the whole paper |
| B20 | texture: figures, formulas and tables carry what they can; no subsection of prose alone (M47; `scripts/texture_check.py`); the expected kinds of figures, as far as the size allows (a rule of the user, 2026-12-24) | `common.md`; `chapters/methods.md`, `chapters/results.md`; `paper-plan.md` for the kinds of figures; `whole-paper.md` for the whole paper |
| B21 | only the final result, no water: no sentence that repeats a table, no history, no unused variant or tool, one section for one kind of content (M48) | `common.md`; `chapters/methods.md`, `chapters/results.md`; `whole-paper.md` for the whole paper |
| B22 | no code in the text: no command, option, flag, branch or commit ID in the body, a note, the data statement or the references; the setting in words, the command in the reference repository; a UML diagram stays (a rule of the user, 2026-12-22) | `common.md` sections 6 and 8, `chapters/methods.md`, `whole-paper.md`, `paper-brief.md` |

## D. Venue and end matter

| code | the check | owner |
|---|---|---|
| D1 | the venue's mandatory blocks exist or are marked placeholders | `whole-paper.md` |
| D2 | the end statements hold only facts from the user | `whole-paper.md` |
| D3 | one reference format and one figure label form, those of the venue | `whole-paper.md` |
| D4 | the share of self-citations is counted and given to the user; each self-citation carries a fact that the paper uses (R9) | `whole-paper.md`, `chapters/literature-review.md` |

## The merged report

The main session merges the reports into this layout. It ranks A first, groups a finding that several reviewers made into one entry with its places, keeps every finding (there is no limit on their number, a rule of this skill, 2026-11-05), and names the chapter of each place. When a finding rests on a comment of the mentor, its fix line gives the ID and the date. Nothing is rewritten in a review; a short "replace X by Y" in a fix line is enough.

```
## Mentor-style review: <paper or chapter>
Verdict: ready to show / show after the fixes below / not ready.

### The mentor will ask
1. <chapter, paragraph or line>: <the choice or the gap>. Fix: <one line>. [A1]

### Between the chapters
2. <places>: <the mismatch, the repetition or the broken order>. Fix: <one line>. [C4]

### Defects a reviewer marks
3. <place>: <what>. Fix: <one line>. [C10]

### Reads unlike the model papers
4. <place>: <what>. Fix: <one line>. [B10]

### Venue and end matter
5. <place>: <what>. Fix: <one line>. [D1]

### Not checked
- <what no reviewer could check, with the reason>

### Questions for the author
- <a reason or a fact that only the author can give>
```
