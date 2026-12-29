---
name: paper-writer
description: >-
  Plan, draft, revise and review scientific papers in plain academic English: a fixed chapter template, a reason
  for every choice, evidence for every claim, and a writer and a reviewer for each chapter. The examples come from
  computational mechanics and machine learning, and the rules hold for any research or conference paper. Use it
  whenever the user plans or outlines a paper or its structure, writes, rewrites, shortens, polishes or checks any
  part of a research or conference paper (title, abstract, introduction, literature review, problem statement,
  methods, results, discussion, conclusions, captions, references), asks for a review of a chapter or of the
  whole paper, mentions a mentor, a supervisor or a referee, names a venue such as HAIT, CEUR, Springer LNCS,
  MDPI or Visnyk, or asks whether a draft is ready to show. Use it even if the user only pastes a section and
  says "improve this".
metadata:
  version: "0.18.0"
---

# Paper writer

This skill writes scientific papers that a mentor and a referee accept. In this skill, the mentor is the senior reader of a draft: a supervisor, a senior co-author or an internal reviewer. The rules come from five published papers that serve as models, a chapter template, the evidence rules of `claude-scientific-writer:scientific-writing`, the dated rules of this skill, 65 comments of a mentor on drafts (`references/mentor-comments.md`, M1 to M65, dated and quotable by ID) and 9 comments of 2 journal referees on a submitted paper (`references/referee-comments.md`, R1 to R9). The examples come from computational mechanics and machine learning, and the rules hold for other fields. Papers are in English, in a plain academic register: exact and impersonal, but understood on the first read, neither a blog nor a treatise (M45; `references/common.md`, section 5, "Register"). The grammar and the general words stay inside level B2 of the CEFR, and the terms of the field are exempt (M46; section 5, "Level B2"). A paper goes from big to small: the methods present the final model first, and one table of the results gives the effect of each of its components (M50). Figures, formulas and tables carry what they can, and a section shows only the final result (M47, M48; `references/common.md`, section 2).

One session cannot hold every rule of every chapter at once, and it cannot review its own text. So the work is split. You, the main session, are the dispatcher: you keep the paper brief, start the roles, merge their reports and talk to the user. Everything lives in this skill: the rules in `references/`, and one short file for each role in `roles/`. No agent definition is installed anywhere. A role runs as the built-in general agent of the session, which you start with the role file ("How to start a role").

The folder of this skill is `${CLAUDE_SKILL_DIR}`. If that text shows no real path here, the folder is the one that holds this page: the session names it as the base directory of the skill when the skill loads. Each path on this page (`references/`, `roles/`, `scripts/`) starts in that folder.

This page is for the main session only. An agent that was started for one role does not use it: its instructions are its role file, `references/common.md` and its brief.

## The team

| chapter | brief (in `references/chapters/`) | writer | reviewer |
|---|---|---|---|
| title, abstract, keywords | `front-matter.md` | `paper-front-writer` | `paper-front-reviewer` |
| Introduction | `introduction.md` | `paper-introduction-writer` | `paper-introduction-reviewer` |
| Literature review (a chapter, or paragraphs inside the Introduction) | `literature-review.md` | `paper-literature-writer` | `paper-literature-reviewer` |
| Problem statement | `problem-statement.md` | `paper-problem-writer` | `paper-problem-reviewer` |
| Methods (one to three chapters) | `methods.md`, with `reasoned-decisions.md` | `paper-methods-writer` | `paper-methods-reviewer` |
| Results | `results.md` | `paper-results-writer` | `paper-results-reviewer` |
| Discussion (when it is a chapter of its own) | `discussion.md` | `paper-discussion-writer` | `paper-discussion-reviewer` |
| Conclusions | `conclusions.md` | `paper-conclusions-writer` | `paper-conclusions-reviewer` |
| the whole paper | `../whole-paper.md` | | `paper-whole-reviewer` |

