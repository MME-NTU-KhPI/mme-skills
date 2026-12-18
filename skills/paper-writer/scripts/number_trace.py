#!/usr/bin/env python3
"""Trace every number of a paper to the facts ledger of its brief (paper-brief.md, "Facts ledger": a number that is not
in the ledger does not go into the paper). The script replaces no judgment: it lists the numbers that the ledger does
not hold, or holds with another unit, and an agent reviewer decides each one.

Usage: python3 -I number_trace.py --facts FILE [--facts FILE ...] [--decimal-comma] [--unused] [--strict] TEXT [TEXT ...]
  TEXT   .tex, .md, .txt or .docx (.docx: the text of word/document.xml, tracked insertions kept, tracked deletions
         left out; the line of a number is the number of its paragraph)
  FILE   a markdown file. In each table whose header has a cell with the word "value" (any case), every number of that
         column is a ledger value, with the unit that follows it in the cell, and the first cell of the row is its name.
  --decimal-comma  read 0,95 as 0.95 (default: English; a comma before exactly three digits is a thousands separator)
  --unused         also list the ledger values that no number of the text matches
  --strict         count small integers (0 to 10, with no unit) and years as untraced, not as warnings

Numbers are read in these forms: 0.95, 1,234, 12{,}345{,}678, 12\\,345\\,678 and 12 345 678 (thin and non-breaking
spaces; plain spaces only with two or more groups), 1e-3, 3.75E-4, $10^{-10}$, $3.75 \\times 10^{-4}$, 10⁻¹⁰, \\num{} and
\\SI{}{}, with ranges ("5 to 10", "5-10") as two numbers. The sign is dropped: "decreased by 3.2 %" matches 3.2 % and
-3.2 %. A unit is a percent sign, "times" or ×, or an SI-like unit (ms, GB, MPa, ...); a counted noun ("voxels",
"steps") is no unit. A number with % matches a ledger fraction (0.47 % is 0.0047) and the reverse, with a note. When
only one side has a unit, the number matches with a note (a unit in a table header is common).

Skipped, never reported: labels, references and citations (\\cite*, [12], [@key, p. 5]), \\includegraphics, \\input, column
specifications, lengths (0.8\\textwidth, 12pt, 2mm), the preamble, LaTeX comments, code and verbatim, URLs, DOIs, dates
(2024-05-17), version numbers (Python 3.11, 1.2.3), numbers after Figure, Table, Section, Equation and the like,
equation numbers "(12)", list markers, section numbers, and names with digits glued to letters (SOLID185, ResNet-50,
B2, 3D, 1st). Indices and exponents in math ($C_{11}$, $a^2$) are skipped; values in math ($\\lambda = 4.18$) are checked.
Not read: Word equations, footnotes of a .docx file, the numbers of a bibliography list.

It prints a line of counts, then the sections Untraced, Unit mismatch, Rounded match (the text rounds a ledger value),
Warnings (small integers, years, digits glued to letters) and Notes (matches that need a look), each line as
  file:line: <number as written> [unit] | <context>      (and the ledger entry with its file:line where one is meant).
Exit code 1 when a number is untraced or has a unit mismatch, else 0; 2 for a usage or file error.
"""
import argparse
import re
import sys
import zipfile
from bisect import bisect_left
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal as D
from xml.etree import ElementTree as ET


def BL(s):
    return re.sub(r"[^\n]", " ", s)


class Doc:
    """A text that keeps, for each character, the offset of its source, so that a number can name its line."""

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

    def raw(self, a, b):
        lo = self.off[a]
        hi = self.off[b] if b < len(self.off) else len(self.orig)
        return " ".join(self.orig[lo:hi].split()) if hi > lo else " ".join(self.s[a:b].split())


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


def args_end(s, i, n, paren=False):
    """The index after a command's optional [..] arguments and its next n mandatory {..} arguments."""
    j = i
    while True:
        k = j
        while k < len(s) and s[k].isspace():
            k += 1
        if k < len(s) and s[k] in ("[", "(" if paren else "["):
            e = group_end(s, k, s[k], "]" if s[k] == "[" else ")")
            if e > 0:
                j = e
                continue
        break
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
        return "docx", "\n".join(docx_paragraphs(path))
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        return ("tex" if path.lower().endswith(".tex") else "plain"), fh.read()


