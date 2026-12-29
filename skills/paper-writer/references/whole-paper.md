# The whole paper: what the last reader checks

Read `common.md` first. This brief serves `paper-whole-reviewer`, the one agent that reads the paper from its title to its last reference in one pass. The chapter reviewers see one chapter each; the defects below live between the chapters, so only this reader can find them. They are also the marks that a paper written in parts carries: a number that changed on the way, a name that drifted, a fact told three times, a promise that no chapter keeps.

## What to read

The whole paper in its reading order (the built PDF as text, or the chapter files in order, with the tables, the captions and the reference list); the paper brief (the aim, the tasks, the novelty, the glossary, the notation table, the list of figures and tables, the facts ledger); `common.md`. Do not read the reports of the chapter reviewers before the own pass is written, so that the judgment stays independent; the dispatcher merges the reports afterwards.

## The checks

**1. Mismatches.**
- Numbers (C4): each number of the abstract and of the Conclusions is found in the Results with the same value, unit, data set and condition; a number that stands in two places is the same in both; no quantity has two units; the text agrees with the tables and the figures. Make the list of every number that appears in more than one chapter, with its places.
- Names (C9): each thing has the one name of the glossary in the title, the abstract, the body, the captions and the tables; the words of the title are the words of the body; the solver has one name and one type everywhere (M32); the reference models and the draws are named as `common.md`, section 5, says (M33).
- Symbols (C3): one meaning and one unit for each symbol in the whole paper, as the notation table gives it; none defined twice in two ways. Run `python3 -I <skill>/scripts/symbol_check.py` on all chapter and supplement files and read the line of each letter with more than one form: a letter with two meanings, also as a subscript or an index, is a finding (a rule of the user, 2026-12-14). The table of symbols at the start (M59) holds each symbol that more than one section uses, with the same meaning and unit as the text.
- Tasks, results, conclusions (A2): each task of the Problem statement is answered by a result and by a paragraph of the Conclusions, in the same order; each result belongs to a task; the gap of the Introduction, the open question of the review, the tasks and the novelty describe one and the same thing.
- Methods and results: every method, model, data set and metric that the Results use is defined in the methods, and each compared quantity has its numbered display (M37); every block that the methods describe is used; every material or data set that the study trained on is reported or named as left out (M4).
- Forms kept once: one form of "%" (with or without a space), one form of equation citation ("(5)" or "Equation (5)"), one figure label form and one precision for a quantity, as the paper brief fixes them. Quantities of one physical nature and one order have one number of decimals (R4). Every axis and colour bar has its unit, and no figure shows the offset text or the E notation of a plotting program (C14; R5, R6, R7).
- Formulas (C19): a formula that stands in two chapters, in a caption, in a table header or in a figure is the same in each place, and the words that describe it say the same. The chapter reviewers check that each formula is correct.
- Numbering and cross-references (C1): figures, tables and equations are numbered without gaps; each is cited before it appears, in numeric order; every "Table N", "Figure N", "(n)" and section reference points to the right item.
- Citations (C2): each citation points to the entry that its sentence describes; each entry is cited; the numbering follows the first citation; an entry that looks filled in from memory (no DOI, a wrong year or volume) is listed for a check at its source. Each known formula, notation and method is cited at its first use (C15; R8). No entry of the reference list is a work that C21 excludes (`common.md`, section 8: no russian works): go through the whole list by language, publisher and affiliations.

**2. Repetitions.**
- A fact, a number or a sentence that stands in two chapters, beyond the restatements that the form asks for (the abstract and the Conclusions repeat the key numbers; the Conclusions restate the setup in a clause). Give both places and say which one keeps it.
- A Discussion that repeats the Results (M31); an Introduction and a review that describe the same works; a definition, a convention or the data story told twice (M2); a caption that repeats its paragraph word for word; two paragraphs that open the same way.
- The same reason given for two different choices in the same words.
- **Figures and tables (C20)**: this reader alone sees all of them, so the check of the whole set belongs here. Run `python3 -I <skill>/scripts/display_list.py` on all chapter files, open every figure, and make one table: the item, the one question that it answers, what it holds. Compare all pairs across the chapters that share blocks, a field, a formula or values, also a scheme of the methods with a UML diagram, and a scheme of the application with the workflow at the start. Give for each repeat the items, the facts that only one of them holds, and the item that takes them. A dispatch that says "the figures are decided" does not remove this check: report the repeats, and let the user decide.
- **A run of similar figures (M58)**: a chapter with three or more schemes opens with its main idea and with what each scheme adds. Without it, a reader cannot tell a repeat from a refinement.

