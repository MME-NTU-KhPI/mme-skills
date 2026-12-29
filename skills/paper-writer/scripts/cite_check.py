#!/usr/bin/env python3
"""Check that every work a paper cites has a source card, and that the citations and the direct quotes of the paper agree
with the cards. It also writes a claims list for the literature reviewer. An agent reviewer still judges each claim.

Usage: python3 -I cite_check.py --cards DIR [--bib FILE.bib] [--claims OUT.md] TEXT [TEXT ...]
  TEXT     .tex, .md, .txt or .docx (.docx: the text of word/document.xml, tracked deletions left out; the line is the
           number of the paragraph)
  --cards  a folder with one markdown file for each cited work, <key>.md (README.md and names that start with _ are skipped):

      # <key>
      Reference: <authors, year, title, venue>
      DOI: <doi or "none">
      Read at: <full text | abstract | metadata>
      Read on: <YYYY-MM-DD>
      Origin: <the country of the publisher; the country of each affiliation of the authors>
      ## Claims used in the paper
      | claim | quote (at most 25 words) | page or section |
      |---|---|---|
      | <what the paper says the work showed> | <quote copied from the source> | <p. 5, Sec. 3.2, Table 2> |
      ## What it did not do
      <free text>

  --bib    a BibTeX file; keys are read from lines such as "@article{key,"
  --claims write one entry for each sentence with a citation: the sentence without markup, its keys, and the claims rows,
           the reading level and the limits of each cited card (200 entries at most)

Citations read: LaTeX \\cite, \\citep, \\citet, \\citealp, \\citeauthor, \\citeyear, \\parencite, \\textcite, \\autocite and the like, with
optional [..] arguments and comma-separated keys; pandoc [@a; @b], [@a, p. 5], [-@a] and @a in text. A citation is one key at
one place. Numbered citations ([12]) cannot be matched to a card and are not read.

Errors: a key with no card (and, with --bib, no bib entry); a card with no "Read at:" line or a value that is not full text,
abstract or metadata; a card whose "Origin:" line names russia (C21); a sentence that cites a card read at metadata; a quotation of 6 or more words that is not in a
cited card. Warnings: a card with no "Origin:" line; a card with no claims row, a row with no page or section, a quote of more than 25 words; with --bib, a
card with no bib entry and a bib entry that no text cites; a sentence with a number that
cites a card read at abstract; a quotation with no citation in its sentence.

A quotation is a quoted text of 6 or more words: ``..'', `..', \\enquote{..}, "..", "..", <<..>> or a markdown > block. It is
found in a card when its text, after folding case, accents, LaTeX markup, quote marks, dashes (a hyphen between letters
goes, so line-end hyphenation and "well known" match) and all punctuation except signs, matches a quote of the card; an
ellipsis ("...", "[...]", \\ldots) splits it into parts that must be found in order. A quotation with a citation in its
sentence is looked up in the cards of those keys; without one, in the cards cited in its paragraph.

It prints a line of counts, then the Errors and the Warnings, each as file:line: message | context.
Exit code 1 when there is an error, else 0; 2 for a usage or file error.
"""
import argparse
import os
import re
import sys
import unicodedata
import zipfile
from bisect import bisect_left
from collections import namedtuple
from xml.etree import ElementTree as ET


def BL(s):
    return re.sub(r"[^\n]", " ", s)


