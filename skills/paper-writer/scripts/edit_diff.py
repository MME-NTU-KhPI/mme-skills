#!/usr/bin/env python3
"""Group the edits that an author makes by hand in a text that an agent wrote, so that the repeated edits can become
style rules. The script only counts and shows. It proposes no rule: a rule goes into a style guide only after the
author says yes.

Usage: python3 -I edit_diff.py [--min-count N] [--examples K] [--json OUT.json] AGENT AUTHOR

AGENT is the version that the agent wrote and AUTHOR is the version after the author's edits. Both are files (.tex,
.md, .txt or .docx) or both are folders. For folders the files are paired by relative path, and a file that exists on
one side only is listed and not compared.

What it reads:
  - .docx: word/document.xml, one paragraph for each w:p; the text of w:t and of w:ins, never the text of w:del;
  - .tex: the text after \\begin{document} when it exists; comments (% to the end of the line, not \\%), display math,
    tables, \\label and the arguments of \\ref and \\cite are left out; \\emph, \\textbf, \\caption, \\footnote and the
    section titles keep their text; inline math ($...$) stays one word; a citation becomes the mark [CITE] and is
    ignored by the word diff, so a citation that moves inside a sentence is not an edit;
  - .md and .txt: the prose; headings, list items and paragraphs are separate blocks; code and tables are left out.
The text is split into paragraphs and sentences (no split after e.g., i.e., et al., Fig., Eq., Sec., an initial or a
decimal point). A word is a piece of text between spaces: punctuation stays on its word, so a changed comma is an
edit. Letter case is ignored, and so is the final period of a sentence.

How it compares (each pair of files):
  1. the sentence lists are aligned with difflib; inside a block of changed sentences a sentence pair with a
     word-level similarity of 0.5 or more is one sentence that was edited;
  2. a split (one agent sentence and two to four author sentences with a similarity of 0.7 or more), a join (the
     reverse), a deleted sentence, an added sentence, and a moved sentence (similarity 0.9 or more at another place)
     are told apart from word edits;
  3. each edited pair gives replacements (old words, new words), deletions and insertions at word level; an edit whose
     words are only numbers with their units goes to the number changes and to no style group.

What it prints (plain text; the exit code is 0, and 2 for a bad argument or a file that cannot be read):
  - a header: the files, the sentence counts (unchanged, edited, split, joined, deleted, added, moved), and the style
    signals before and after: words per sentence, the share of sentences over 30 words, the semicolons, the word "we";
  - "Repeated edits": the groups with the count of N or more (default 2), most frequent first, as
    `<count>x <kind>: "<old>" -> "<new>"` with the number of sentences, then up to K examples (default 3) as
    `file:line: agent context => author context`; the changed words stand between << and >>; the line is the line of
    the author sentence (the number of the paragraph for .docx, empty paragraphs not counted), or of the agent
    sentence, marked "(agent line)", when the author has none;
  - "Single edits": the count for each kind in the groups below N, never each edit (N = 1 lists every edit above);
  - "Number changes (facts, not style)": each number that changed, with file:line.
With --json the same data goes to OUT.json, with every example of every group.

A group is a replacement (the pair "old -> new"), a deletion or an insertion of a phrase (lower case), or one of
the five sentence kinds. Example: "in order to compute" -> "to compute" in three sentences is one group, the deletion
of "in order", with the count 3.

Limits: the word edits inside a split or a join are not listed; a citation that is added or removed is not an edit;
a word edit in a moved sentence is listed when the similarity is 0.9 or more and below 1; a single capital letter
before a period is read as an initial unless a common sentence starter follows; with more than 200,000 pairs of
unmatched sentences the search for moved sentences is skipped, and the output says so.
"""
import argparse
import difflib
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
import zlib

EXTS = (".tex", ".md", ".txt", ".docx")
PAIR_RATIO, SPLIT_RATIO, MOVE_RATIO = 0.5, 0.7, 0.9
MAX_RUN = 4
LONG_WORDS = 30
SNIP = 160
MAX_MOVE_PAIRS = 200000
MAX_DOCX = 200 * 1024 * 1024

BREAK, HOLD, SPACE = "\ue004", "\ue003", "\ue002"
MATH_OPEN, MATH_CLOSE = "\ue008", "\ue009"
NOTE_OPEN, NOTE_CLOSE = "\ue006", "\ue007"

K_REP, K_DEL, K_INS = "replacement", "deletion", "insertion"
K_SPLIT, K_JOIN = "split", "join"
K_SDEL, K_SADD, K_MOVE = "deleted sentence", "added sentence", "moved sentence"
KINDS = [K_REP, K_DEL, K_INS, K_SPLIT, K_JOIN, K_SDEL, K_SADD, K_MOVE]
WORD_KINDS = (K_REP, K_DEL, K_INS)