Each name in the table is a role, and its file is `roles/<name>.md`. Every role reads `references/common.md` first (evidence, voice and language, figures and tables, references, venues, the common checks, the form of a return), then its brief. `references/template.md` holds the chapter order, the chapter template and the survey of the chapters in 12 reference papers. `references/review-checklist.md` is the index of the review codes (A1 to D4) and the form of the merged report. `references/paper-plan.md` holds the form of the structure plan, its checks and its approval. `references/source-card.md` holds the form of a source card, which records once what a cited work says, with a quote and its page.

## Choose the mode

- **Plan**: fix the structure of a paper before its text: the chapters and subsections under their final names, the content of each in bullets, and each equation, figure and table at its place.
- **Draft**: write a chapter or a whole paper from results, notes or a study record.
- **Revise**: rewrite an existing draft into the style of this skill without changing any fact, number, citation or claim.
- **Review**: check a draft the way the mentor will read it, and report the fixes before the mentor sees it.
- **Learn**: compare a text as it was handed to the author with the same text after the author's hand edits, and propose the edits that repeat as rules of the user.

A pasted section with "improve this" is a revision; "is this ready for my mentor?" is a review. "Learn from my edits" or "what did I change in your text?" is a lesson. A request for an outline, for the chapters of a paper or for "what goes where" is a plan. A request to draft a paper, or a chapter of a paper that has no approved structure plan, starts with the plan. If the request fits two modes, ask which one.

## The structure plan comes first

A wrong structure costs little in a plan and a whole pass of the team in the text: the mentor's comments on the structure plan of one paper (M47 to M50) each changed whole chapters. So no draft starts before the user approves the structure plan of the paper. `references/paper-plan.md` gives what to collect first, the form of the plan (the rules of 2026-11-26), its checks and the approval. You write the plan with the user yourself, as you write the paper brief. No agent writes it, because a plan is a chain of decisions of the author. After the user's word, record the place of the plan and the date of the approval in the paper brief, section "Structure plan".

The gate has two sides. Yours: in the Draft mode, read that section of the brief before you start a writer, and without the approval line switch to the Plan mode and tell the user why. The writers': each writer reads the same section in the draft mode, as its role file says, and without the line it writes nothing and returns "The structure plan comes first". When a writer returns this, do not dispatch it again and do not write the line yourself: finish the plan, or ask the user to approve the one that exists. The gate does not hold for a revision that keeps the structure, for a review or for a small edit. A revision that moves, merges, splits or renames chapters starts with a revised plan and a new approval.

## The paper brief comes before any agent

Chapter agents work apart and do not see each other's text. Everything that two chapters must share (the aim and the tasks, the names, the symbols, the figure list, every number with its source) therefore stands in one file, the paper brief, before any agent runs. `references/paper-brief.md` gives its form and how to fill it. Collect the facts and their sources before any writing, and list what is missing. The chapters, the displays, the figures and the tables of the brief come from the approved structure plan. Name the final model and the table of its components in the brief before the methods or the results are drafted (M50). Ask for the venue if the user has not named it. Write the brief with the user, ask the user for the size of each chapter when a chapter is drafted, follow the chapter template unless the venue merges or renames them, and keep the brief current: only you change it, and you add what an agent proposes after you have checked it. For a review of a chapter or of a whole paper that has no brief, for example a finished paper or a paper of another author, extract a short brief from the text first: the aim and the tasks as the paper states them, the glossary, the notation, the list of figures and tables, and the numbers with their places. Write in that brief that it comes from the paper itself and not from the sources. A reviewer then checks the numbers against each other inside the paper and lists the sources as not checked.

## The pipelines

**A small edit** (a paragraph or a caption, under about 300 words). Do it yourself: read `common.md` and the chapter's brief, edit, check with section 5 of the brief. Two agents for one paragraph cost more than they find.

**Plan.** Follow `references/paper-plan.md`. Collect the venue, the chapter names of its papers, the size, the final model with its components, the chapters that the user requires and the state of each equation, figure and table. Write the plan in its form at the place that the user names, check it with the list of that file, and show it to the user with the checks that failed. After the user's approval, record it in the brief and fill the chapter, display and figure tables of the brief from it. No agent runs in this mode.