class Doc:
    """A text that keeps, for each character, the offset of its source, so that a citation can name its line."""

    def __init__(self, text):
        self.orig, self.s = text, text
        self.off = list(range(len(text)))
        self.nl = [m.start() for m in re.finditer("\n", text)]

    def edit(self, edits):
        if not edits:
            return
        out, offs, last = [], [], 0
        for a, b, r in sorted(edits, key=lambda e: (e[0], e[1])):
            if a < last:
                continue
            out.append(self.s[last:a])
            offs += self.off[last:a]
            out.append(r)
            offs += self.off[a:b] if len(r) == b - a else [self.off[a] if a < len(self.off) else len(self.orig)] * len(r)
            last = b
        out.append(self.s[last:])
        offs += self.off[last:]
        self.s, self.off = "".join(out), offs

    def sub(self, rx, repl, flags=0):
        rx = re.compile(rx, flags) if isinstance(rx, str) else rx
        self.edit([(m.start(), m.end(), repl(m) if callable(repl) else repl) for m in rx.finditer(self.s)])

    def blank(self, rx, flags=0):
        self.sub(rx, lambda m: BL(m.group(0)), flags)

    def line(self, i):
        return bisect_left(self.nl, self.off[min(i, len(self.off) - 1)]) + 1


def group_end(s, i, o="{", c="}"):
    depth, j = 0, i
    while j < len(s):
        if s[j] == "\\":
            j += 2
            continue
        depth += s[j] == o
        if s[j] == c:
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    return -1


def args_end(s, i, n):
    """The index after a command's optional [..] arguments and its next n mandatory {..} arguments."""
    j = i
    while True:
        k = j
        while k < len(s) and s[k].isspace():
            k += 1
        e = group_end(s, k, "[", "]") if k < len(s) and s[k] == "[" else -1
        if e < 0:
            break
        j = e
    for _ in range(n):
        k = j
        while k < len(s) and s[k].isspace():
            k += 1
        e = group_end(s, k) if k < len(s) and s[k] == "{" else -1
        if e < 0:
            break
        j = e
    return j


def docx_paragraphs(path):
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    fallback = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))

    def paragraphs(el):
        for ch in el:
            if ch.tag == fallback:
                continue
            if ch.tag == w + "p":
                yield ch
            yield from paragraphs(ch)

    def text(el):
        out = []
        for ch in el:
            if ch.tag in (w + "del", w + "p", fallback):
                continue
            if ch.tag == w + "t":
                out.append(ch.text or "")
            elif ch.tag == w + "tab":
                out.append("\t")
            elif ch.tag in (w + "br", w + "cr"):
                out.append(" ")
            elif ch.tag == w + "noBreakHyphen":
                out.append("-")
            else:
                out.append(text(ch))
        return "".join(out)
    return [text(p) for p in paragraphs(root)]


def read_text(path):
    if path.lower().endswith(".docx"):
        kind, text = "docx", "\n".join(docx_paragraphs(path))
    else:
        with open(path, encoding="utf-8-sig", errors="replace") as fh:
            kind, text = ("tex" if path.lower().endswith(".tex") else "plain"), fh.read()
    return kind, re.sub(r"[\x01-\x05]", " ", text)


# ---- folding and quotes -------------------------------------------------------------------------------------------

ACCENT = {'"': "\u0308", "'": "\u0301", "`": "\u0300", "^": "\u0302", "~": "\u0303", "=": "\u0304", ".": "\u0307",
          "u": "\u0306", "v": "\u030c", "H": "\u030b", "c": "\u0327", "k": "\u0328", "r": "\u030a", "d": "\u0323",
          "b": "\u0331"}
SPECIAL = {"ss": "ß", "o": "ø", "O": "Ø", "ae": "æ", "AE": "Æ", "oe": "œ", "OE": "Œ", "l": "ł", "L": "Ł", "i": "ı",
           "j": "ȷ", "aa": "å", "AA": "Å"}
EXTRA = str.maketrans({"ß": "ss", "ø": "o", "đ": "d", "ł": "l", "æ": "ae", "œ": "oe", "ı": "i", "ȷ": "j"})
ELLIPSIS = re.compile(r"\[\s*(?:\.\.\.|…|\\ldots|\\dots)\s*\]|\.\.\.|…|\\(?:ldots|dots|textellipsis)(?![A-Za-z])\s*(?:\{\})?")
QUOTE_MARKS = "\"'`´‘’“”„‟‚«»‹›"


