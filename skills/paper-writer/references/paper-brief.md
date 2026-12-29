# The paper brief

One file for each paper, written by the main session with the user before any chapter agent runs. It is the guard against mismatches at their source: chapter agents work apart and do not see each other's text, so everything that two chapters must share stands here once. Every agent reads it. Only the main session changes it; an agent proposes an addition in its return. The whole-paper reviewer checks the text against it.

Keep it beside the internal sources of the paper, not in a public release folder (for example `<project>/papers/<paper>/brief.md`). It is a working file and holds source paths, so it never goes into the paper.

## What it holds

```
# Brief: <short title of the paper>

## Venue
<journal or conference; the reference style; the limits (abstract words, keywords, figure resolution); the mandatory end blocks; where the review stands (own chapter or inside the Introduction); whether Results and Discussion are merged (follow the template, which keeps them apart, unless the venue merges them); the forms kept once in the paper: "%" with or without a space, "(5)" or "Equation (5)", the figure label form>

## Structure plan
<the place of the plan: a file or a page>
<one line: "Approved by the user on <date>." after the user's word, and "Not approved yet." before it (`paper-plan.md`); without the first form, a writer agent in the draft mode writes nothing>

## Chapters
| chapter | role | file | size (from the user) | state |
<one row per chapter of the approved structure plan; the role is one of: front matter, introduction, literature review, problem statement, methods, results, discussion, conclusions>

## Aim, tasks, novelty (word for word)
The objective of this work is to ...
1. ...
<the novelty as "Unlike the earlier works, this work ..." or "This study proposes ..." (`chapters/problem-statement.md`, section 3)>

## The predicted quantity and its use
<what the model predicts, why that quantity serves the application, and its short name, which the paper uses only after this explanation>

## The criteria of a solution
<what a solution of the problem must do: accuracy against what, cost, the data it needs, what it must respect; the review judges every approach by them>

## Glossary: one name for one thing
| thing | the name in the paper | never | first defined in |
<the network, the solver, the data sets, the materials, the reference models, the losses, the metrics, the draws>
<mark each name that this paper coins, as "(coined)": about five at most, each used at least three times; everything else carries the standard name of the field or a plain description (M45)>
<mark each term of the field that the reader of the venue may not know, as "(term)": a term is exempt from the bound of level B2, and it gets a plain sentence at its first use (M46)>

## Notation
| symbol (as typeset) | meaning | unit | first defined in |
<every symbol of every chapter and of the supplement, filled before any writer runs. Each quantity has the usual letter of its field (M60). The table of symbols at the start of the paper comes from this table (M59). One letter has one meaning in the whole paper, also as a subscript and as an index (C3, a rule of the user of 2026-12-14): where two fields of the paper use one letter, the field of the venue keeps it and the other field takes its next standard letter, settled here. A writer proposes a new symbol in its return and does not choose the letter. After a rename by script, run `scripts/symbol_check.py` again>

## Displays
| number | what the display defines | chapter | cited in |
<every numbered equation; the Results cite a compared quantity by this number; for a quantity that the code computes, the file and the function, so that a reviewer can compare the two (C19)>

## Figures and tables
| number | what it shows | the one question that it answers | data set (set, material, count) | file | cited first in |
<no two rows have one question; a new row is compared with all others before the item is drawn, also when the user or a co-author asks for it (C20, a rule of the user of 2026-12-28)>
<each subsection of the methods and of the results has at least one figure, table or display here, or the reason why none can carry its content (M47)>
<the data set has a figure of one or two samples with their fields, and its statistics (M53); each result that the aim or a task promises has a figure of its own (M56); a picture that the user makes by hand, such as a screenshot of a program, is marked "by hand"; the file column names the program that draws each figure, and a custom script only with the reason why no specialized program can draw it (C17); the kinds of figures follow `paper-plan.md`, section "The figures to expect">
<the colours, once for all figures: one line for each kind of block, quantity or axis with its colour; without another wish of the user, the set of `common.md`, section 7 (C18)>

## The final model and its components
<the final model in one line: its scheme, its network, its loss, its data; the methods present this model first and the Results show it (M50)>
| component | the choice of the final model | the alternative that the study tried | the metric of each, with its data set | source |
<one row for each component; this is the component table of the Results. A row whose two values come from different data sets or networks says so>

## Facts ledger
| fact or number | value with its unit | data set and condition | source (file and line, or study card) | used in |
|---|---|---|---|---|
<every number that may appear in the paper; a number that is not here does not go into the paper. The number of decimals of each quantity is fixed here, the same for quantities of one physical nature and one order (R4)>
<`scripts/number_trace.py` reads the numbers of each column whose header holds the word "value", with the unit that follows each number in its cell, and only in a table with its separator row. It reads no other column: a number in the column of the condition or of a note is not in the ledger. So keep the header word and the separator row, write each value with its unit in that column, and put each value in the form and with the decimals that the paper prints. A setting stands in the value column in words; its command, option or commit stands in the column of the source, because writers copy the value column into the text (B22)>

## Reasons
| choice | the reason | source |
<what the authors hold; a choice without a row gets the mark [reason: why <choice>?] in the text>

## Limits and uses
- <a limit that the authors accept, and what a reader cannot conclude because of it>
- <a use of the model, with its source in the research record or a cited study>

## Works to cite
<the path of the folder `cards/` that holds one source card for each cited work (`source-card.md`), and the path of the bib file; no work that C21 excludes (`common.md`, section 8). A brief that still holds the older table of this section keeps it until each work has its card>

## Placeholders and open questions
- [XX: ...]
```

## How to fill it

- The structure plan comes before the brief is complete (`paper-plan.md`). The chapters, the displays, the figures and the tables come from the approved plan. Only the user's word puts the line "Approved by the user on <date>." into the brief. A brief for a review, or for a revision that keeps the structure, needs no plan.
- From the sources of the study, not from an earlier draft: the study records, the run table, the results file, the decision record and the work log of the project; a data set that the project keeps closed stays closed.
- For a paper that exists already (a revision or a review), extract the glossary, the notation, the figure list and the numbers from the text first, then confirm the numbers at their sources; a number without a source is listed as an open question.
- The size of each chapter comes from the user. Ask for it when the paper is drafted; a review does not need it.
- The user confirms the aim, the tasks and the novelty before any chapter is drafted.
- A cited work gets its source card when it is first read (`source-card.md`). The cards of a paper that exists already are written at the next reading of each work; no session reads all the cited works only to fill the cards.