# ---- cleaning ----------------------------------------------------------------------------------------------------

MATH_ENVS = "equation|align|gather|multline|eqnarray|flalign|alignat|displaymath|math|split|aligned|gathered|alignedat|cases"
MATH_ENV_SET = set(MATH_ENVS.split("|"))
NARGS = {"label": 1, "ref": 1, "eqref": 1, "autoref": 1, "cref": 1, "Cref": 1, "pageref": 1, "nameref": 1, "vref": 1,
         "includegraphics": 1, "input": 1, "include": 1, "includepdf": 1, "bibliography": 1, "bibliographystyle": 1,
         "usepackage": 1, "RequirePackage": 1, "documentclass": 1, "url": 1, "doi": 1, "href": 1, "hypersetup": 1,
         "newcommand": 2, "renewcommand": 2, "providecommand": 2, "setlength": 2, "addtolength": 2, "setcounter": 2,
         "addtocounter": 2, "vspace": 1, "hspace": 1, "rule": 2, "fontsize": 2, "resizebox": 2, "scalebox": 1,
         "parbox": 1, "tag": 1, "multicolumn": 2, "multirow": 2, "cline": 1, "cmidrule": 1, "footnotemark": 0,
         "thispagestyle": 1, "pagestyle": 1, "geometry": 1, "numberwithin": 2}
ENV_ARGS = {"tabular": 1, "tabular*": 2, "tabularx": 2, "tabulary": 2, "longtable": 1, "array": 1, "minipage": 1,
            "subfigure": 1, "multicols": 1, "adjustbox": 1}
CMD_RX = re.compile(r"\\(" + "|".join(sorted(NARGS, key=len, reverse=True)) + r"|[A-Za-z]*cite[A-Za-z]*)\*?(?![A-Za-z])")
BEGIN_RX = re.compile(r"\\begin\{([A-Za-z*]+)\}")
END_RX = re.compile(r"\\end\{([A-Za-z*]+)\}")
TEX_LEN = (r"(?<![\w.])(?:\d+(?:\.\d+)?|\.\d+)(?:\s*(?:pt|em|ex|bp|pc|dd|cc|sp|mu)(?![A-Za-z])|(?:mm|cm|in)(?![A-Za-z])"
           r"|\s*\\(?:textwidth|linewidth|columnwidth|textheight|paperwidth|paperheight|hsize|vsize|baselineskip|"
           r"parindent|parskip|unitlength|fboxsep|tabcolsep|arraycolsep|columnsep)(?![A-Za-z]))")
UNIT_WORDS = ("ms s h min GB GiB MB MiB kB TB TiB Pa kPa MPa GPa mm cm m µm μm um nm km K °C ° Hz kHz MHz GHz FLOP FLOPs "
              "GFLOP GFLOPs TFLOP TFLOPs kg g mg N kN J kJ W kW V mV ns µs μs rad sec second seconds hour hours hr hrs "
              "minute minutes day days milliseconds microseconds times").split()
UW = "|".join([r"per[ \u00a0\-]?cent"] + [re.escape(u) for u in sorted(UNIT_WORDS, key=len, reverse=True)])
NOUNS = set("voxels voxel grains grain volumes volume steps step epochs epoch weights weight parameters parameter "
            "iterations iteration samples sample points point cells cell elements element nodes node pixels pixel "
            "images image runs run seeds seed layers layer channels channel modes mode batches batch workers gpus gpu "
            "cores core neurons neuron cases case items item pairs pair classes class labels label features feature "
            "crystals crystal orientations orientation".split())
SKIP_ENV = (r"\\begin\{(verbatim\*?|Verbatim|lstlisting|minted|tikzpicture|filecontents\*?|comment|thebibliography|axis|"
            r"pgfpicture)\}.*?\\end\{\1\}")
MATH_TEX = re.compile(r"\\begin\{(" + MATH_ENVS + r")(\*?)\}.*?\\end\{\1\2\}|\$\$.*?\$\$|(?<![\\$])\$(?!\$)(?:[^$\\]|\\.)*?\$"
                      r"|\\\(.*?\\\)|\\\[.*?\\\]", re.S)
