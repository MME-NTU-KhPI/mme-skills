#!/usr/bin/env python3
"""List every figure and table of a paper, and mark the tables that share values (check C20, 2026-12-28; common.md,
section 7, "One figure, one question").

Usage: python3 -I display_list.py FILE [FILE ...]   (.tex chapter files in reading order; a .md file gives its images
and its pipe tables)

It prints:
  - one line for each figure and table: its number by order (an item without a caption has none), the file and the
    section, the first sentence of the caption;
  - the pairs of tables that share 3 or more values, and at least a third of the values of the smaller table.
    A value is a number with 3 or more digits, so counts such as 1, 2, 4, 8 mark no pair.

The list is the start of the check, not its result: the script sees no picture. Two figures with different captions can
show the same blocks (on one draft, pairs of like captions found 7 of the repeats among 25 marks and missed the two
largest, so the script does not mark them). The reviewer writes beside each line the question that the item answers, and
opens every figure. The numbers follow the order of the files, so they differ from the paper where an appendix or the
placement changes the order.
"""
import re
import sys
from itertools import combinations

FLOAT = re.compile(r"\\begin\{(figure|table|sidewaysfigure|sidewaystable|longtable)(\*?)\}(.*?)\\end\{\1\2\}", re.S)
HEAD = re.compile(r"\\(?:sub)*section\*?\{((?:[^{}]|\{[^{}]*\})*)\}")
NUMBER = re.compile(r"(?<![\w.,])\d[\d,]*(?:\.\d+)?(?![\w])")


def group(t, start):
    """Return the text of the brace group that opens at t[start]."""
    depth = 0
    for i in range(start, len(t)):
        if t[i] in "{}" and t[i - 1] != "\\":
            depth += 1 if t[i] == "{" else -1
            if not depth:
                return t[start + 1:i]
    return t[start + 1:]


def caption(body):
    m = re.search(r"\\caption\*?\s*(?:\[[^\]]*\])?\s*(?=\{)", body)
    return " ".join(group(body, m.end()).split()) if m else ""


def plain(t):
    t = re.sub(r"\\(?:cite\w*|ref|label|eqref)\{[^}]*\}", "", t)
    t = re.sub(r"\$[^$]*\$", " ", t)
    return " ".join(re.sub(r"\\[a-zA-Z]+\*?|[{}~\\]", " ", t).split())


def values(body):
    """The numbers of a table with 3 or more digits, without the caption, the labels and the column settings."""
    cap = re.search(r"\\caption", body)
    if cap:
        body = body.replace(group(body, body.index("{", cap.end())), "", 1)
    body = re.sub(r"\\(?:label|ref|eqref|cite\w*|includegraphics|setlength|begin|vspace)(?:\[[^\]]*\])?\{[^}]*\}", " ",
                  body)
    body = body.replace("{,}", ",").replace("\\,", "")
    out = {n.replace(",", "") for n in NUMBER.findall(re.sub(r"[$&{}\\]", " ", body))}
    return {n for n in out if len(re.sub(r"\D", "", n).lstrip("0")) >= 3}


def tex(t):
    """Yield (kind, section, caption, body) for each figure and table of a .tex text."""
    t = re.sub(r"(?<!\\)%.*", "", t)
    heads = [(m.start(), plain(m.group(1))) for m in HEAD.finditer(t)]
    for m in FLOAT.finditer(t):
        section = [h for at, h in heads if at < m.start()]
        kind = "Figure" if "figure" in m.group(1) else "Table"
        yield kind, section[-1] if section else "-", caption(m.group(3)), m.group(3)


def md(t):
    section, before, table = "-", "", []
    for line in t.splitlines() + [""]:
        if line.startswith("|"):
            table.append(line)
            continue
        if table:
            yield "Table", section, before, "\n".join(table)
            table = []
        image = re.match(r"!\[([^\]]*)\]", line)
        if image:
            yield "Figure", section, image.group(1), ""
        elif re.match(r"#+\s", line):
            section = line.lstrip("# ").strip()
        if line.strip():
            before = line.strip()


def items(files):
    out, count = [], {"Figure": 0, "Table": 0}
    for f in files:
        t = open(f, encoding="utf-8", errors="replace").read()
        for kind, section, cap, body in (tex if f.endswith(".tex") else md)(t):
            numbered = bool(cap) or not f.endswith(".tex")  # LaTeX numbers a figure or a table by its caption
            count[kind] += numbered
            out.append({"name": f"{kind} {count[kind]}" if numbered else f"{kind} without a number", "kind": kind, "file": f.rsplit("/", 1)[-1],
                        "section": section, "caption": cap, "values": values(body) if kind == "Table" else set()})
    return out


def same_values(rows):
    for a, b in combinations([r for r in rows if r["kind"] == "Table"], 2):
        both = a["values"] & b["values"]
        if len(both) >= 3 and 3 * len(both) >= min(len(a["values"]), len(b["values"])):
            yield a, b, sorted(both, key=float)


def main(files):
    rows = items(files)
    print(f"{sum(r['kind'] == 'Figure' for r in rows)} figures and {sum(r['kind'] == 'Table' for r in rows)} tables")
    for r in rows:
        first = re.split(r"(?<=[a-z)])\.\s", plain(r["caption"]) or "(no caption)")[0]
        print(f"- {r['name']} | {r['file']}: {r['section']} | {first}")
    pairs = list(same_values(rows))
    print(f"\nTables that share values ({len(pairs)}):")
    for a, b, both in pairs:
        print(f"- {a['name']} and {b['name']}: {len(both)} shared values, the smaller table has "
              f"{min(len(a['values']), len(b['values']))}: {', '.join(both[:8])}{' ...' if len(both) > 8 else ''}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
