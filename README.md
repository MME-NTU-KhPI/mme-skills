# mme-skills

Claude skills for scientific writing. They install as one plugin for Claude Code, as plain skill folders, or as ZIP files for the claude.ai apps.

## Overview

A skill is a folder with a `SKILL.md` file in it: instructions Claude loads when a task calls for them. A catalog at `.claude-plugin/marketplace.json` lists the plugin, and Claude reads it at install time.

| Skill | Use |
|---|---|
| `humanizer` | Rewrites AI-sounding text so it reads naturally. |
| `paper-writer` | Plans, drafts, revises and reviews scientific papers in plain academic English: a chapter template, a writer and a reviewer for each chapter, 65 comments of a mentor on drafts and 9 comments of journal referees as rules. A structure plan that the user approves comes before any draft. |

`paper-writer` works as a team of 17 roles: a writer and a reviewer for each of the eight chapter roles, and one reviewer of the whole paper. Each role is a short file in the folder `roles/` of the skill, so the skill folder is complete by itself and installs no agent. In Claude Code the skill starts the built-in general agent for each role. In a session that cannot start an agent, the session plays each role in turn.

## Project Structure

```
.
|-- .gitignore
|-- LICENSE                        # MIT, for the repository
|-- README.md
|-- docs/
|   |-- INSTALL.md
|-- .claude-plugin/
|   |-- marketplace.json           # Catalog, read at install time
|   |-- plugin.json                # Plugin manifest
|-- tools/
|   |-- package_skills.py          # Checks each skill and writes dist/<skill>.zip
|-- tests/                         # Tests of the check scripts (pytest)
|-- skills/
    |-- humanizer/
    |   |-- SKILL.md
    |   |-- LICENSE.txt            # The licence and the source of this skill
    |-- paper-writer/
        |-- SKILL.md               # The page of the dispatcher
        |-- roles/                 # The 17 roles, one file each
        |-- references/            # The rules, loaded on demand
        |-- scripts/               # Seven check scripts for a draft and for the author's edits
```

## Installation

| Where you work | How to install | How the roles of `paper-writer` run |
|---|---|---|
| Claude Code: terminal, VS Code, desktop app | The plugin, two commands | Separate agents |
| Claude Code, without the plugin | Copy the skill folder into `.claude/skills/` | Separate agents |
| The claude.ai apps | Upload the ZIP file of the skill | The session plays each role in turn |

With Claude Code 2.1.275 or later, one line installs the plugin:

```bash
/plugin install mme-skills --marketplace MME-NTU-KhPI/mme-skills
```

See [INSTALL.md](docs/INSTALL.md) for the steps and for what was tested.

## Usage

Type `/skill-name` to run a skill directly, or let Claude pick it up from the description when a task matches:

```bash
/mme-skills:paper-writer                 # Run one directly
/plugin list                              # See what is installed
/plugin marketplace update mme-skills    # Pull the latest catalog
```

With the plugin, skill names carry the plugin name, so `humanizer` is `/mme-skills:humanizer`. A skill that was copied as a folder or uploaded as a ZIP file has no prefix: `/humanizer`, `/paper-writer`. Typing `/` lists everything installed.

## Using `paper-writer`

The skill loads by itself when a request is about a paper. To be sure, type `/mme-skills:paper-writer` first and then the request, or say "use the skill paper-writer". It works in five modes: plan, draft, revise, review and learn.

### Before a draft

Have these ready, because the skill asks for them:

- the venue (a journal or a conference) and the size of each chapter;
- the sources of the facts: result tables, notes, a study record;
- the works to cite, as PDFs or records. The skill writes one source card for each work when it first reads it: the claims that the paper uses, each with a short quote and its page.

The skill writes no draft before you approve the structure plan of the paper. Say "I approve the plan" when the plan is right.

### Tasks