MATH_MD = re.compile(r"\\begin\{(" + MATH_ENVS + r")(\*?)\}.*?\\end\{\1\2\}|\$\$.*?\$\$|(?<![\\$\w])\$(?![\s$])(?:[^$\\\n]|\\.)*?"
                     r"(?<![\s\\])\$(?![\d\w])|\\\(.*?\\\)|\\\[.*?\\\]", re.S)
M_SUB = re.compile(r"[_^]\s*(?:\{[^{}]*\}|\\[A-Za-z]+|[A-Za-z0-9])")
DELIMS = re.compile(r"\$\$?|\\[()\[\]]|\\(?:begin|end)\{(?:" + MATH_ENVS + r")\*?\}")
SI_MAP = {"milli": "m", "micro": "µ", "nano": "n", "kilo": "k", "mega": "M", "giga": "G", "tera": "T", "second": "s",
          "hour": "h", "minute": "min", "metre": "m", "meter": "m", "pascal": "Pa", "hertz": "Hz", "kelvin": "K",
          "percent": "%", "byte": "B", "gram": "g", "newton": "N", "joule": "J", "watt": "W", "volt": "V",
          "celsius": "°C", "degreeCelsius": "°C", "degree": "°", "radian": "rad", "per": "/"}
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")


def si_unit(u):
    return re.sub(r"[\\\s{}]|(?<=\\)squared|cubed", "", re.sub(r"\\([A-Za-z]+)", lambda m: SI_MAP.get(m.group(1), ""), u))


SYM = [
    (re.compile(r"\{,\}"), ","),
    (re.compile(r"\\(?:SI|qty)\*?(?:\[[^\]]*\])?\{([^{}]*)\}\{([^{}]*)\}"), lambda m: f"{m.group(1)} {si_unit(m.group(2))}"),
    (re.compile(r"\\(?:SIrange|qtyrange)\*?(?:\[[^\]]*\])?\{([^{}]*)\}\{([^{}]*)\}\{([^{}]*)\}"),
     lambda m: f"{m.group(1)} to {m.group(2)} {si_unit(m.group(3))}"),
    (re.compile(r"\\(?:num|ang)\*?(?:\[[^\]]*\])?\{([^{}]*)\}"), lambda m: m.group(1)),
    (re.compile(r"\\\\\*?\[[^\]\n]*\]"), lambda m: BL(m.group(0))),
    (re.compile(r"(?<!\\)\\[,;: ]|\\thinspace(?![A-Za-z])"), "\u2009"),
    (re.compile(r"\\[!\-]"), ""),
    (re.compile(r"\\%"), "%"),
    (re.compile(r"\\times(?![A-Za-z])"), "×"),
    (re.compile(r"\\(?:cdot|ast|cdotp)(?![A-Za-z])"), "·"),
    (re.compile(r"\\(?:pm|mp)(?![A-Za-z])"), "±"),
    (re.compile(r"\\(?:textminus|minus)(?![A-Za-z])"), "-"),
    (re.compile(r"\\textendash(?![A-Za-z])"), "–"),
    (re.compile(r"\\textemdash(?![A-Za-z])"), "—"),
    (re.compile(r"\\(?:textdegree|degree)(?![A-Za-z])|\^\s*\{?\s*\\circ\s*\}?"), "°"),
    (re.compile(r"\\(?:celsius|degreeCelsius)(?![A-Za-z])|℃"), "°C"),
    (re.compile(r"\\(?:upmu|mu)(?![A-Za-z])\s*(?:\\mathrm\{m\}|\\text\{m\}|m(?![A-Za-z]))"), "µm"),
    (re.compile(r"\\(?:upmu|mu)(?![A-Za-z])"), "µ"),
    (re.compile(r"(?<![-\\])---(?!-)"), "—"),
    (re.compile(r"(?<![-\\])--(?!-)"), "–"),
]
SCI = re.compile(r"(?P<m>(?<![\w.])(?:\d+(?:[.,]\d+)?|\.\d+))\s*(?:×|·|⋅|\*|[xX])\s*10\s*\^\s*\{?\s*(?P<e>[+\-−]?\s*\d+)\s*\}?"
                 r"|(?<![\w.^])10\s*\^\s*\{?\s*(?P<f>[+\-−]?\s*\d+)\s*\}?")