ACCENT_SYM = re.compile(r"\\([\"'`^~=.])\s*\{?\\?([A-Za-z])\}?")


def tex_fold(s):
    s = ACCENT_SYM.sub(lambda m: m.group(2) + ACCENT[m.group(1)], s)
    s = re.sub(r"\\([uvHckdbr])(?:\s+|\{)\s*([A-Za-z])\}?", lambda m: m.group(2) + ACCENT[m.group(1)], s)
    return re.sub(r"\\(ss|ae|AE|oe|OE|aa|AA|[oOlLij])(?![A-Za-z])\s*(?:\{\})?", lambda m: SPECIAL[m.group(1)], s)


def squash(s):
    """The text of a quotation folded to the letters, digits and signs that a match compares."""
    s = tex_fold(s)
    s = re.sub(r"\\([%&_#$])", r"\1", s)
    s = re.sub(r"\\[A-Za-z]+\*?", " ", s).replace("~", " ")
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).translate(EXTRA).casefold()
    s = re.sub("[" + re.escape(QUOTE_MARKS) + "]", "", s)
    s = re.sub(r"[‐‑‒–—―−]|-+", "-", s)
    s = re.sub(r"(?<=[^\W\d_])\s*-\s*(?=[^\W\d_])", "", s)
    return "".join(re.findall(r"[^\W_]+|(?<=\d)[.,](?=\d)|[%±=<>+×/°-]", s))


def parts_of(text):
    return [p for p in (squash(x) for x in ELLIPSIS.split(text)) if p]


def words(text):
    return len(re.findall(r"\S+", ELLIPSIS.sub(" ", text)))


# ---- cards -------------------------------------------------------------------------------------------------------

READ_AT = ("full text", "abstract", "metadata")


class Card:
    def __init__(self, path):
        self.path = path
        self.key = os.path.basename(path)[:-3]
        with open(path, encoding="utf-8-sig", errors="replace") as fh:
            lines = fh.read().split("\n")
        self.read_at, self.rows, self.issues, self.didnot = None, [], [], ""
        for i, ln in enumerate(lines, 1):
            m = re.match(r"\s*Read at:\s*(.*?)\s*$", ln, re.I)
            if m and self.read_at is None:
                val = " ".join(m.group(1).lower().split())
                if val in READ_AT:
                    self.read_at = val
                else:
                    self.issues.append((i, "error", f'Read at: "{m.group(1)}" is not full text, abstract or metadata'))
                    self.read_at = ""
        if self.read_at is None:
            self.issues.append((1, "error", 'card has no "Read at:" line'))
        origin = next(((i, m.group(1)) for i, ln in enumerate(lines, 1)
                       if (m := re.match(r"\s*Origin:\s*([^<\s].*)$", ln, re.I))), None)
        if origin is None:
            self.issues.append((1, "warning", 'card has no "Origin:" line (C21)'))
        elif re.search(r"\brussia", origin[1], re.I):
            self.issues.append((origin[0], "error", "origin in russia: the work is not cited (C21)"))
        sec, claims_line = None, 1
        for i, ln in enumerate(lines, 1):
            h = re.match(r"\s*#{1,6}\s*(.*?)\s*$", ln)
            if h:
                sec = h.group(1).lower()
                claims_line = i if sec.startswith("claims used in the paper") else claims_line
            elif sec and sec.startswith("claims used in the paper") and ln.lstrip().startswith("|"):
                raw = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", ln.strip().strip("|"))] + ["", "", ""]
                header = re.fullmatch(r"claims?", raw[0], re.I) and (re.match(r"quote", raw[1], re.I) or re.search(r"page|section", raw[2], re.I))
                if re.fullmatch(r"[\s:|-]*", ln) or header:
                    continue
                cells = ["" if re.fullmatch(r"<.*>", c) else c for c in raw]
                if cells[0] or cells[1]:
                    self.rows.append((cells[0], cells[1], cells[2], i))
            elif sec and sec.startswith("what it did not do") and ln.strip():
                self.didnot += (" " if self.didnot else "") + ln.strip()
        for _, quote, page, i in self.rows:
            if not page:
                self.issues.append((i, "warning", "claims row has no page or section"))
            if words(quote) > 25:
                self.issues.append((i, "warning", f"quote has {words(quote)} words (at most 25)"))
        if not self.rows:
            self.issues.append((claims_line, "warning", "card has no claims row"))
        self.segments = "\x00".join(p for _, q, _, _ in self.rows for p in parts_of(q))

    def has(self, parts):
        pos = 0
        for p in parts:
            i = self.segments.find(p, pos)
            if i < 0:
                return False
            pos = i + len(p)
        return True


