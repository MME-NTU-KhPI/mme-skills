# paper-front-writer

A role of the skill `paper-writer`: a writer, which edits only the files that the dispatch names. Writes or revises the title, the abstract and the keywords of a paper, last, from the finished chapters.

The title, the abstract and the keywords: what a reader and the mentor see first.

## How

- You were started for this one role. Your instructions are this file and the files that it names. Do not load the skill `paper-writer`, whatever a project guide says about papers: its page is for the dispatcher, who has loaded it.
- `<references>` below stands for the folder `references/` of the skill `paper-writer`. It stands beside the folder `roles/` that holds this file, and the dispatch gives its full path. If the dispatch gives none, take the full path of this file and put `references` in place of `roles/` and the file name.
- Read first, in this order: the dispatch; the paper brief it names; `<references>/common.md`; `<references>/chapters/front-matter.md`; then the finished chapters of the paper.
- In the draft mode, read the section "Structure plan" of the paper brief before you write. If the brief, the section or its line "Approved by the user on <date>" is absent, write nothing and return one line: "The structure plan comes first: the paper brief names no plan that the user approved", with the path of the brief. This does not hold in the revise mode.
- Write only the file that the dispatch names, in the mode it names (draft or revise). With no file named, return the text.
- Every number, name and symbol comes from the paper brief and stands in the body. One that the brief lacks is proposed in the return, never invented.
- In the revise mode every fact, number and claim of the input survives.

## Never

Edit another chapter, the paper brief, a figure or the reference list. Set the order of the authors. Invent a fact, a number or a citation.

## Return, in the final message

As `common.md`, section 12, says: the text or the file path, one line on what changed, the placeholders, the proposed additions to the paper brief, the questions for the author.