URL = (r"(?:https?|ftp)://[^\s<>\"'{}|\\^`\])]+|www\.[^\s<>{}]+\.[a-z]{2,}[^\s<>{}]*|\b(?:doi:\s*)?10\.\d{4,9}/[^\s<>{}]+"
       r"|\barXiv:\s*\d{4}\.\d{4,5}(?:v\d+)?|[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
DATES = r"(?<![\d.])\d{4}-\d{2}-\d{2}(?!\d)|(?<![\d.])\d+\.\d+\.\d+(?:\.\d+)*(?!\d)"
CITE_NUM = (r"\[\s*\d{1,4}(?:\s*(?:,|;|–|—|-|--)\s*\d{1,4})*(?:\s*,\s*(?:pp?\.|chap\.|sec\.|§)[^\]\n]{0,30})?\s*\]")
INTERVAL = (r"\[(\s*\d{1,4}(?:\s*(?:,|;|–|—|-|--)\s*\d{1,4})+\s*)\](?=\s*(?:%|(?:" + UW + r")(?![\w'’])))")
REFKW = (r"(?:Figures?|Figs?\.?|Tables?|Tabs?\.?|Sections?|Secs?\.?|Eqs?\.?|Equations?|Chapters?|Appendi(?:x|ces)|"
         r"Algorithms?|Theorems?|Lemmas?|Propositions?|Corollar(?:y|ies)|Definitions?|Remarks?|Assumptions?|Listings?|Panels?)")
NREF = r"\(?\s*\d+(?:\.\d+)*[A-Za-z]?(?:\s*\(\s*[a-z]\s*\))?\s*\)?"
COUNTED = rf"(?!\d|\.\d)(?!\s*(?:%|of\b|(?:{UW})(?![\w'’])|(?:{'|'.join(sorted(NOUNS))})\b))"
REF_RX = (rf"(?<!\w){REFKW}[\s\u00a0\u2009]*{NREF}(?:\s*(?:,\s*(?:and\s+|or\s+)?|\band\s+|\bor\s+|\bto\s+|[–—-]+\s*|&\s*)"
          rf"{NREF}{COUNTED})*")
NAMES = (r"\b(?:Python|PyTorch|TensorFlow|CUDA|cuDNN|NumPy|SciPy|Ubuntu|Linux|Windows|macOS|ANSYS|Abaqus|MATLAB|Julia|JAX|"
         r"GCC|LaTeX|TeX|Keras|Torch|Slurm|MPI|OpenMP|Docker|Git|pandas|Matplotlib|Fortran|Java|[Vv]ersion|[Rr]elease|"
         r"Rev\.)[\s\u00a0]+v?\d+(?:\.\d+)*")
IDENT = r"(?<!\w)(?:[^\W\d_]+_?\d+\w*|[^\W\d_]{2,}-\d+(?:\.\d+)*\w*|\d+(?:D|st|nd|rd|th)(?!\w)|0[xX][0-9A-Fa-f]+(?!\w))"
EQNUM = r"(?<![\w)\]])\(\s*\d{1,3}\s*\)(?!\w)"


def sci_value(m):
    exp = re.sub(r"\s", "", m.group("e") or m.group("f")).replace("−", "-")
    return f"{m.group('m') or '1'}e{exp}"


def latex_commands(d):
    s, edits = d.s, []
    for m in CMD_RX.finditer(s):
        e = args_end(s, m.end(), NARGS.get(m.group(1), 1), m.group(1) == "cmidrule")
        edits.append((m.start(), e, BL(s[m.start():e])))
    for m in BEGIN_RX.finditer(s):
        if m.group(1).rstrip("*") not in MATH_ENV_SET:
            e = args_end(s, m.end(), ENV_ARGS.get(m.group(1), 0))
            edits.append((m.start(), e, BL(s[m.start():e])))
    edits += [(m.start(), m.end(), BL(m.group(0))) for m in END_RX.finditer(s)
              if m.group(1).rstrip("*") not in MATH_ENV_SET]
    d.edit(edits)
    d.blank(r"\\textsuperscript\{[\d,\s*†‡]*\}")
    d.sub(r"(\\(?:part|chapter|(?:sub)*section|(?:sub)?paragraph)\*?(?:\[[^\]]*\])?\{\s*)(\d+(?:\.\d+)*\.?)(?=\s)",
          lambda m: m.group(1) + " " * len(m.group(2)))
    d.blank(r"\\item\s*\[\s*\(?\d+[.)]?\s*\]")
    d.blank(TEX_LEN)


def plain_structure(d, ledger, docx=False):
    if ledger:
        d.sub("`", " ")
        return
    d.blank(r"\A---[ \t]*\n.*?\n---[ \t]*\n", re.S)
    d.blank(r"^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$", re.M | re.S)
    d.blank(r"`[^`\n]*`")
    d.blank(r"<!--.*?-->", re.S)
    d.blank(r"</?[A-Za-z][^>\n]*>")
    d.blank(r"(?<=\])\([^)\s]*(?:\s+\"[^\"]*\")?\)")
    d.blank(r"^\[[^\]]+\]:[ \t]*\S+.*$", re.M)
    d.blank(r"\{[#.][^}\n]*\}|\{[A-Za-z_-]+=[^}\n]*\}")
    edits, pos, last, prev_blank = [], 0, None, True
    rows = d.s.split("\n")
    for i, ln in enumerate(rows):
        start, pos = pos, pos + len(ln) + 1
        alone = docx or (prev_blank and (i + 1 == len(rows) or not rows[i + 1].strip()))
        h = re.match(r"\s{0,3}#{1,6}\s+(\d+(?:\.\d+)*\.?)(?=\s)", ln)
        mk = re.match(r"\s*(\d{1,3})[.)](?=\s)", ln)
        hd = re.match(r"\s*(\d+(?:\.\d+)*)\.?\s+(?=[A-Z])", ln)
        if h:
            edits.append((start + h.start(1), start + h.end(1), " " * len(h.group(1))))
        elif mk and (prev_blank or int(mk.group(1)) == 1 or (last is not None and int(mk.group(1)) == last + 1)):
            last = int(mk.group(1))
            edits.append((start + mk.start(1), start + mk.end(), " " * (mk.end() - mk.start(1))))
        elif (hd and alone and len(ln.strip()) <= 100 and not ln.rstrip().endswith((".", "!", "?", ":", ";", ","))
              and not UNIT_RX.match(ln, hd.end(1))):
            edits.append((start + hd.start(1), start + hd.end(1), " " * len(hd.group(1))))
        prev_blank = not ln.strip()
    d.edit(edits)
    d.blank(r"\*+|~~|(?<!\w)_+|_+(?!\w)")


def prepare(d, kind, ledger=False):
    tex = kind == "tex"
    if tex:
        d.blank(r"(?<!\\)%[^\n]*")
        m = re.search(r"\\begin\{document\}", d.s)
        if m:
            d.edit([(0, m.end(), BL(d.s[:m.end()]))])
        m = re.search(r"\\end\{document\}", d.s)
        if m:
            d.edit([(m.start(), len(d.s), BL(d.s[m.start():]))])
        d.blank(SKIP_ENV, re.S)
        d.blank(r"\\verb\*?(.).*?\1|\\lstinline(.).*?\2")
    else:
        plain_structure(d, ledger, kind == "docx")
    d.blank(URL)
    d.blank(DATES)
    if tex:
        latex_commands(d)
    for rx, repl in SYM:
        d.sub(rx, repl)
    if tex:
        d.sub("~", "\u00a0")
    d.sub(r"(?<![\w.])10([⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: "10^" + m.group(1).translate(SUP))
    d.sub(SCI, sci_value)
    spans = [m.span() for m in (MATH_TEX if tex else MATH_MD).finditer(d.s)]
    for _ in range(3):
        edits = [(m.start(), m.end(), BL(m.group(0))) for a, b in spans for m in M_SUB.finditer(d.s, a, b)]
        if not edits:
            break
        d.edit(edits)
    d.blank(DELIMS)
    d.blank(r"\\[A-Za-z]+\*?|\\[^A-Za-z\s]|[{}&]")
    d.sub(INTERVAL, lambda m: " " + m.group(1) + " ")
    d.blank(CITE_NUM)
    if not tex:
        d.blank(r"\[[^\]\n]*@[^\]\n]*\]|(?<![\w@])@[A-Za-z_][\w:.#$%&+?<>~/-]*")
    d.blank(NAMES)
    d.blank(REF_RX, re.I)
    d.blank(EQNUM)
    d.blank(IDENT)
    d.blank(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻₀-₉]+")
    if not tex:
        d.blank(r"(?<=\w)\^\s*\{?[+\-]?\d+\}?")


# ---- numbers -----------------------------------------------------------------------------------------------------

CANON = {"percent": "%", "times": "×", "sec": "s", "second": "s",
         "seconds": "s", "hour": "h", "hours": "h", "hr": "h", "hrs": "h", "minute": "min", "minutes": "min",
         "day": "day", "days": "day", "milliseconds": "ms", "microseconds": "µs", "μs": "µs", "μm": "µm", "um": "µm",
         "FLOPs": "FLOP", "GFLOPs": "GFLOP", "TFLOPs": "TFLOP", "gigabytes": "GB", "megabytes": "MB"}
UNIT_RX = re.compile(r"[^\S\n]*(?:(?P<pct>%)|(?P<w>" + UW + r")(?:/(?P<v>" + UW + r"))?(?![\w'’])(?!-[A-Za-z])"
                     r"|(?P<x>[×x])(?![\w.]|\s*\d))")
YEAR_BEFORE = re.compile(r"(?:\b(?:in|since|from|until|till|by|during|before|after|between|circa|around|and|to|through|"
                         r"early|late|mid|year|years)\s+|[(\[]\s*|(?:al\.|[A-Z][A-Za-z\-]+),\s*|(?:19|20)\d\d\s*[–—-]\s*)$", re.I)
YEAR_AFTER = re.compile(r"\s*(?:to|and|–|—|-)\s*(?:19|20)\d\d\b")


MARK = re.compile(r"[\d(\[@]|\\\w*(?:cite|ref)\b")


def number_rx(comma):
    sp = "\u2009\u202f\u00a0"
    frac = r",\d+" if comma else r"\.\d+"
    parts = [("sci", r"\d+(?:[.,]\d+)?[eE][+\-]?\d+(?!\d)" if comma else r"\d+(?:\.\d+)?[eE][+\-]?\d+(?!\d)")]
    if not comma:
        parts.append(("gco", r"\d{1,3}(?:,\d{3})+(?:\.\d+)?(?!\d)"))
    parts += [("gsp", rf"\d{{1,3}}(?:[{sp}]\d{{3}})+(?:{frac})?(?!\d)"), ("gas", rf"\d{{1,3}}(?: \d{{3}}){{2,}}(?:{frac})?(?!\d)"),
              ("dec", r"\d+[.,]\d+" if comma else r"\d+\.\d+"), ("lead", r"\.\d+"), ("int", r"\d+")]
    return re.compile(r"(?:(?<![\w.])|(?<=\d[xX]))(?:" + "|".join(f"(?P<{n}>{p})" for n, p in parts) + ")")


NUM_RX = {False: number_rx(False), True: number_rx(True)}


class Num:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def context(s, a, b, total=54):
    left, right = " ".join(s[max(0, a - 200):a].split()), " ".join(s[b:b + 200].split())
    left += " " if a and s[a - 1].isspace() and left else ""
    right = (" " if s[b:b + 1].isspace() and right else "") + right
    mid = " ".join(s[a:b].split())
    room = max(0, total - len(mid))
    kr = min(len(right), room - min(len(left), room // 2))
    kl = min(len(left), room - kr)
    return (left[len(left) - kl:] + mid + right[:kr]).strip()


def unit_of(um):
    """The canonical unit of a UNIT_RX match, or None."""
    if um is None:
        return None
    if um.group("pct"):
        return "%"
    if um.group("x"):
        return "×"
    parts = (re.sub(r"[\s\u00a0-]", "", um.group("w")), um.group("v"))
    return "/".join(CANON.get(u, u) for u in parts if u)


def numbers(d, comma):
    s, out = d.s, []
    for m in NUM_RX[comma].finditer(s):
        a, b = m.span()
        tok, g = m.group(0), m.lastgroup
        t = re.sub(r"[\u2009\u202f\u00a0 ]", "", tok)
        t = t.replace(",", ".") if comma else t.replace(",", "")
        mant, _, ex = re.split(r"([eE])", t, maxsplit=1) if re.search(r"[eE]", t) else (t, "", "0")
        um = UNIT_RX.match(s, b)
        if um and MARK.search(d.raw(b, min(um.start(g) for g in ("pct", "w", "x") if um.group(g)))):
            um = None
        nxt = s[b:b + 1]
        glued = bool(not um and nxt.isalpha() and not (nxt in "xX" and s[b + 1:b + 2].isdigit()))
        ar = a - 1 if a and s[a - 1] in "-−+" and (a == 1 or s[a - 2] in " \t\n(=[{$\u00a0\u2009,;:") else a
        out.append(Num(value=D(t), unit=unit_of(um), raw=d.raw(ar, b), line=d.line(a), ctx=context(s, a, b), a=a, b=b,
                       dec=len(mant.partition(".")[2]), exp=int(ex), tok=tok, glued=glued, before=s[max(0, a - 24):a], after=s[b:b + 24],
                       note="read as one number, with plain spaces as thousands separators" if g == "gas" else None))
    for x, y in zip(out, out[1:]):  # noqa: B905
        gap = s[x.b:y.a]
        if x.unit is None and y.unit and (re.fullmatch(r"\s*(?:to|–|—|-|±|\+/-)\s*", gap) or (
                re.fullmatch(r"\s*(?:and|or)\s*", gap) and re.search(r"\b(?:between|from)\s+$", s[:x.a], re.I))):
            x.unit = y.unit
    return out


def extract(text, kind="tex", decimal_comma=False, ledger=False):
    d = Doc(text)
    prepare(d, kind, ledger)
    return numbers(d, decimal_comma)


# ---- ledger and trace --------------------------------------------------------------------------------------------

class Entry:
    def __init__(self, name, num, file, line):
        self.name, self.num, self.file, self.line = name, num, file, line


def split_row(line):
    s = line.strip()
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def read_ledger(path, comma=False):
    with open(path, encoding="utf-8-sig", errors="replace") as fh:
        lines = fh.read().split("\n")
    entries, i = [], 0
    while i < len(lines):
        if not lines[i].lstrip().startswith("|"):
            i += 1
            continue
        j = i
        while j < len(lines) and lines[j].lstrip().startswith("|"):
            j += 1
        rows = [split_row(ln) for ln in lines[i:j]]
        if len(rows) > 2 and all(re.fullmatch(r":?-{2,}:?", c) or not c for c in rows[1]):
            cols = [k for k, c in enumerate(rows[0]) if "value" in c.lower()]
            for r, row in enumerate(rows[2:], 2):
                name = re.sub(r"[*`]", "", row[0]).strip() if row else ""
                for k in cols:
                    if k < len(row):
                        entries += [Entry(name, n, path, i + r + 1) for n in extract(row[k], "plain", comma, ledger=True)]
        i = j
    return entries


def scales(t):
    """The factors by which a text value is compared with a ledger value, each with its reason."""
    if t.unit == "%":
        return [(D(1), None), (D("0.01"), "fraction")]
    if t.unit is None:
        return [(D(1), None), (D(100), "percent")]
    return [(D(1), None)]


def unit_ok(t, e, why):
    u = e.num.unit
    if why == "fraction":
        return u is None
    if why == "percent":
        return u == "%"
    return t.unit == u or t.unit is None or u is None


def note_for(t, e, why):
    u = e.num.unit
    if why:
        return f"ledger holds {'the fraction ' + e.num.raw if why == 'fraction' else e.num.raw + ' %'}"
    if t.unit != u:
        return f"text gives no unit, ledger gives {u}" if t.unit is None else f"text gives {t.unit}, ledger gives no unit"
    return None


def rounds_to(t, x):
    q = D(1).scaleb(t.exp - t.dec)
    if abs(abs(x) - t.value) > q:
        return False
    return any((abs(x) / q).to_integral_value(rounding=r) == t.value / q for r in (ROUND_HALF_UP, ROUND_HALF_EVEN))


def classify(t, by, entries, strict):
    """Return (status, ledger hits, note, tag); the status is traced, rounded, mismatch, untraced or warn."""
    sc = scales(t)
    hits = [(e, note_for(t, e, why)) for k, why in sc for e in by.get(t.value * k, ()) if unit_ok(t, e, why)]
    if hits:
        clean = [h for h in hits if h[1] is None]
        return "traced", hits, (None if clean else hits[0][1]), None
    small = re.fullmatch(r"\d+", t.tok) and t.value <= 10 and t.unit is None
    if not small:
        hits = []
        for e in entries:
            for k, why in sc:
                if unit_ok(t, e, why) and rounds_to(t, e.num.value / k):
                    hits.append((e, note_for(t, e, why)))
        if hits:
            return "rounded", hits, None, None
    bad = [(e, None) for e in by.get(t.value, ()) if not unit_ok(t, e, None)]
    if bad:
        return "mismatch", bad, None, None
    tag = None
    if re.fullmatch(r"\d{4}", t.tok) and 1900 <= t.value <= 2099 and t.unit is None:
        w = re.match(r"\s*([A-Za-z]+)", t.after)
        if (YEAR_BEFORE.search(t.before) or YEAR_AFTER.match(t.after)) and not (w and w.group(1).lower() in NOUNS):
            tag = "year"
    elif small:
        tag = "small integer"
    elif t.glued:
        return "warn", [], None, "digits glued to letters"
    if tag:
        return ("untraced" if strict else "warn"), [], None, tag
    return "untraced", [], None, None


def with_unit(num):
    return f"{num.raw} [{num.unit}]" if num.unit else num.raw


def fmt(path, t, tail=None):
    return f"{path}:{t.line}: {with_unit(t)} | {t.ctx}" + (f" | {tail}" if tail else "")


def ledger_text(e):
    return f"{e.name} {with_unit(e.num)} ({e.file}:{e.line})"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        sys.stderr.write(__doc__)
        return 2
    ap = argparse.ArgumentParser(prog="number_trace.py")
    ap.add_argument("--facts", action="append", required=True, metavar="FILE")
    ap.add_argument("--decimal-comma", action="store_true")
    ap.add_argument("--unused", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("texts", nargs="+", metavar="TEXT")
    a = ap.parse_args(argv)
    entries = []
    try:
        for f in a.facts:
            got = read_ledger(f, a.decimal_comma)
            if not got:
                sys.stderr.write(f"warning: no ledger value in {f} (a table whose header has a cell with the word value)\n")
            entries += got
        docs = []
        for p in a.texts:
            kind, text = read_text(p)
            d = Doc(text)
            prepare(d, kind)
            docs.append((p, numbers(d, a.decimal_comma)))
    except (OSError, zipfile.BadZipFile, KeyError, ET.ParseError) as exc:
        sys.stderr.write(f"error: cannot read {getattr(exc, 'filename', None) or exc}: {exc}\n")
        return 2
    by = {}
    for e in entries:
        by.setdefault(e.num.value, []).append(e)
    res = {k: [] for k in ("traced", "rounded", "mismatch", "untraced", "warn")}
    notes, used = [], set()
    for p, nums in docs:
        for t in nums:
            status, hits, note, tag = classify(t, by, entries, a.strict)
            note = note or t.note
            if status in ("traced", "rounded", "mismatch"):
                used.update(id(e) for e, _ in hits)
            ref = ledger_text(hits[0][0]) if hits else None
            res[status].append(fmt(p, t, "ledger: " + ref if status in ("rounded", "mismatch") else tag))
            if note and status == "traced":
                notes.append(fmt(p, t, f"ledger: {ref} | {note}" if hits else note))
            elif t.note:
                notes.append(fmt(p, t, t.note))
    total = sum(len(v) for v in res.values())
    print(f"numbers found {total}; traced {len(res['traced'])}; rounded {len(res['rounded'])}; unit mismatch "
          f"{len(res['mismatch'])}; untraced {len(res['untraced'])}; warnings {len(res['warn'])}")
    print(f"ledger: {len(entries)} values in {len({e.name for e in entries})} entries from {len(a.facts)} files; "
          f"texts: {len(a.texts)} files")
    sections = [("Untraced", res["untraced"]), ("Unit mismatch", res["mismatch"]), ("Rounded match", res["rounded"]),
                ("Warnings", res["warn"])] + ([("Notes", notes)] if notes else [])
    if a.unused:
        sections.append(("Ledger values not found in the text", [
            f"{e.file}:{e.line}: {e.name} | {with_unit(e.num)}"
            for e in entries if id(e) not in used]))
    for name, lines in sections:
        print(f"\n{name} ({len(lines)}):")
        print("\n".join(lines))
    return 1 if res["untraced"] or res["mismatch"] else 0


if __name__ == "__main__":
    sys.exit(main())