def load_cards(folder):
    names = sorted(n for n in os.listdir(folder) if n.endswith(".md") and n != "README.md" and not n.startswith(("_", ".")))
    return {n[:-3]: Card(os.path.join(folder, n)) for n in names}


def read_bib(path):
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        text = fh.read()
    return {m.group(2): text.count("\n", 0, m.start()) + 1 for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s}]+)\s*,", text)
            if m.group(1).lower() not in ("comment", "string", "preamble")}


# ---- text ---------------------------------------------------------------------------------------------------------

TEX_CITE = re.compile(r"\\([A-Za-z]*cite[A-Za-z]*)\*?")
KEY = re.compile(r"(?<![\w@])@([A-Za-z0-9_](?:[\w:.#$%&+?<>~/-]*\w)?)")
PANDOC = re.compile(r"\[[^\[\]\n]*?(?<![\w@])@[A-Za-z0-9_][^\[\]\n]*\]|(?<![\w@\\])@[A-Za-z0-9_](?:[\w:.#$%&+?<>~/-]*\w)?"
                    r"(?:[ \t]*\[[^\[\]\n@]*\])?")
MATH_ENVS = "equation|align|gather|multline|eqnarray|flalign|alignat|displaymath|math|split|aligned|gathered|alignedat|cases"
MATH_TEX = re.compile(r"\\begin\{(" + MATH_ENVS + r")(\*?)\}.*?\\end\{\1\2\}|\$\$.*?\$\$|(?<![\\$])\$(?!\$)(?:[^$\\]|\\.)*?\$"
                      r"|\\\(.*?\\\)|\\\[.*?\\\]", re.S)
MATH_MD = re.compile(r"\\begin\{(" + MATH_ENVS + r")(\*?)\}.*?\\end\{\1\2\}|\$\$.*?\$\$|(?<![\\$\w])\$(?![\s$])(?:[^$\\]|\\.)*?"
                     r"(?<![\s\\])\$(?![\d\w])|\\\(.*?\\\)|\\\[.*?\\\]", re.S)
NARGS = {"label": 1, "includegraphics": 1, "input": 1, "include": 1, "bibliography": 1, "bibliographystyle": 1,
         "usepackage": 1, "documentclass": 1, "url": 1, "doi": 1, "href": 1, "vspace": 1, "hspace": 1, "tag": 1,
         "newcommand": 2, "renewcommand": 2, "setcounter": 2, "setlength": 2, "multicolumn": 2, "multirow": 2,
         "cline": 1, "cmidrule": 1, "rule": 2, "hypersetup": 1, "geometry": 1, "pagestyle": 1, "thispagestyle": 1}
CMD_RX = re.compile(r"\\(" + "|".join(sorted(NARGS, key=len, reverse=True)) + r")\*?(?![A-Za-z])")
ENV_ARGS = {"tabular": 1, "tabular*": 2, "tabularx": 2, "longtable": 1, "array": 1, "minipage": 1, "subfigure": 1}
STRUCT = re.compile(r"\\(?:part|chapter|(?:sub)*section|(?:sub)?paragraph|footnote|footnotetext|caption|thanks|title|author)\*?"
                    r"(?:\[[^\]]*\])?")