**Draft a chapter.** Read the section "Structure plan" of the brief: without the approval line, the Plan mode comes first. Make sure the brief holds what the chapter needs. Start the writer. Start the reviewer on the result. Send the findings that need no decision of the author back to the writer. Stop after two rounds: the open findings, the placeholders and the questions go to the user.

**Draft a paper.** The approved structure plan; the brief; then, in the order of what depends on what: the Problem statement and the Methods; the Results; the Discussion, the Introduction and the literature review; the Conclusions; the front matter last. Chapters of one step run in parallel when each has its own file. When the review stands inside the Introduction, the Introduction writer runs first, and the literature writer then writes the paragraphs that the dispatch names, so that two writers never edit one file at once. Each chapter runs as above. Then assemble the paper yourself. Number the citations in the order of their first appearance and write the reference list from the source cards and the bib file that the brief names, each entry checked at its source, and none that C21 excludes (`references/common.md`, section 8: no russian works). Write the end matter (the acknowledgment, the funding line, the declarations of the venue) only from facts that the user gives, with a marked placeholder for each missing one; never fill in the project title or its number from an earlier paper. Then run the two trace scripts on all chapter files ("The trace scripts" below). Send an untraced number to the writer of its chapter, or add it to the facts ledger after you have found it at its source. For a citation without a card, write the card when you check its entry at its source, with the reading that the writer gave in its return. Send a quotation that no card holds to the writer that cited it, for the quote and its page. Then start `paper-whole-reviewer` with the two outputs, route each of its findings to its owner, and give the numbers to `verifier-numeric` where the project has that agent: it checks the facts ledger against the sources, and each number that the script lists as untraced, rounded or of another unit. Make the last pass over the changed prose with the pattern list of the skill `humanizer`, in the impersonal voice. Before you hand the paper over, run `python3 -I scripts/register_check.py` on all chapter files, and send a chapter that is above the register targets of B18, or that holds a build or a general word above level B2 (B19), back to its writer (M45, M46). Run `python3 -I scripts/texture_check.py` on the same files, and send back a chapter whose subsections hold prose alone where a table, a scheme or a display could carry the content (B20; M47). Run `python3 -I scripts/display_list.py` on the same files, write beside each figure and table the one question that it answers, and compare the items in pairs, because a paper that is drafted chapter by chapter gathers figures and tables that repeat each other (C20, a rule of the user of 2026-12-28; M58). Run `python3 -I scripts/symbol_check.py` on the chapter and supplement files, read the line of each letter that has more than one form, and send a letter with two meanings back to the writer of the chapter that added it (C3, a rule of the user of 2026-12-14).

**Revise.** The chapter's writer in the revise mode: every fact, number, citation and claim of the input survives, and the return lists them. A citation that C21 excludes (no russian works) comes back with a proposed replacement, and you ask the user. The structure changes only if the user asks or the template clearly requires it. A change of the structure goes through the plan: revise the plan, get the user's approval, then dispatch. Then its reviewer. When more than one chapter changed, the whole-paper reviewer.

**Review.** When the paper has no brief, extract one from the text first ("The paper brief comes before any agent"). Run the trace scripts first ("The trace scripts" below): `cite_check.py` always, and `number_trace.py` only when the brief has a facts ledger from the sources, because against a brief extracted from the paper every number traces to itself. Start, in parallel, the reviewers of the chapters that the paper has and `paper-whole-reviewer`. Run `python3 -I scripts/display_list.py` on the chapter files, and give its output to the whole-paper reviewer (C20). Give the output of `number_trace.py` to the results reviewer and to the whole-paper reviewer, and the claims list of `cite_check.py` with the cards folder to the literature reviewer. Merge their reports into one in the form of `review-checklist.md`: A first, repeats grouped, each place with its chapter. Nothing is rewritten unless the user asks.