class Problem(Exception):
    """A bad argument or a file that cannot be read (exit code 2)."""


# ---------------------------------------------------------------------------------------------------- reading

COMMENT = re.compile(r"(?<!\\)((?:\\\\)*)%.*$")
NAMED = re.compile(r"\\([A-Za-z@]+)\*?")
PLAIN = re.compile(r"[^\\$~{}]+")
INLINE_TEX = re.compile(r"\$((?:\\.|[^$\\" + BREAK + r"])+)\$", re.S)
INLINE_MD = re.compile(r"(?<![\\$])\$(?=[^\s$])((?:\\.|[^$\\\n])+?)(?<=[^\s\\])\$(?![\d$])")
MATH_REF = re.compile(MATH_OPEN + r"(\d+)" + MATH_CLOSE)
NOTE_REF = re.compile(NOTE_OPEN + r"(\d+)" + NOTE_CLOSE)

DROP_ENVS = {"equation", "align", "alignat", "flalign", "gather", "multline", "eqnarray", "displaymath", "math",
             "split", "tabular", "tabularx", "tabulary", "longtable", "array", "verbatim", "lstlisting", "minted",
             "tikzpicture", "thebibliography", "comment"}
BLOCK_CMDS = {"part", "chapter", "section", "subsection", "subsubsection", "paragraph", "subparagraph", "caption",
              "title"}
REF_CMDS = {"ref", "eqref", "autoref", "cref", "Cref", "pageref", "vref", "nameref"}
CITE_CMD = re.compile(r"^(?:[Cc]ite[A-Za-z]*|(?:paren|text|auto|foot|smart|super)cite[a-z]*)$")
DROP_ARGS = {"vspace", "hspace", "vskip", "hskip", "setlength", "includegraphics", "input", "include", "usepackage",
             "documentclass", "newcommand", "renewcommand", "providecommand", "bibliography", "bibliographystyle",
             "pagestyle", "thispagestyle", "setcounter", "addtocounter", "label", "nocite", "graphicspath",
             "definecolor", "color", "DeclareMathOperator", "newtheorem", "geometry", "hypersetup", "captionsetup",
             "tikzset", "usetikzlibrary", "fontsize", "author", "date"}
ENV_GROUPS = {"minipage": 1, "multicols": 1, "wrapfigure": 2, "wraptable": 2}


def braced(t, i):
    """t[i] is "{": return the text inside the matching braces and the index after the closing brace."""
    depth, k, n = 0, i, len(t)
    while k < n:
        c = t[k]
        if c == "\\":
            k += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return t[i + 1:k], k + 1
        k += 1
    return t[i + 1:], n


def skip_opts(t, i):
    while i < len(t) and t[i] == "[":
        j = t.find("]", i)
        if j < 0:
            break
        i = j + 1
    return i


def vanish(span):
    """The text that stands for a removed span: its line breaks only, so that line numbers stay right."""
    return "\n" * span.count("\n")