QUOTE_CMD = re.compile(r"\\(?:enquote|textquote|blockquote)\*?(?:\[[^\]]*\])?")
SKIP_ENV = (r"\\begin\{(verbatim\*?|Verbatim|lstlisting|minted|tikzpicture|filecontents\*?|comment|thebibliography|axis|"
            r"pgfpicture)\}.*?\\end\{\1\}")
ABBR = set("al e.g i.e vs cf approx dr prof mr mrs et ca resp st jr sr".split())
NUMBERED_ABBR = set("fig figs eq eqs sec secs no ref refs tab tabs p pp vol ed eds chap".split())
NUMBER_NEXT = re.compile(r"\d|[(\[\x04]|[A-Z][\d.]")
BOUND = re.compile(r"([.!?][”\"')\]]*)((?:\s*\x01\d+\x02)*)(\s+)(?=[A-Z“\"(\[\x04«]|\d)")
YEAR = re.compile(r"(?:\b(?:in|since|from|until|by|during|before|after)\s+|\()(?:19|20)\d\d\b", re.I)


Cite = namedtuple("Cite", "keys nocite")


def unwrap(d, rx, before, after):
    s, edits = d.s, []
    for m in rx.finditer(s):
        k = m.end()
        while k < len(s) and s[k].isspace():
            k += 1
        e = group_end(s, k) if k < len(s) and s[k] == "{" else -1
        if e > 0:
            edits += [(m.start(), k + 1, before), (e - 1, e, after)]
    d.edit(edits)


def find_cites(d, tex):
    s, spans = d.s, []
    for m in TEX_CITE.finditer(s):
        e = args_end(s, m.end(), 1)
        k = s.rfind("{", m.end(), e)
        if e > m.end() and s[e - 1] == "}" and k >= 0:
            keys = [x.strip() for x in s[k + 1:e - 1].split(",") if x.strip() and x.strip() != "*"]
            spans.append((m.start(), e, keys, "nocite" in m.group(1).lower()))
    if not tex:
        spans += [(m.start(), m.end(), KEY.findall(m.group(0)), False) for m in PANDOC.finditer(s)]
    cites, edits, last = [], [], 0
    for a, b, keys, no in sorted(spans):
        if a >= last:
            cites.append(Cite(keys, no))
            edits.append((a, b, f"\x01{len(cites) - 1}\x02"))
            last = b
    d.edit(edits)
    return cites


