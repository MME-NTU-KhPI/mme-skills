# Installation

There are three ways to install the skills. Each skill folder is complete by itself, so all three give the same rules.

| Way | Where it works | Skill names |
|---|---|---|
| 1. The plugin | Claude Code: terminal, VS Code, desktop app | `mme-skills:paper-writer`, `mme-skills:humanizer` |
| 2. A skill folder | Claude Code, one project or one computer | `paper-writer`, `humanizer` |
| 3. A ZIP file | The claude.ai apps | `paper-writer`, `humanizer` |

## 1. The plugin (Claude Code)

Two commands. The first registers the catalog, the second installs the plugin:

```bash
/plugin marketplace add MME-NTU-KhPI/mme-skills
/plugin install mme-skills@mme-skills
```

If `/plugin` is not available, the Claude desktop app has the same thing as a browser that can be clicked through.

Start a new session after the install.

### Private repository

Claude has to prove who the user is before it can read a private repository. Use the full SSH address instead of the `owner/repo` shorthand:

```bash
/plugin marketplace add git@github.com:MME-NTU-KhPI/mme-skills.git
/plugin install mme-skills@mme-skills
```

SSH is needed rather than HTTPS. Both work when the command is typed, but background refresh turns off git credential helpers, so an HTTPS remote quietly stops receiving updates after the first install. A key loaded in `ssh-agent` keeps working for background pulls.

To pin a branch or tag, append `#` and the ref:

```bash
/plugin marketplace add git@github.com:MME-NTU-KhPI/mme-skills.git#v1.0.0
```

One marketplace can be registered per name, and adding a second under the same name replaces the first.

## 2. A skill folder (Claude Code, no plugin)

Copy the folder of a skill, for example `skills/paper-writer`, to one of two places:

- `<project>/.claude/skills/paper-writer/` for one project;
- `~/.claude/skills/paper-writer/` for all projects on the computer.

Start a new session. The skill has no prefix then: `/paper-writer`.

## 3. A ZIP file (the claude.ai apps)

1. Run `python3 tools/package_skills.py` in a clone of this repository. It checks each skill and writes `dist/paper-writer.zip` and `dist/humanizer.zip`.
2. In the app, turn on code execution and file creation in the settings.
3. Upload each ZIP file in the skills part of the settings.

A chat in the claude.ai apps cannot start an agent. So `paper-writer` plays each of its roles in turn there, and it says that the review was not independent. Give the paper as files in the chat. Keep the structure plan and the paper brief that the skill gives back, and add them to the next chat.

## Reads of the skill files (Claude Code)

`paper-writer` reads its rule files and its role files from its own folder. Claude Code asks before it reads a file outside the project folder. So with the plugin, or with a skill in `~/.claude/skills/`, a question comes at the first read. Allow the read for the whole session.

To remove the question, add one rule to `~/.claude/settings.json`:

```json
{
  "permissions": {
    "allow": ["Read(~/.claude/plugins/**)", "Read(~/.claude/skills/**)"]
  }
}
```

A session with no person (`claude -p`) needs this rule, because nobody can answer the question. A skill inside the project folder needs no rule.

## What was tested

Tested on 2026-12-07 with Claude Code 2.1.331 in sessions with no person, on a synthetic Results chapter with 14 planted defects:

| Check | Result |
|---|---|
| The plugin loads | Two skills. The skill page shows the real path of its folder. |
| The skill as a project folder, review with agents | The session started two roles as the general agent on `opus`, each with its role file. The report held all 14 defects. No role changed a file. |
| The same review with the agent tool turned off | The session played both roles itself, said so, and found all 14 defects. |
| Read of a role file outside the project | Refused without the allow rule. With an absolute form of the rule, the session and a general agent read the file. |
| `tools/package_skills.py` | Both ZIP files pass the documented rules of an upload. |

Not tested: an upload in the claude.ai apps, Cowork, a draft of a whole paper through the roles, and other tools (Codex, Cursor, Gemini CLI). The skills are plain Markdown that follows the open Agent Skills specification, so a copy of a skill folder into the skills directory of another tool should work.