class Doc:
    """The marks of one file: inline math, footnote texts, and the LaTeX scanner."""

    def __init__(self):
        self.math, self.notes = [], []

    def token(self, inner):
        self.math.append("$" + re.sub(r"\s+", SPACE, inner.strip()) + "$")
        return MATH_OPEN + str(len(self.math) - 1) + MATH_CLOSE

    def restore(self, s):
        return MATH_REF.sub(lambda m: self.math[int(m.group(1))], s)

    def scan(self, t):
        out, i, n = [], 0, len(t)
        while i < n:
            m = PLAIN.match(t, i)
            if m:
                out.append(m.group())
                i = m.end()
            elif t[i] == "$":
                i = self.dollar(t, i, out)
            elif t[i] == "\\":
                i = self.command(t, i, out)
            elif t[i] == "~":
                out.append(" ")
                i += 1
            else:
                i += 1
        return "".join(out)

    def dollar(self, t, i, out):
        if t.startswith("$$", i):
            j = t.find("$$", i + 2)
            j = len(t) if j < 0 else j + 2
            out.append(BREAK + vanish(t[i:j]) + BREAK)
            return j
        m = INLINE_TEX.match(t, i)
        if not m:
            out.append("$")
            return i + 1
        out.append(self.token(m.group(1)) + vanish(m.group()))
        return m.end()

    def command(self, t, i, out):
        n = len(t)
        m = NAMED.match(t, i)
        if not m:
            c = t[i + 1] if i + 1 < n else ""
            if c == "[":
                j = t.find("\\]", i + 2)
                j = n if j < 0 else j + 2
                out.append(BREAK + vanish(t[i:j]) + BREAK)
                return j
            if c == "(":
                j = t.find("\\)", i + 2)
                if j < 0:
                    return i + 2
                out.append(self.token(t[i + 2:j]) + vanish(t[i:j]))
                return j + 2
            if c and c in "\\ ,;:!":
                out.append(" ")
            elif c and c in "&%$#_{}":
                out.append(c)
            return i + 2
        name, j = m.group(1), m.end()
        if name in ("begin", "end"):
            if j >= n or t[j] != "{":
                out.append(BREAK)
                return j
            env, k = braced(t, j)
            base = env.rstrip("*")
            if name == "begin" and base in DROP_ENVS:
                e = re.compile(r"\\end\{" + re.escape(base) + r"\*?\}").search(t, k)
                k = e.end() if e else n
                out.append(BREAK + vanish(t[i:k]) + BREAK)
                return k
            out.append(BREAK)
            if name == "begin":
                k = skip_opts(t, k)
                for _ in range(ENV_GROUPS.get(base, 0)):
                    if k < n and t[k] == "{":
                        _, k = braced(t, k)
            return k
        if name == "item":
            out.append(BREAK)
            return skip_opts(t, j)
        if name == "par":
            out.append(BREAK)
            return j
        if name in BLOCK_CMDS:
            k = skip_opts(t, j)
            if k < n and t[k] == "{":
                arg, k = braced(t, k)
                out.append(BREAK + self.scan(arg) + BREAK)
            return k
        if name in ("footnote", "footnotetext"):
            k = skip_opts(t, j)
            if k < n and t[k] == "{":
                arg, k = braced(t, k)
                self.notes.append(self.scan(arg))
                out.append(NOTE_OPEN + str(len(self.notes) - 1) + NOTE_CLOSE)
            return k
        if CITE_CMD.match(name) or name in REF_CMDS or name == "url":
            k = skip_opts(t, j)
            if k < n and t[k] == "{":
                _, k2 = braced(t, k)
                mark = " [CITE]" if CITE_CMD.match(name) else " [URL]" if name == "url" else "[REF]"
                out.append(mark + vanish(t[i:k2]))
                return k2
            return k
        if name == "href":
            k = j
            if k < n and t[k] == "{":
                _, k = braced(t, k)
                out.append(vanish(t[i:k]))
            return k
        if name in ("textcolor", "colorbox"):
            if j < n and t[j] == "{":
                _, k = braced(t, j)
                return k
            return j
        if name in DROP_ARGS:
            k = j
            while k < n and t[k] in "[{":
                if t[k] == "[":
                    e = t.find("]", k)
                    if e < 0:
                        break
                    k = e + 1
                else:
                    _, k = braced(t, k)
            out.append(vanish(t[i:k]))
            return k
        if name in ("ldots", "dots", "textellipsis"):
            out.append("...")
        return j


def blocks_from_marked(u, base, ctx):
    """Split the scanned text at the break marks into (text, first line) blocks; footnotes become their own blocks."""
    blocks, line = [], base
    for chunk in u.split(BREAK):
        notes = [(ctx.notes[int(m.group(1))].replace(BREAK, " "), line + chunk.count("\n", 0, m.start()))
                 for m in NOTE_REF.finditer(chunk)]
        blocks.append((NOTE_REF.sub("", chunk), line))
        blocks += [(NOTE_REF.sub("", text), ln) for text, ln in notes]
        line += chunk.count("\n")
    return blocks


def read_text(path):
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            return f.read().replace("\r\n", "\n").replace("\r", "\n")
    except OSError as e:
        raise Problem(f"cannot read {path}: {e.strerror or e}")


def tex_blocks(raw):
    ctx, lines = Doc(), []
    for ln in raw.split("\n"):
        code = COMMENT.sub(r"\1", ln)
        lines.append(BREAK if not ln.strip() else code if code.strip() else HOLD)
    text, base = "\n".join(lines), 1
    m = re.search(r"\\begin\{document\}", text)
    if m:
        base += text.count("\n", 0, m.end())
        text = text[m.end():]
    e = re.search(r"\\end\{document\}", text)
    if e:
        text = text[:e.start()]
    u = ctx.scan(text).replace("``", '"').replace("''", '"')
    return blocks_from_marked(u, base, ctx), ctx


MD_HEAD = re.compile(r"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$")
MD_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")
MD_RULE = re.compile(r"^\s*([-*_])(?:\s*\1){2,}\s*$")