**3. Order.**
- Nothing is used before it is said across the chapters (B15): for each term and symbol of the glossary and the notation table, the first use does not come before the definition. No sentence points forward.
- The chapter order is that of the template (Abstract, Introduction, Literature review, Problem statement, Materials and methods, Results, Discussion, Conclusions, Acknowledgment, References) or that of the venue, as the paper brief says (B1).

**4. The signs of machine text over the whole paper.**
The chapter reviewers check the words and marks of `common.md`, section 5, in each chapter. This reader looks for what shows only at length: paragraphs of one shape throughout (a claim, three supports, a summary sentence); a closing sentence that restates its paragraph; groups of three by habit; the same connector at the start of many paragraphs; a hedge on every claim; a level of detail that changes between chapters for no reason; the taste that the mentor named (M31). Name the pattern, count it and give three places. Log content (`common.md`, section 6) that survived in any chapter is listed with its place.
The register over the whole paper (M45; `common.md`, section 5, "Register"): run `python3 -I <skill>/scripts/register_check.py` on all chapter files and give its table, one line for each chapter, with the chapters above the targets of B18 named. The same table gives the level B2 (M46; B19): name each chapter with a build or a general word above B2, and list those places with their plain rewrites. List every coined name in the paper with its count of uses; a name used fewer than three times, or more coined names than about five, is a finding. A chapter that reads much denser than the others (the methods often do) is a finding too.

**5. The arc.**
One idea runs through the paper (`common.md`, section 2). Say in two sentences what the paper claims and whether each chapter serves that claim. A chapter or a subsection that serves no task is a finding; so is a claim of the abstract that the body weakens. So is a subsection of a few sentences, which joins its neighbour, and a heading of one vague word ("Speed") that does not name what the section evaluates (M63).
The order of size (M50; A12): the methods present the final model first, as a whole, and the alternatives stand only in the component table of the Results. Every figure and table of the Results shows the final model, or names the variant that it shows. A chapter that builds the model from its pieces in the order of the study is a finding, and so is a result of an earlier variant that reads as the result of the paper. The application of the model is a section of the Results (M49; B1).
The texture (M47, M48; B20, B21): run `python3 -I <skill>/scripts/texture_check.py` on all chapter files and give its table, one line for each chapter. Name the subsections that hold prose alone and the item (a table, a scheme, a display) that could carry their content. List the passages that repeat a table or a figure, tell the history of the study, or describe a variant, a tool or a data set that no result uses. Say whether the data section shows samples with their fields and statistics (M53; A7), and whether each result that the title, the aim or a task promises has a figure of its own (M56; A15). Compare the figures with the list "The figures to expect" of `paper-plan.md`, and name each kind that is missing although the paper has its content and the size allows it. Name each kind of block, quantity or axis that has two colours in two figures (C18).
The use and the extent (A13, A14; R1, R2): the Introduction gives the practical use of the result and why the method suits it, and the Conclusions say how far each result extends. A claim of speed or cost without the full cost of the learned model is a finding (R3).

**6. The end matter and the references** (D1 to D4, B22).
- D1. The venue's mandatory blocks exist or are marked placeholders.
- D2. The acknowledgment, the funding line, the AI-use statement, the author contributions and the data statement contain only facts from the user; every placeholder `[XX: ...]` is listed.
- B22. The data statement and the reference list hold no command, branch or commit (`common.md`, sections 6 and 8), and the data statement names the repository that gives the versions and the commands.
- D3. One reference format and one figure label form in the whole paper, both those of the venue.
- D4. Count the entries of the reference list with at least one author of the paper, and give their share with the list (R9).
- The defects of the model papers (`common.md`, section 10) are checked one by one.

## What to return

Report every finding; group repeats. Each finding has its places (chapter and paragraph, or the line of the file), what is wrong, the fix in one line, the code where one applies, and the owner: the writer of a named chapter, the author (a fact or a decision), a render with the user's word, or `verifier-numeric` (a number to recompute). Rank the findings by what they cost the paper: a mismatch of a number or a broken promise first, a repetition next, a matter of style last.

```
## Whole-paper review: <paper>
Verdict: ready to show / show after the fixes below / not ready.
The claim of the paper in two sentences, and the chapters that do not serve it.

### Mismatches
1. <places>: <what differs>. Fix: <one line>. Owner: <who>. [C4]

### Repetitions
2. <both places>: <what is told twice>. Keep it in <place>. Owner: <who>.

### Order
3. <place>: <what is used before it is said>. Fix: <one line>. Owner: <who>. [B15]

### Signs of machine text
4. <the pattern, its count, three places>. Fix: <one line>. Owner: <who>. [B16]

### End matter and references
5. <place>: <what>. Fix: <one line>. Owner: <who>. [D1]

### Not checked
- <what could not be checked, with the reason>

### Questions for the author
- <a fact or a decision that only the author can give>
```

Do not rewrite the paper and do not edit a file.
