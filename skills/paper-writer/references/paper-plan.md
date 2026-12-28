# The structure plan

The structure plan is the paper before its text: the chapters and subsections under the names that they carry in the paper, the content of each in bullets, and each equation, figure and table at its place. The main session writes it with the user. The user approves it, and the mentor often reads it before any chapter.

It comes first because a wrong structure costs little in a plan and a whole pass of the team in the text. The mentor's four comments on the structure plan of one paper (M47 to M50, 2026-11-28) merged two chapters, joined the data sections into one and put the final model before its components. Each of them changes whole chapters.

It is not the work plan of the study (the experiments that are left, their order, their cost). Say "the structure plan", so that nobody mixes the two.

## When it is needed

| the request | the plan |
|---|---|
| draft a whole paper | always, before the brief is completed and before any writer runs |
| draft one chapter or one section | when the paper has no approved plan. If the user wants no more, the plan gives every chapter by its heading and the requested chapter in full |
| revise, and chapters move, merge, split or get new names | revise the plan first, and get a new approval |
| revise the style, review, a small edit | no plan: the text exists already |
| "plan the paper", "an outline", "which chapters", "what goes where" | this is the Plan mode itself |

When the user says in the request that the structure is approved or fixed ("the plan is approved, write section 5.2"), that is the user's word. Record it in the brief and go on.

## Where it stands

A file beside the paper brief (`<paper folder>/structure-plan.md`), or the page that the user names, for example a Notion page that the mentor reads. The user edits the plan by hand between your edits. Read it again before each change, and keep what the user changed or deleted.

## What to collect before you write it

1. **The venue** and its limits (pages, words of the abstract). Ask, if the user has not named it.
2. **The chapter names of the venue.** Read the headings of five or more recent papers of the venue, page by page (the user may name a folder with them). A search by pattern misses headings, so read them. Note where the review of the literature and the aim stand, whether the results and the discussion are merged, which chapters are named by their topic, and how the last chapter is named. With no such papers, use the template (`template.md`).
3. **The size** of the whole paper, from the user, and whether the paper has a supplement. The size decides how many sections the paper can hold. Record it in the paper brief, not in the plan.
4. **The final model** in one line, and each component that the study compared with an alternative (M50). Without them the methods and the results cannot be ordered.
5. **The chapters that the user requires**, for example a chapter on the software that made the data.
6. **What exists already.** For each equation, figure and table of an earlier draft: its number there. For each figure outside the draft: whether its image is rendered.

Ask the user for what is missing in one round, with a recommendation for each point.

## The form

These are rules of 2026-11-26, written after a mentor did not accept a plan whose headings only described the content.

- **Headings are final names.** Every heading is the name that the chapter or subsection carries in the paper, with its number. A heading that describes content is a fault: "Aim, tasks and novelty", "Local stresses in polycrystals and the need for many solutions".
- **Bullets, not paragraphs.** Under each heading, bullets say what the section holds. A bullet that names its subject opens with the subject in bold before a colon: "**The method**: ...", "**The data**: ...".
- **Each equation, figure and table stands at its place**, as a nested bullet under the bullet that it serves. It opens in bold with its kind and its state: "**Figure (draft 4)**", "**Equations (draft 9 to 11)**", "**Table (rendered)**", "**Table (new)**", "**Figure (new, optional)**". The state "draft" means that the item stands in the present draft under that number, "rendered" that the image or the table exists outside the draft, and "new" that somebody must make it. One line after the bold lead says what the item shows.
- **No list of figures and tables** at the end of a section, and no empty line such as "Figures and tables: none".
- **Nothing beside the structure.** No block on how to read the plan and no line on the size (both were removed from the plan of one paper). No content of the work log (study names, job numbers, dates of runs). No result number, except one that a decision on the structure needs.

The head of the plan is the working title and the venue. The chapters follow in their order.

A short example of the form:

    ## 3 The surrogate model

    ### 3.1 The final model
    - **The scheme**: one pass of the network and the correction loop around it.
      - **Figure (draft 2)**: the scheme of the model, with the blocks named as in the text.
    - **The input**: the conductivity field and the residual of the heat balance.
      - **Equation (draft 7)**: the residual.
    - **The settings**: the widths, the number of steps and the activation.
      - **Table (new)**: the settings of the final model.

    ### 3.2 Training of the final model
    - **The loss**: the ground-truth term and the energy term.
      - **Equations (draft 8 to 10)**: the two terms and their sum.
    - **The procedure**: the schedule and the stop rule, as numbered steps.

## The figures to expect

A rule of the user of 2026-12-24: the plan names the kinds of images that the paper is expected to have, as far as its size allows. Go through the list with the user. With no page limit, plan every kind whose content the paper has. With a limit, plan group 1, then fill group 2 from the chapters that carry the contribution, and take group 3 last. Small schemes may share one figure as panels (a), (b).