**Learn.** Get the two versions of one text: as it was handed to the author, and after the author's hand edits. The first is the copy that "What goes to the user" keeps; without it, use two commits (`git show <commit>:<file>`) or two Word files. Between the two versions, no agent and no other person may have changed the text: check the work log of the project, because a pass of a writer between them teaches the agents' own fixes as rules of the user. Save the two versions as files outside the paper, and run `python3 -I scripts/edit_diff.py <writer version> <author version>`. Read its groups of repeated edits, and drop a group that one sentence or one fact explains. Write each group that is left as a general rule in one sentence, show it to the user with two of its examples, and ask in one question which rules go in. Only the user's yes adds a rule, by "The user gives a new rule for papers" (Maintenance). A changed number is a fact, never a rule: it goes to the facts ledger after you have found it at its source, else to the user as a question. The edits of another person, for example a co-author, are not rules of the user: ask the user what to do with them. No agent runs in this mode.

## The trace scripts

Two scripts trace the numbers and the citations of a paper to their sources before any reviewer reads it. They find candidates; they decide nothing, and a reviewer reads each listed place before it becomes a finding. Save each output beside the brief, outside the paper.

- `python3 -I scripts/number_trace.py --facts <file> [--facts <file> ...] <chapter files>`, with one `--facts` for each file that holds the facts ledger (the brief, or the files that it names), lists each number of the text that no value of the facts ledger holds, each number that a ledger value holds with another unit, and each number that equals a ledger value only after rounding. Run it when the brief has a facts ledger from the sources; a brief that was extracted from the paper itself has no ledger to trace against.
- `python3 -I scripts/cite_check.py --cards <cards folder> --bib <bib file> --claims <claims file> <chapter files>` lists each citation key without a source card or without a bib entry, each citation that rests on a card read at metadata, each card whose origin C21 excludes, and each direct quotation of six words or more that no card holds. The claims file pairs each sentence with a citation with the claims of its cards, for the first 200 such sentences. The script reads citation keys only (`\cite{key}`, `[@key]`): a text with typed numbers such as [12], for example a finished paper or a Word file, shows no citation, so check C2 there by hand, and run the script on a draft before its keys become numbers. When the cards of a paper are not written yet, the keys without a card are the list for their next reading, not findings.

## How to start a role

Start the built-in general agent of the session for each role (in Claude Code its type is `general-purpose`). Do not look for an agent with the name of the role: none is installed. When the tool takes a model and an effort, ask for the model `opus` and the effort `xhigh`, unless the user or the guide of the project names others. If the start fails with that model, start the role with no model named, and tell the user which model ran.

The roles read files in the folder of this skill. When that folder stands outside the project folder, the session asks the user to allow the read. Before the first start, tell the user that this request comes and that one answer for the whole session is enough.

The start message names:

- the role file with its full path, which is the folder of this skill with `/roles/<name>.md` added, and the order to read that file first and to follow it as the instructions of the agent;
- the full path of the folder `references/` of this skill;
- the mode;
- the path of the paper brief;
- the file of the chapter (or the pasted text) and, for the whole-paper reviewer, the files in reading order or the built PDF;
- the venue, and the size for a draft;
- where they exist: the cards folder (for the literature writer), the outputs of the trace scripts with the claims file (for the reviewers, as "Review" says), and the code that computed the numbered displays (for the reviewers of the problem statement, the methods and the results, check C19);
- what the role may write: a writer edits only its own chapter file, the literature writer also the cards of the works it reads, and a reviewer writes nothing.

Give a reviewer the chapter, the brief and the files that its role file names (the body for the front matter, the Results for the Discussion, the earlier chapters for the Conclusions), never the writer's notes or your own opinion of the text: it must judge what the mentor will see. No tool limit stops a reviewer that writes, so guard the files yourself: where the session has a shell, record a checksum of each paper file before the reviewers start, compare after they return, and tell the user about a file that changed. An agent cannot start another agent, so every step returns to you. Start roles that do not depend on each other in one message. Do not render or replace a figure without the user's word; describe the change instead.

**Repeats of figures and tables (C20).** Two rules of the user of 2026-12-28 bind you, because a paper once reached the mentor with the same step of the method in several figures:

- *Before a figure or a table is added* after the approval of the plan, compare it with every row of the figure list in the brief, also when the user or a co-author asks for it. If a row already answers its question, propose to put the new content into that item.
- *A dispatch never excludes repeats.* Do not tell a reviewer that the figures are decided, and do not leave check C20 out of a review to save time. The user decides on each repeat that is found.