def plain_blocks(raw, md):
    ctx = Doc()
    text = INLINE_MD.sub(lambda m: ctx.token(m.group(1)), raw)
    out, fence = [], False
    for ln in text.split("\n"):
        s = ln.strip()
        head, item = (MD_HEAD.match(ln), MD_ITEM.match(ln)) if md else (None, None)
        if md and s.startswith(("```", "~~~")):
            fence = not fence
            out.append(BREAK)
        elif not s or (md and (fence or s.startswith("|") or MD_RULE.match(ln))):
            out.append(BREAK)
        elif head:
            out.append(BREAK + head.group(1) + BREAK)
        elif item:
            out.append(BREAK + item.group(1))
        elif md:
            out.append(re.sub(r"^\s*>\s?", "", ln))
        else:
            out.append(ln)
    u = "\n".join(out)
    if md:
        u = re.sub(r"<!--.*?-->", lambda m: vanish(m.group()), u, flags=re.S)
        u = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", u)
        u = re.sub(r"\[([^\]\n]+)\]\([^)\n]*\)", r"\1", u)
        u = u.replace("**", "").replace("__", "").replace("`", "")
        u = re.sub(r"(?<![\w*])\*(\S(?:[^*\n]*?\S)?)\*(?![\w*])", r"\1", u)
        u = re.sub(r"(?<![\w_])_(\S(?:[^_\n]*?\S)?)_(?![\w_])", r"\1", u)
    return blocks_from_marked(u, 1, ctx), ctx


W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def para_text(p):
    out, stack = [], [iter(p)]
    while stack:
        for c in stack[-1]:
            tag = c.tag
            if tag == W + "t":
                out.append(c.text or "")
            elif tag in (W + "tab", W + "br", W + "cr"):
                out.append(" ")
            elif tag in (W + "del", W + "delText", W + "moveFrom", W + "p") or tag.endswith("}Fallback"):
                continue
            else:
                stack.append(iter(c))
                break
        else:
            stack.pop()
    return " ".join("".join(out).split())


def docx_blocks(path):
    try:
        with zipfile.ZipFile(path) as z:
            if z.getinfo("word/document.xml").file_size > MAX_DOCX:
                raise Problem(f"{path}: word/document.xml is too large")
            data = z.read("word/document.xml")
    except (OSError, KeyError, EOFError, RuntimeError, NotImplementedError, ValueError, zlib.error,
            zipfile.BadZipFile, zipfile.LargeZipFile) as e:
        raise Problem(f"cannot read {path}: {e}")
    try:
        head = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Problem(f"cannot read {path}: word/document.xml is not UTF-8")
    if "<!ENTITY" in head or "<!DOCTYPE" in head:
        raise Problem(f"cannot read {path}: entity and DOCTYPE declarations are not accepted")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        raise Problem(f"cannot read {path}: {e}")
    ctx, blocks = Doc(), []
    for p in root.iter(W + "p"):
        text = para_text(p)
        if text:
            blocks.append((INLINE_MD.sub(lambda m: ctx.token(m.group(1)), text), len(blocks) + 1))
    return blocks, ctx


# ------------------------------------------------------------------------------------------------ sentences

ABBR = {"e.g.", "i.e.", "al.", "fig.", "figs.", "eq.", "eqs.", "eqn.", "eqns.", "sec.", "secs.", "ref.", "refs.",
        "tab.", "no.", "nos.", "vol.", "vols.", "pp.", "p.", "cf.", "vs.", "approx.", "resp.", "ch.", "chap.",
        "app.", "dr.", "prof.", "mr.", "mrs.", "ms."}
BOUND = re.compile(r"[.!?]+[\"')\]\u201d\u2019]*\s+")
INITIAL = re.compile(r"(?:[A-Z]\.)*[A-Z]")
STARTER = re.compile(r"(?:the|this|that|these|those|we|it|in|if|for|as|then|here|there|a|an|our|its|their|with|when|"
                     r"where|while|since|because|however|also|at|on|by|to|from|each|all|both|no|not|so|thus|hence|"
                     r"therefore|moreover|one|two|let|note|see)\b", re.I)
CITE_MARK = re.compile(r"\s*\[CITE\]")
EMPTY_BRACKETS = re.compile(r"\s*[(\[]\s*[,;]*\s*[)\]]")
TERMINAL = re.compile(r"[.!?]+[\"')\]\u201d\u2019]*$")
QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u00a0": " ", HOLD: " "})
WE = re.compile(r"\bwe\b", re.I)


