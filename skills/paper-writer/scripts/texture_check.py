#!/usr/bin/env python3
"""Measure the texture of a paper text: how much of it is figures, tables and displayed formulas, and how much is
prose (the rule "less text, more figures, formulas and tables", M47, 2026-11-28; common.md, section 2, "Texture").

Usage: python3 -I texture_check.py FILE [FILE ...]   (.tex chapter files; a .md file counts images, tables and $$)

It prints, for all files together and for each file:
  - the prose words (captions, table bodies and displays left out);
  - the numbers of figures, tables and displays, and the prose words for each such item;
  - the longest run of prose words with no figure, table or display in it;
then every subsection that holds 250 or more prose words and no item, so that a writer can see where a table, a
scheme or a formula could carry the content.

Reference values, measured with this script on the eight chapter files of a journal draft of 2026-11-20 (64 pages,
which its author called "already huge"): 25,421 prose words, 6 figures, 12 tables and 31 displays, 519 prose words
for each item (the Methods 310, the Results 533, the Discussion 2,183). The abstract, the Introduction, the review
and the Conclusions held no item. The longest run of prose with no item had 3,957 words, from the abstract into the
Problem statement, and 12 subsections had 250 or more prose words and no item.
The numbers are a check, not a target to game: an item is added because it carries content that the prose now
carries, and the count follows.
"""
import re
import sys

ITEM = re.compile(r"\\begin\{(figure\*?|table\*?|sidewaystable|longtable|equation\*?|align\*?|multline\*?|gather\*?)\}"
                  r"(.*?)\\end\{\1\}", re.S)
KIND = {"figure": "figures", "table": "tables", "sidewaystable": "tables", "longtable": "tables"}
HEAD = re.compile(r"\\(?:sub)*section\*?\{((?:[^{}]|\{[^{}]*\})*)\}")
MARK = "\x00"


def words(t, comments=True):
    if comments:                               # a % starts a comment in .tex only
        t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\$[^$]*\$", "X", t)
    t = re.sub(r"\\(cite|ref|label|eqref|citep|citet)\{[^}]*\}", "", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", t)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,-]*", t))


def tex(t):
    """Return the list of (heading, prose words, items) of a .tex text and its item counts."""
    counts = {"figures": 0, "tables": 0, "displays": 0}

    def mark(m):
        counts[KIND.get(m.group(1).rstrip("*"), "displays")] += 1
        return MARK
    t = ITEM.sub(mark, re.sub(r"(?<!\\)%.*", "", t))
    t, n = re.subn(r"\\\[.*?\\\]", MARK, t, flags=re.S)
    counts["displays"] += n
    parts = HEAD.split(t)
    secs = [("(before the first heading)", parts[0])] + list(zip(parts[1::2], parts[2::2]))
    return [(re.sub(r"\\[a-zA-Z]+|[{}]", "", h).strip(), [words(x) for x in body.split(MARK)]) for h, body in secs], counts


def md(t):
    counts = {"figures": len(re.findall(r"^!\[|<image ", t, flags=re.M)),
              "tables": len(re.findall(r"(?:^\|.*\n)+", t, flags=re.M)),
              "displays": len(re.findall(r"^\$\$\s*$", t, flags=re.M)) // 2}
    t = re.sub(r"^\$\$\s*$.*?^\$\$\s*$|(?:^\|[^\n]*\n)+|^!\[[^\n]*$", MARK, t, flags=re.M | re.S)
    parts = re.split(r"^#+\s+(.*)$", t, flags=re.M)
    secs = [("(before the first heading)", parts[0])] + list(zip(parts[1::2], parts[2::2]))
    return [(h.strip(), [words(x, comments=False) for x in body.split(MARK)]) for h, body in secs], counts


def line(name, secs, c):
    runs, cur = [], 0
    for _, chunks in secs:                     # a run of prose goes on across a heading
        for i, w in enumerate(chunks):
            if i:
                runs.append(cur)
                cur = 0
            cur += w
    runs.append(cur)
    prose, items = sum(runs), sum(c.values())
    per = f"{prose / items:.0f}" if items else "no item"
    return (f"{name}: {prose} prose words; {c['figures']} figures, {c['tables']} tables, {c['displays']} displays; "
            f"prose words for each item {per}; longest run of prose with no item {max(runs)} words")


def main(files):
    rows, bare, total, every = [], [], {"figures": 0, "tables": 0, "displays": 0}, []
    for f in files:
        t = open(f, encoding="utf-8", errors="replace").read()
        secs, c = tex(t) if f.endswith(".tex") else md(t)
        rows.append(line(f, secs, c))
        every += secs
        for k in total:
            total[k] += c[k]
        bare += [(sum(ch), f.rsplit("/", 1)[-1], h) for h, ch in secs if len(ch) == 1 and sum(ch) >= 250]
    print(line("ALL", every, total))
    print("\n".join(rows))
    print(f"\nSubsections with 250 or more prose words and no figure, table or display ({len(bare)}):")
    for w, f, h in sorted(bare, reverse=True):
        print(f"- {w} words: {f}: {h}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