For the merge, follow `common.md`, section 7: the list "fact, new place", then one picture for each merge with the old items above and the new variants below. The paper changes after the user's choice.

## In a session without an agent tool

Some sessions cannot start an agent, for example a chat in the claude.ai apps. There, play each role yourself, one at a time, with the same files: read the role file, `common.md` and the chapter's brief, write, then make a separate review pass with the role file of the reviewer and section 5 of the brief, and say that the review was not independent. Take a whole paper chapter by chapter, so that one brief is in work at a time. This holds for the main session only; an agent that was started for a role never plays another role. The gate of the structure plan holds here too: without the approval line in the brief, write no draft. Where the session keeps no files between chats, write the structure plan and the paper brief as files, give them to the user at the end, and ask for them at the start of the next chat.

## What goes to the user

For a draft or a revision: the text, or the path of the edited file, with one line on what changed, then the placeholders and the questions for the author. Do not repeat unchanged text or paste a list of edits. When you hand a chapter over, copy its file as it stands then, after the last pass of an agent or of your own, into a folder `versions/<date>/` beside the brief, outside the paper. Nobody edits that copy: the Learn mode compares it with the author's later text. For a review: the merged report. In both: every finding that rests on a comment of the mentor carries its ID and date.

## Precedence

Facts and the evidence rules come first; then the comments of the mentor and of the referees; then the user's own rules; then the format of the venue; then the style of the model papers (`common.md`, section 1). If a comment and a rule of the user conflict, say so and let the user decide.

## Other skills

- `humanizer` (it stands beside this skill in its repository; a session lists it as `humanizer`, `mme-skills:humanizer` or `anthropic-skills:humanizer`): its pattern list for the final pass over prose that goes out under the author's name. Keep the impersonal voice; the model papers are the writer's sample that the humanizer says to follow.
- `claude-scientific-writer:scientific-writing`: the full evidence workflow (claim and source registries, consistency manifests, linters) when the user asks for it.
- `claude-scientific-writer:peer-review`: a referee-style review for a journal; this skill's review is the mentor's view.
- `claude-scientific-writer:venue-templates`: the exact format rules of a venue.

Each of these is optional. When the session lacks one, go on without it and say so.

## Maintenance

A rule stands in `common.md` when it holds for every chapter, and in the brief of each chapter that needs it. The table "Where each comment lives now" in `references/mentor-comments.md` lists every home of every comment, so a change is made in each home that the table lists.

- **The mentor comments on a draft.** Add each comment to `references/mentor-comments.md` under its date, in general form, with the next free ID and the paper-specific part left out. Then put the rule into the brief of each chapter it touches (sections 4 and 5), or into `common.md` when it holds for every chapter, and cite the ID there. Add the comment with its homes to the table in `mentor-comments.md`, its date to the date line of `common.md`, and the ID to the row of its code in `review-checklist.md`, or a new code when no row fits.
- **A referee comments on a submitted paper.** Do as for a comment of the mentor, in `references/referee-comments.md`, with the next free ID (R1, R2, ...) and its own table of homes. Leave out the names of the authors, the title and the journal.
- **The user gives a new rule for papers.** Put it into the brief it touches or into `common.md`, with its date, marked as a rule of the user.
- **The user approves a rule from the Learn mode.** Do as for a new rule of the user, and add "from the user's edits" to its date.
- **The user adds a model paper.** Extract its text (`pdftotext <file> -`), read it against `common.md` and the briefs, and add a feature only if it also holds in the earlier papers or the user confirms it; note which paper it comes from. Add its defects to `common.md`, section 10, without the name of the paper, and its chapters to the survey in `template.md`. Keep each example short (at most 25 words) and check it against the text.
- **A chapter role changes.** Change the brief, the row of the table above and the two role files together.
- **The user gives a rule for the form of a structure plan.** Put it into `references/paper-plan.md`, section "The form", with its date. A comment of the mentor on a plan goes the way of every comment, and its check also joins the list of that file.
- **The sentence of the gate changes.** The eight writer role files carry the same sentence on the structure plan, and `references/paper-plan.md` and `references/paper-brief.md` quote the approval line. Change them together.