def split_sentences(text):
    """Return (offset, sentence) pairs; the offset is the place of the first character of the sentence."""
    starts, n = [0], len(text)
    for m in BOUND.finditer(text):
        k = m.end()
        while k < n and text[k] in "\"\u201c(":
            k += 1
        nxt = text[k:k + 1]
        if not (nxt.isupper() or nxt == MATH_OPEN):
            continue
        if m.group()[0] == ".":
            before = text[max(0, m.start() - 40):m.start()].split()
            w = before[-1] if before else ""
            if w.lstrip("([\"'\u201c").lower() + "." in ABBR:
                continue
            if INITIAL.fullmatch(w) and nxt != MATH_OPEN and not STARTER.match(text, k):
                continue
        starts.append(m.end())
    out = []
    for k, s in enumerate(starts):
        seg = text[s:starts[k + 1] if k + 1 < len(starts) else len(text)]
        if seg.strip():
            out.append((s + len(seg) - len(seg.lstrip()), seg.strip()))
    return out


class Sent:
    __slots__ = ("text", "line", "toks", "low", "key")

    def __init__(self, text, line, toks):
        self.text, self.line, self.toks = text, line, toks
        self.low = [t.lower() for t in toks]
        self.key = " ".join(self.low)


def make_sentence(raw, line, ctx):
    text = ctx.restore(" ".join(raw.split()))
    key = EMPTY_BRACKETS.sub("", CITE_MARK.sub("", text))
    key = TERMINAL.sub("", key.strip()).translate(QUOTES)
    if not re.search(r"\w", key):
        return None
    return Sent(show(text), line, key.split())


def read_sentences(path):
    ext = os.path.splitext(path)[1].lower()
    if ext not in EXTS:
        raise Problem(f"{path}: the file type is not supported (use .tex, .md, .txt or .docx)")
    if os.path.isdir(path):
        raise Problem(f"{path} is a folder")
    if ext == ".docx":
        blocks, ctx = docx_blocks(path)
    elif ext == ".tex":
        blocks, ctx = tex_blocks(read_text(path))
    else:
        blocks, ctx = plain_blocks(read_text(path), ext == ".md")
    out = []
    for body, line in blocks:
        body = body.replace(HOLD, " ")
        for off, seg in split_sentences(body):
            s = make_sentence(seg, line + body.count("\n", 0, off), ctx)
            if s:
                out.append(s)
    return out


# ----------------------------------------------------------------------------------------------- comparison

UNITS = {"%", "\u2030", "\u00b0", "\u00b0c", "k", "mm", "cm", "m", "km", "\u00b5m", "um", "nm", "pa", "kpa", "mpa",
         "gpa", "kn", "s", "ms", "h", "min", "hz", "khz", "mhz", "ghz", "kb", "mb", "gb", "tb", "kj", "kw"}
NUMBER = re.compile(r"^[(\[{<>~\u2248\u00b1+\-\u2212\u2013]*\d[\d.,]*(?:[-\u2013\u2212/]\d[\d.,]*)*"
                    r"(?:e[+\-\u2212]?\d+)?"
                    r"(?:%|\u2030|\u00b0[cf]?|[a-z\u00b5\u03bc]{1,3}\d*|\^[+\-\u2212]?\d+|[\u00b2\u00b3])?"
                    r"[)\]}.,;:%]*$")


def is_number_op(old, new):
    words = old + new

    def unit(w):
        return w.strip("()[]{}.,;:") in UNITS
    if all(unit(w) for w in words):
        return bool(old and new)
    return any(NUMBER.match(w) for w in words) and all(NUMBER.match(w) or unit(w) for w in words)


def ratio(x, y, thr):
    if x == y:
        return 1.0
    if not x or not y:
        return 0.0
    sm = difflib.SequenceMatcher(None, x, y, autojunk=False)
    if sm.real_quick_ratio() < thr or sm.quick_ratio() < thr:
        return 0.0
    r = sm.ratio()
    return r if r >= thr else 0.0