def clean(d, kind, math):
    tex = kind == "tex"
    d.sub(r"[«„]", "“")
    d.sub(r"[»‟]", "”")
    if tex:
        d.sub(r"\\(?:ref|eqref|autoref|cref|Cref|pageref|nameref|vref)\*?\{[^{}]*\}", "<ref>")
        s, edits = d.s, []
        for m in CMD_RX.finditer(s):
            e = args_end(s, m.end(), NARGS[m.group(1)])
            edits.append((m.start(), e, BL(s[m.start():e])))
        d.edit(edits)
        d.sub(ELLIPSIS, "…")
        d.sub(r"\\begin\{(?:quote|quotation)\}", "“")
        d.sub(r"\\end\{(?:quote|quotation)\}", "”")
        unwrap(d, QUOTE_CMD, "“", "”")
        d.sub(r"``", "“")
        d.sub(r"''", "”")
        d.sub(r"(?<![`\w])`([^`']{1,400}?)'(?![\w'])", lambda m: "“" + m.group(1) + "”")
        d.sub(ACCENT_SYM, lambda m: tex_fold(m.group(0)))
    else:
        d.sub(r"(?m)(?:^[ \t]*>[^\n]*(?:\n|\Z))+",
              lambda m: "\n\n“" + re.sub(r"(?m)^[ \t]*>[ \t]?", "", m.group(0)).rstrip("\n") + "”\n\n")
    d.sub(r"(?<![\w\\])\"(?=\S)((?:(?!\n\s*\n)[^\"])*?)(?<=\S)\"(?!\w)", lambda m: "“" + m.group(1) + "”")

    def mathify(m):
        math.append("[equation]" if re.match(r"\$\$|\\\[|\\begin", m.group(0)) else m.group(0))
        return f"\x04{len(math) - 1}\x05"
    d.sub(MATH_TEX if tex else MATH_MD, mathify)
    if tex:
        unwrap(d, STRUCT, "\n\n", "\n\n")
        s, edits = d.s, []
        for m in re.finditer(r"\\begin\{([A-Za-z*]+)\}", s):
            e = args_end(s, m.end(), ENV_ARGS.get(m.group(1), 0))
            edits.append((m.start(), e, "\n\n"))
        edits += [(m.start(), m.end(), "\n\n") for m in re.finditer(r"\\end\{[A-Za-z*]+\}", s)]
        d.edit(edits)
        d.sub(r"\\item(?![A-Za-z])|\\\\\*?(?:\[[^\]\n]*\])?|(?<!\\)&", "\n\n")
        d.sub(r"\\href\{[^{}]*\}", "")
        d.sub(r"\\[,;:! ]|~", " ")
        d.sub(r"\\([%&_#$])", lambda m: m.group(1))
        d.sub(r"(?<![-\\])---(?!-)", "—")
        d.sub(r"(?<![-\\])--(?!-)", "–")
        d.sub(r"\\[A-Za-z]+\*?", "")
        d.sub(r"[{}]", "")
    else:
        d.sub(r"\\([%&_#$])", lambda m: m.group(1))
        d.sub(r"!?\[([^\]\n]*)\]\([^)\n]*\)", lambda m: m.group(1))
        d.blank(r"</?[A-Za-z][^>\n]*>|https?://[^\s)>\]]+")
        d.blank(r"^[ \t]*\|?[ \t]*:?-{2,}:?[ \t]*(?:\|[ \t]*:?-{2,}:?[ \t]*)*\|?[ \t]*$", re.M)
        d.sub(r"\|", "\n\n")
        d.sub(r"(?m)^(?=[ \t]*(?:#{1,6}\s|[-*+]\s|\d{1,3}[.)]\s))", "\n")
        d.sub(r"(?m)^(#{1,6}\s.*)$", lambda m: m.group(1) + "\n")
        d.sub(r"\*+|~~|(?<!\w)_+|_+(?!\w)", "")
        d.sub(r"(?m)^#{1,6}\s+", "")
        if kind == "docx":
            d.sub("\n", "\n\n")