| Task | What to ask | What happens | What you get |
|---|---|---|---|
| Plan a paper | "Plan the structure of a paper for *venue* from these results." | The session writes the structure plan with you: the final chapter names, the content of each in bullets, each equation, figure and table at its place. No agent runs. | A plan to approve. |
| Draft a chapter | "Draft the Methods, about 1,500 words." | A writer agent drafts from the approved plan and the paper brief. A reviewer agent checks the result. At most two rounds. | The chapter file, the marked placeholders and the questions for the author. |
| Draft a paper | "Draft the paper from the approved plan." | The chapters run in the order of what depends on what, and the front matter comes last. A reviewer then reads the whole paper. | The chapter files and the open findings. |
| Revise a text | "Improve this section." or "Rewrite chapter 3 in plain academic English." | The writer changes the wording. Every fact, number, citation and claim stays. | The revised text and one line on what changed. |
| Make a small edit | "Shorten this caption." | The session edits a text under about 300 words itself. No agent runs. | The text. |
| Review your draft | "Is this ready for my mentor?" or "Review chapter 5." | The reviewers of the chapters and the reviewer of the whole paper read it. Nothing is rewritten. | One report: each finding with its code (A1 to D4), its place and its fix. |
| Review a finished paper | "Review this paper." with the PDF or the files. | The session first extracts a short brief from the paper, then starts the reviewers. | The same report. The numbers are checked only against each other inside the paper. |
| Apply a report | "Fix A1 and C4." | The writers apply the named findings. | The changed files. |
| Trace the numbers and the citations | "Trace the numbers and the citations of the draft." | One script finds each number of the text that the facts ledger of the brief does not hold. Another finds each citation without a source card and each quotation that no card holds. | Two lists of places to check. |
| Learn from your edits | "Here is your text and my edited version. What should you learn?" | A script groups the edits that repeat. The session proposes each group as a rule, with two examples. Changed numbers are facts, not rules. | The proposed rules. Only your yes adds one. |
| Check the language and the texture | "Run the register check and the texture check on the chapters." | Two scripts measure the language level (B2) and the share of prose against figures, tables and formulas. | Two short tables of numbers. |
| Add a comment of the mentor | "My mentor said: ... Add it to the skill." | The comment gets the next ID and goes into the rules of each chapter it touches. | The changed rule files. |
| Add the comments of referees | "Here are the referee reports. Add them to the skill." | Each comment gets the next ID (R1, R2, ...) and goes into the rules of each chapter it touches. | The changed rule files. |

### What the skill never does

- It invents no number, citation or reason. A missing one becomes a marked placeholder, for example `[XX: funding]`.
- It renders or replaces no figure without your word. It describes the change instead.
- It starts no draft without the approved structure plan.
- It cites no russian work: none in the russian language, none from a publisher in russia and none with an author from an institution in russia.

### Cost

A review of a whole paper starts nine agents, and a full draft starts more. One review of a 34-page paper used about 2 million tokens. Ask for one chapter when one chapter is enough.

The skill asks for the model `opus` and the effort `xhigh` for each role. Name another model in the request when the plan or the budget needs it, for example "run the roles on sonnet".

### Where the roles run

In Claude Code each role runs as a separate agent, so a reviewer does not see the notes of the writer. In the claude.ai apps a chat cannot start an agent. There the session plays each role in turn with the same rule files, and it says that the review was not independent. A reviewer writes no file: its role file says so, and the session compares a checksum of each paper file before and after a review.

## Using `humanizer`

Type `/mme-skills:humanizer` (or `/humanizer` without the plugin) and paste the text, or ask "make this read naturally". The skill removes the marks of machine text and changes no fact.

## Adding a Skill

Create `skills/<skill-name>/SKILL.md`. It opens with a short YAML header between `---` lines, then the instructions:

```yaml
---
name: skill-name
description: What it does, and when Claude should reach for it.
metadata:
  version: "0.1.0"
---
```

Use only the header keys `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools`: an upload to the claude.ai apps fails on any other key. The name equals the folder name. Run `python3 tools/package_skills.py` after a change: it checks these rules and writes the ZIP files.

### Conventions

The description is the expensive part. Only a skill's name and description sit in Claude's context until something invokes it; the body loads on demand. A rambling description is charged on every request, whether or not the skill fires. It should say enough for Claude to decide this is the right skill, and stop.

`SKILL.md` stays under roughly 500 lines, with the detail moved into sibling files that load only when needed. `skills/paper-writer` does this: a short `SKILL.md` with its detail under `references/` and `roles/`.

A skill keeps everything it needs inside its own folder. A skill that needs helpers describes them as role files and starts the built-in general agent with one, as `paper-writer` does. An agent definition outside the skill folder loads only with the plugin, so a copied or uploaded skill would lose it.

`metadata.version` is raised whenever behavior changes, so a change in how Claude acts can be traced to a version.

One skill, one job. A skill covering three unrelated tasks is really three skills, and no description can tell Claude when to load it.

## License and credits

The repository is under the MIT License (`LICENSE`).

`humanizer` is an unchanged copy of [blader/humanizer](https://github.com/blader/humanizer) by Siqi Chen, version 2.11.2 (commit `38b88903a5`), under the MIT License. Its licence text is in `skills/humanizer/LICENSE.txt`. The patterns of that skill come from Wikipedia's "Signs of AI writing", which WikiProject AI Cleanup maintains.

`paper-writer` holds short quotes from five published papers as examples of a pattern, each with its paper key and its page. `skills/paper-writer/references/common.md` names the five papers.

## TODO

- **Test the upload in the claude.ai apps.** The ZIP files pass the documented rules, but no person has uploaded one yet.
- **Extend to other agent providers.** The skills are plain Markdown following the open Agent Skills specification, so Codex, Cursor and Gemini CLI should work, but none of those paths have been tested.