def align_block(A, B):
    """Align two lists of changed sentences.

    Return moves (kind, a_from, a_to, b_from, b_to); the kind is pair, split, join, del or add.
    """
    m, n = len(A), len(B)
    band = abs(m - n) + 6
    memo = {}

    def sim(i1, i2, j1, j2, thr):
        key = (i1, i2, j1, j2)
        if key not in memo:
            memo[key] = ratio([w for s in A[i1:i2] for w in s.low], [w for s in B[j1:j2] for w in s.low], thr)
        return memo[key]

    best = {(0, 0): (0.0, None)}
    for i in range(m + 1):
        for j in range(max(0, i - band), min(n, i + band) + 1):
            if i == 0 and j == 0:
                continue
            cand = []
            if i and j and (i - 1, j - 1) in best:
                r = sim(i - 1, i, j - 1, j, PAIR_RATIO)
                if r:
                    cand.append((best[(i - 1, j - 1)][0] + r, ("pair", i - 1, i, j - 1, j)))
            for k in range(2, MAX_RUN + 1):
                if i and j >= k and (i - 1, j - k) in best:
                    r = sim(i - 1, i, j - k, j, SPLIT_RATIO)
                    if r:
                        cand.append((best[(i - 1, j - k)][0] + r, (K_SPLIT, i - 1, i, j - k, j)))
                if i >= k and j and (i - k, j - 1) in best:
                    r = sim(i - k, i, j - 1, j, SPLIT_RATIO)
                    if r:
                        cand.append((best[(i - k, j - 1)][0] + r, (K_JOIN, i - k, i, j - 1, j)))
            if i and (i - 1, j) in best:
                cand.append((best[(i - 1, j)][0], ("del", i - 1, i, j, j)))
            if j and (i, j - 1) in best:
                cand.append((best[(i, j - 1)][0], ("add", i, i, j - 1, j)))
            best[(i, j)] = max(cand, key=lambda c: c[0])
    moves, ij = [], (m, n)
    while ij != (0, 0):
        move = best[ij][1]
        moves.append(move)
        ij = (move[1], move[3])
    return moves[::-1]


def show(s):
    return s.replace(SPACE, " ")


def clip_left(s, n):
    if len(s) <= n:
        return s
    s = s[-n:]
    j = s.find(" ")
    return "\u2026" + (s[j + 1:] if j >= 0 else s)


def clip_right(s, n):
    if len(s) <= n:
        return s
    s = s[:n]
    j = s.rfind(" ")
    return (s[:j] if j >= 0 else s) + "\u2026"