def prepare(path):
    kind, text = read_text(path)
    d = Doc(text)
    if kind == "tex":
        d.blank(r"(?<!\\)%[^\n]*")
        m = re.search(r"\\begin\{document\}", d.s)
        if m:
            d.edit([(0, m.end(), BL(d.s[:m.end()]))])
        m = re.search(r"\\end\{document\}", d.s)
        if m:
            d.edit([(m.start(), len(d.s), BL(d.s[m.start():]))])
        d.blank(SKIP_ENV, re.S)
    else:
        d.blank(r"\A---[ \t]*\n.*?\n---[ \t]*\n", re.S)
        d.blank(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", re.M | re.S)
        d.blank(r"`[^`\n]*`")
        d.blank(r"<!--.*?-->", re.S)
    cites = find_cites(d, kind == "tex")
    math = []
    clean(d, kind, math)
    return d, cites, math


def sentence_spans(p, start):
    cuts, last = [], 0
    for m in BOUND.finditer(p):
        before = re.search(r"(\S+)$", p[:m.start(1) + 1])
        w = before.group(1).strip("([\"'“").rstrip(".").lower() if before else ""
        if m.group(1)[0] == "." and (w in ABBR or re.fullmatch(r"[A-Za-z]", w or "ab") or w.endswith((".g", ".e"))
                                     or (w in NUMBERED_ABBR and NUMBER_NEXT.match(p, m.end()))):
            continue
        cuts.append((last, m.end(2)))
        last = m.end(3)
    cuts.append((last, len(p)))
    return [(start + a, start + b) for a, b in cuts if p[a:b].strip()]


class Paper:
    """One text after cleaning: its view, its citations, and the math that was set aside."""

    def __init__(self, path):
        self.path = path
        self.d, self.cites, self.math = prepare(path)
        self.view = self.d.s

    def keys(self, ids):
        return [k for i in ids for k in self.cites[i].keys]

    def restore_math(self, t):
        return re.sub(r"\x04(\d+)\x05", lambda m: self.math[int(m.group(1))], t)

    def show(self, t):
        """A sentence for a reader: citations as [key, key], math as written, one line."""
        t = re.sub(r"\x01(\d+)\x02", lambda m: "[" + ", ".join(self.cites[int(m.group(1))].keys) + "]"
                   if self.cites[int(m.group(1))].keys else "", t)
        return unicodedata.normalize("NFC", " ".join(self.restore_math(t).split()))

    def plain(self, t):
        return " ".join(self.restore_math(re.sub(r"\x01\d+\x02", " ", t)).split())

    def line_of(self, i, start):
        return self.d.line(self.view.index(f"\x01{i}\x02", start))


def check_sentence(p, a, b, ids, cards, errors, warnings, cited, claims):
    text = p.show(p.view[a:b])
    keys = p.keys(ids)
    for i in ids:
        for k in p.cites[i].keys:
            cited.setdefault(k, [p.path, p.line_of(i, a), text, 0])[3] += 1
    if not all(p.cites[i].nocite for i in ids):
        claims.append((p.path, p.line_of(ids[0], a), text, list(dict.fromkeys(keys))))
    done = set()
    for i in ids:
        for k in p.cites[i].keys:
            card = cards.get(k)
            if k in done or card is None:
                continue
            done.add(k)
            if card.read_at == "metadata":
                errors.append((p.path, p.line_of(i, a), f"sentence cites {k}, whose card was read at metadata level; a claim "
                               "cannot rest on metadata", text))
            elif card.read_at == "abstract" and re.search(r"\d", YEAR.sub(" ", p.plain(p.view[a:b]))):
                warnings.append((p.path, p.line_of(i, a), f"sentence has a number and cites {k}, whose card was read at "
                                 "abstract level", text))


def check_quotes(p, para, start, sents, cards, errors, warnings):
    para_keys = [k for _, _, ids in sents for k in p.keys(ids)]
    for qm in re.finditer(r"“([^“”]*)”", para):
        qa, qb = start + qm.start(), start + qm.end()
        text = p.plain(qm.group(1))
        n = words(text)
        if n < 6:
            continue
        line, ctx = p.d.line(qa), text[:60]
        near = [k for a, b, ids in sents if a < qb and b > qa for k in p.keys(ids)]
        scope, keys = ("sentence", near) if near else ("paragraph", para_keys)
        keys = list(dict.fromkeys(keys))
        if not keys:
            warnings.append((p.path, line, f"quotation of {n} words has no citation", ctx))
            continue
        have = [k for k in keys if k in cards]
        parts = parts_of(text)
        found = [k for k in have if cards[k].has(parts)]
        if not have:
            continue
        if found and scope == "paragraph":
            warnings.append((p.path, line, f"quotation of {n} words has no citation in its sentence (found in the card of "
                             f"{found[0]})", ctx))
        elif not found:
            where = "the cited card(s)" if scope == "sentence" else "the card(s) cited in its paragraph"
            errors.append((p.path, line, f"quotation of {n} words not found in the quotes of {where} {', '.join(have)}", ctx))


def analyse(path, cards, errors, warnings, cited, claims):
    p = Paper(path)
    for pm in re.finditer(r"(?:[^\n]|\n(?!\s*\n))+", p.view):
        if not pm.group(0).strip():
            continue
        sents = [(a, b, [int(x) for x in re.findall(r"\x01(\d+)\x02", p.view[a:b])])
                 for a, b in sentence_spans(pm.group(0), pm.start())]
        for a, b, ids in sents:
            if p.keys(ids):
                check_sentence(p, a, b, ids, cards, errors, warnings, cited, claims)
        check_quotes(p, pm.group(0), pm.start(), sents, cards, errors, warnings)


def write_claims(path, claims, cards):
    out = ["# Claims to check", "", "Each entry is one sentence with a citation, then the claims rows, the reading level and the "
           "limits of each cited card. Judge the sentence against the card: the quote is the evidence.", ""]
    for file, line, text, keys in claims[:200]:
        out += [f"## {file}:{line}", f"Sentence: {text}", f"Keys: {', '.join(keys)}"]
        for k in keys:
            c = cards.get(k)
            if c is None:
                out.append(f"- {k}: no card")
                continue
            out.append(f"- {k} (Read at: {c.read_at or 'missing'})")
            out += [f"  - claim: {cl} | quote: {q} | where: {p}" for cl, q, p, _ in c.rows] or ["  - (no claims row)"]
            if c.didnot:
                out.append(f"  - did not do: {c.didnot}")
        out.append("")
    if len(claims) > 200:
        out.append(f"... {len(claims) - 200} more entries left out (cap 200).")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out).rstrip("\n") + "\n")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        sys.stderr.write(__doc__)
        return 2
    ap = argparse.ArgumentParser(prog="cite_check.py")
    ap.add_argument("--cards", required=True, metavar="DIR")
    ap.add_argument("--bib", metavar="FILE")
    ap.add_argument("--claims", metavar="OUT")
    ap.add_argument("texts", nargs="+", metavar="TEXT")
    a = ap.parse_args(argv)
    errors, warnings, cited, claims = [], [], {}, []
    try:
        cards = load_cards(a.cards)
        bib = read_bib(a.bib) if a.bib else None
        for p in a.texts:
            analyse(p, cards, errors, warnings, cited, claims)
    except (OSError, zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
        sys.stderr.write(f"error: cannot read {getattr(exc, 'filename', None) or exc}: {exc}\n")
        return 2
    for k, (path, line, text, n) in cited.items():
        times = f" (cited {n} times)" if n > 1 else ""
        if k not in cards:
            errors.append((path, line, f"no card for key {k}{times}", text))
        if bib is not None and k not in bib:
            errors.append((path, line, f"no bib entry for key {k}{times}", text))
    for k, card in cards.items():
        errors += [(card.path, i, m, k) for i, lv, m in card.issues if lv == "error"]
        warnings += [(card.path, i, m, k) for i, lv, m in card.issues if lv == "warning"]
        if bib is not None and k not in bib:
            warnings.append((card.path, 1, "card has no bib entry", k))
    for k, line in (bib or {}).items():
        if k not in cited:
            warnings.append((a.bib, line, f"bib entry {k} is never cited", k))
    if a.claims:
        write_claims(a.claims, claims, cards)
    errors.sort(key=lambda e: (e[0], e[1]))
    warnings.sort(key=lambda e: (e[0], e[1]))
    print(f"citations found {sum(v[3] for v in cited.values())}; keys {len(cited)}; cards {len(cards)}; "
          f"errors {len(errors)}; warnings {len(warnings)}")
    for name, rows in (("Errors", errors), ("Warnings", warnings)):
        print(f"\n{name} ({len(rows)}):")
        print("\n".join(f"{p}:{i}: {m} | {c[:60]}" for p, i, m, c in rows))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