| group | kind of figure | chapter |
|---|---|---|
| 1, every paper | the workflow from the input to the final result, as a flowchart (M54) | methods |
| 1 | one or two samples of the data with their fields (M53) | data |
| 1 | the scheme of the final model or method as a whole (M50) | methods |
| 1 | the main comparison: the metric of the paper against the reference | results |
| 1 | the result itself, beside the reference and their difference (M56) | results |
| 2, with room | the object with its loads or boundary conditions, and its mesh or grid | theory |
| 2 | the method that makes the ground truth, as a flowchart | theory |
| 2 | the program that makes the data, with the settings that the paper uses (M57) | data |
| 2 | the statistics of the data (M53) | data |
| 2 | the way from a raw sample to the input of the model, step by step | data |
| 2 | the data set: how it is made, checked and split, as a flowchart | data |
| 2 | one step or block of the model in detail, with its inputs and outputs | methods |
| 2 | the network by its layers | methods |
| 2 | the training: the parts of the loss, one run as a flowchart, the validation error against the training step | methods |
| 2 | the use of the trained model on a new sample, as a flowchart | methods |
| 2 | the field, or its error, after some steps of an iterative method and of the reference method, on one scale (M56) | results |
| 2 | the error against the time or the cost | results |
| 2 | the application: its steps, its result, and the agreement with the reference | results |
| 3, where the software is a part of the work | UML diagrams: components, classes, sequence, activity | methods |

- A kind without content in the study is left out. The list never asks for a new experiment.
- One picture shows one thing once (C20; a rule of the user, 2026-12-28). A figure that only repeats another figure or a table is not planned. The table names kinds of content, not a number of figures: one figure may cover two kinds, for example the scheme of the whole model with one step in detail, or the workflow with the use of the trained model.
- Beside each planned figure and table, write the one question that it answers. Two items with one question become one item.
- A figure takes the place of the prose that describes the same thing (M47). It does not take over the settings of a table (`common.md`, section 7, C16).
- When an expected kind has content and does not enter the plan, tell the user which one and why.

## The checks before the user sees it

Each answer must be yes. The first four are the mentor's own comments on a plan.

1. **From big to small (M50).** The method chapter presents the final model first: its scheme, its architecture, its training and its settings. The results give the effect of each component in one table, against the alternative that the study tried.
2. **Only the final result (M48).** One kind of content has one section: the creation of the data is one section with one table of the data sets, one or two example samples and the statistics (M53). No section tells the history of the study or a variant that entered no result.
3. **Few chapters (M49).** The results of one model stand in one chapter, and the application of the model is a section of that chapter.
4. **Texture (M47).** Each subsection of the methods and of the results has at least one equation, figure or table as a nested bullet. Settings stand in a table, a procedure in a scheme or in numbered steps, and a compared quantity in a display. The part on the training opens with the whole objective as one display (M52). The data section has a figure of example samples with their fields (M53). Each result that the aim or a task promises has a figure of its own, beside the figure of its agreement with a reference (M56). The figures follow the list "The figures to expect" as far as the size allows.
5. **The names.** Every heading can stand in the paper as it is, and the names follow the papers of the venue or the template.
6. **The tasks.** The aim, the tasks and the novelty have their place. Each task has a section of the results that answers it (`chapters/problem-statement.md`, `chapters/conclusions.md`). The Introduction names the practical use of the result and its field of application (R1).
7. **The order.** A section needs only what the sections before it define (`common.md`, section 4).
8. **The items exist.** Each item marked "draft" or "rendered" exists under that number or in that file. Each item marked "new" has its data in the record of the study. No figure is rendered for a plan without the user's word.
9. **The size.** The sections fit the size that the user gave. A paper that is too long loses sections in the plan, not sentences in the text.
10. **The letters.** Where the paper joins two fields, the plan lists the letters that both fields use and gives each to one meaning (C3, a rule of the user of 2026-12-14).

11. **No repeats (C20).** Each figure and each table of the plan answers one question that no other item answers (M58). Compare all pairs, also a scheme with a UML diagram, and a table with the figure of its values. A chapter with three or more schemes says what each adds to the one before.
12. **The symbols and the headings.** A paper with more than about 15 symbols has a table of symbols before the Introduction or at the place of the venue (M59), and each quantity has the usual letter of its field (M60). No subsection is planned for a few sentences, and each heading names what its section shows or evaluates (M63).

A figure or a table that is added after the approval passes check 11 again before it is drawn, also when the user asked for it.

Report to the user each check that fails and that you cannot repair without a decision.

## The approval

Show the plan to the user, and ask for the approval in plain words. The user may show it to the mentor first. Only the user's word approves a plan. Your own check does not, and neither does the silence of the user.

The paper brief records the state in its section "Structure plan": the place of the plan, and then one of two lines.

    Approved by the user on <date>.
    Not approved yet.

Write the first line only after the user's word, with the date of that word. A writer agent that is dispatched in the draft mode reads this section. Without the first line it writes nothing and returns "The structure plan comes first". When that happens, do not dispatch the writer again and do not write the line yourself: finish the plan, or ask the user to approve the one that exists.

A change of the structure after the approval makes a new version of the plan. Set the line back to "Not approved yet" until the user approves the new version.

A comment of the mentor on a plan goes the way of every comment of the mentor (`SKILL.md`, "Maintenance"), and its check joins the list above.

## From the plan to the brief

After the approval, fill the paper brief from the plan:

- "Chapters": one row for each chapter of the plan, with its role, its file and its size.
- "Displays" and "Figures and tables": one row for each nested bullet of the plan.
- "The final model and its components": from the method chapter and the component table of the plan.
- The glossary and the notation: each name and symbol that the plan uses.

The agents read the brief, not the plan. When the two disagree, the approved plan is right: correct the brief.