def snippet(toks, i1, i2):
    """About SNIP characters of the sentence around toks[i1:i2]; the changed words stand between << and >>."""
    mid = " ".join(toks[i1:i2])
    room = max(SNIP - len(mid) - 4, 20)
    left = clip_left(" ".join(toks[:i1]), room // 2)
    right = clip_right(" ".join(toks[i2:]), room - room // 2)
    return show(" ".join(x for x in (left, "<<" + mid + ">>", right) if x))


def new_edit(kind, file, a, b, old="", new="", a_ctx=None, b_ctx=None):
    """An edit; a and b are the lists of agent and author sentences that it touches."""
    first = (a or b)[0]
    return {"kind": kind, "old": show(old), "new": show(new), "file": file,
            "agent_line": a[0].line if a else None, "author_line": b[0].line if b else None,
            "agent_sentence": show(" ".join(s.text for s in a)), "author_sentence": show(" ".join(s.text for s in b)),
            "agent_context": a_ctx if a_ctx is not None else clip_right(show(" ".join(s.text for s in a)), SNIP),
            "author_context": b_ctx if b_ctx is not None else clip_right(show(" ".join(s.text for s in b)), SNIP),
            "sid": [file, "a" if a else "b", first.line, first.key]}


def word_edits(file, a, b):
    sm = difflib.SequenceMatcher(None, a.low, b.low, autojunk=False)
    edits, numbers = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        old, new = a.low[i1:i2], b.low[j1:j2]
        kind = {"replace": K_REP, "delete": K_DEL, "insert": K_INS}[tag]
        e = new_edit(kind, file, [a], [b], " ".join(old), " ".join(new),
                     snippet(a.toks, i1, i2), snippet(b.toks, j1, j2))
        (numbers if is_number_op(old, new) else edits).append(e)
    return edits, numbers


def compare_sentences(file, A, B):
    counts = dict.fromkeys(("unchanged", "edited", "split", "joined", "deleted", "added", "moved"), 0)
    edits, numbers, gone, came = [], [], [], []
    sm = difflib.SequenceMatcher(None, [s.key for s in A], [s.key for s in B], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            counts["unchanged"] += i2 - i1
            continue
        a_blk, b_blk = A[i1:i2], B[j1:j2]
        for kind, ai, aj, bi, bj in align_block(a_blk, b_blk):
            if kind == "pair":
                e, nums = word_edits(file, a_blk[ai], b_blk[bi])
                counts["edited"] += 1
                edits += e
                numbers += nums
            elif kind in (K_SPLIT, K_JOIN):
                counts["split" if kind == K_SPLIT else "joined"] += 1
                edits.append(new_edit(kind, file, a_blk[ai:aj], b_blk[bi:bj]))
            elif kind == "del":
                gone.append(a_blk[ai])
            else:
                came.append(b_blk[bi])
    moved_note = None
    if len(gone) * len(came) <= MAX_MOVE_PAIRS:
        used = set()
        for a in list(gone):
            best, pick = 0.0, None
            for k, b in enumerate(came):
                if k not in used:
                    r = ratio(a.low, b.low, MOVE_RATIO)
                    if r > best:
                        best, pick = r, k
            if pick is not None:
                used.add(pick)
                b = came[pick]
                gone.remove(a)
                counts["moved"] += 1
                e = new_edit(K_MOVE, file, [a], [b], b_ctx="(moved here from line %d)" % a.line)
                edits.append(e)
                if best < 1.0:
                    e2, nums = word_edits(file, a, b)
                    edits += e2
                    numbers += nums
        came = [b for k, b in enumerate(came) if k not in used]
    else:
        moved_note = f"{file}: move detection skipped ({len(gone)} deleted and {len(came)} added sentences)"
    counts["deleted"], counts["added"] = len(gone), len(came)
    edits += [new_edit(K_SDEL, file, [a], []) for a in gone] + [new_edit(K_SADD, file, [], [b]) for b in came]
    return counts, edits, numbers, moved_note


def signals(S):
    n = len(S)
    words = [len(s.toks) for s in S]
    return {"sentences": n,
            "words_per_sentence": round(sum(words) / n, 1) if n else None,
            "share_over_30_words": round(100 * sum(w > LONG_WORDS for w in words) / n, 1) if n else None,
            "semicolons": sum(s.text.count(";") for s in S),
            "we": sum(len(WE.findall(s.text)) for s in S)}


def list_files(root):
    found = {}
    for here, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for name in sorted(names):
            if name.lower().endswith(EXTS) and not name.startswith((".", "~$")):
                found[os.path.relpath(os.path.join(here, name), root).replace(os.sep, "/")] = os.path.join(here, name)
    return found


def collect_pairs(agent, author):
    for p in (agent, author):
        if not os.path.exists(p):
            raise Problem(f"cannot read {p}: no such file or folder")
    if os.path.isdir(agent) != os.path.isdir(author):
        raise Problem("AGENT and AUTHOR must be two files or two folders")
    if not os.path.isdir(agent):
        notes = []
        if os.path.splitext(agent)[1].lower() != os.path.splitext(author)[1].lower():
            notes.append("the two files have different formats; markup may show as edits")
        return [(os.path.basename(author), agent, author)], [], notes
    fa, fb = list_files(agent), list_files(author)
    pairs = [(r, fa[r], fb[r]) for r in sorted(fa.keys() & fb.keys())]
    if not pairs:
        raise Problem("no file with the same relative path (.tex, .md, .txt or .docx) in both folders")
    lone = [{"file": r, "status": "only in agent"} for r in sorted(fa.keys() - fb.keys())]
    lone += [{"file": r, "status": "only in author"} for r in sorted(fb.keys() - fa.keys())]
    return pairs, lone, []


def build_groups(edits):
    groups = {}
    for e in edits:
        groups.setdefault((e["kind"], e["old"], e["new"]), []).append(e)
    out = [{"kind": k[0], "old": k[1], "new": k[2], "count": len(v),
            "sentences": len({tuple(e["sid"]) for e in v}), "examples": v} for k, v in groups.items()]
    return sorted(out, key=lambda g: (-g["count"], KINDS.index(g["kind"]), g["old"], g["new"]))


def compare(agent, author):
    pairs, lone, notes = collect_pairs(agent, author)
    total = dict.fromkeys(("unchanged", "edited", "split", "joined", "deleted", "added", "moved"), 0)
    edits, numbers, files, SA, SB = [], [], [], [], []
    for label, pa, pb in pairs:
        A, B = read_sentences(pa), read_sentences(pb)
        counts, e, nums, note = compare_sentences(label, A, B)
        for k in total:
            total[k] += counts[k]
        edits += e
        numbers += nums
        SA += A
        SB += B
        files.append({"file": label, "status": "compared"})
        if note:
            notes.append(note)
    summary = {"agent_sentences": len(SA), "author_sentences": len(SB), **total}
    return {"agent": agent, "author": author, "files": files + lone, "notes": notes, "summary": summary,
            "signals": {"agent": signals(SA), "author": signals(SB)}, "groups": build_groups(edits),
            "numbers": numbers}


# -------------------------------------------------------------------------------------------------- output

def where(e):
    if e["author_line"] is None:
        return f"{e['file']}:{e['agent_line']} (agent line)"
    return f"{e['file']}:{e['author_line']}"


def pct(x):
    return "n/a" if x is None else f"{x:.0f} %"


def render(rep, min_count=2, examples=3):
    s, a, b = rep["summary"], rep["signals"]["agent"], rep["signals"]["author"]
    compared = [f["file"] for f in rep["files"] if f["status"] == "compared"]
    lines = [f"Edit groups: agent {rep['agent']}  ->  author {rep['author']}",
             f"Files compared: {len(compared)}" + "".join(
                 f"; {f['status']}: {f['file']}" for f in rep["files"] if f["status"] != "compared")]
    lines += [f"Note: {n}" for n in rep["notes"]]
    lines += [f"Sentences: agent {s['agent_sentences']}, author {s['author_sentences']}; unchanged {s['unchanged']}, "
              f"edited {s['edited']}, split {s['split']}, joined {s['joined']}, deleted {s['deleted']}, "
              f"added {s['added']}, moved {s['moved']}",
              "Style signals (agent -> author): words per sentence "
              f"{a['words_per_sentence'] if a['words_per_sentence'] is not None else 'n/a'} -> "
              f"{b['words_per_sentence'] if b['words_per_sentence'] is not None else 'n/a'}; "
              f"sentences over {LONG_WORDS} words {pct(a['share_over_30_words'])} -> {pct(b['share_over_30_words'])}; "
              f"semicolons {a['semicolons']} -> {b['semicolons']}; \"we\" {a['we']} -> {b['we']}"]
    rep_groups = [g for g in rep["groups"] if g["count"] >= min_count]
    rest = [g for g in rep["groups"] if g["count"] < min_count]
    lines += ["", f"Repeated edits (count {min_count} or more; {len(rep_groups)} groups):"]
    if not rep_groups:
        lines.append("none")
    for g in rep_groups:
        head = f"{g['count']}\u00d7 {g['kind']}"
        if g["kind"] in WORD_KINDS:
            head += f": \"{g['old']}\" \u2192 \"{g['new']}\""
        lines.append(f"{head}  [in {g['sentences']} sentence{'s' if g['sentences'] != 1 else ''}]")
        seen = set()
        for e in g["examples"]:
            if len(seen) >= examples:
                break
            if tuple(e["sid"]) not in seen:
                seen.add(tuple(e["sid"]))
                lines.append(f"  {where(e)}: {e['agent_context'] or '(none)'} \u21d2 {e['author_context'] or '(none)'}")
    if min_count > 1:
        per = {k: sum(g["count"] for g in rest if g["kind"] == k) for k in KINDS}
        lines += ["", f"Single edits (groups with a count below {min_count}), count for each kind: " +
                  (", ".join(f"{n} {k}" for k, n in per.items() if n) or "none")]
    lines += ["", f"Number changes (facts, not style): {len(rep['numbers'])}"]
    for e in rep["numbers"]:
        lines.append(f"- {where(e)}: {e['old'] or '(none)'} \u2192 {e['new'] or '(none)'}   {e['agent_context']}")
    return "\n".join(lines)


def positive(v):
    try:
        n = int(v)
    except ValueError:
        n = 0
    if n < 1:
        raise argparse.ArgumentTypeError(f"{v!r} is not a whole number of 1 or more")
    return n


def not_negative(v):
    try:
        n = int(v)
    except ValueError:
        n = -1
    if n < 0:
        raise argparse.ArgumentTypeError(f"{v!r} is not a whole number of 0 or more")
    return n


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass
    ap = argparse.ArgumentParser(prog="edit_diff.py", description="Group the author's edits of an agent text.")
    ap.add_argument("agent", metavar="AGENT", help="the agent's version: a file or a folder")
    ap.add_argument("author", metavar="AUTHOR", help="the author's version: a file or a folder")
    ap.add_argument("--min-count", type=positive, default=2, metavar="N", help="smallest count of a repeated edit (2)")
    ap.add_argument("--examples", type=not_negative, default=3, metavar="K", help="examples for each group (3)")
    ap.add_argument("--json", metavar="OUT.json", help="also write the data as JSON")
    args = ap.parse_args(argv)
    try:
        rep = compare(args.agent, args.author)
        if args.json:
            try:
                with open(args.json, "w", encoding="utf-8") as f:
                    json.dump(rep, f, ensure_ascii=False, indent=1)
            except OSError as e:
                raise Problem(f"cannot write {args.json}: {e.strerror or e}")
    except Problem as e:
        print(f"edit_diff: {e}", file=sys.stderr)
        return 2
    print(render(rep, args.min_count, args.examples))
    return 0


if __name__ == "__main__":
    sys.exit(main())
