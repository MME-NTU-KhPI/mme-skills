#!/usr/bin/env python3
"""List every letter of the mathematics of a paper with its forms, its files and its first use in each file, so that
a reader can find a letter with two meanings (the rule "one letter, one meaning", a rule of the user of 2026-12-14;
common.md, section 11, C3).

Usage: python3 -I symbol_check.py FILE [FILE ...]   (.tex chapter and supplement files)

For each base letter (Latin, Greek, calligraphic, bold) it prints each form with its count (the letter alone, with a
subscript, as an index), then one line for each file with the text around the first use of the letter there. Read the
lines of each letter and say what it means in each file. The script cannot see meanings: two meanings often share one
form (p for a pressure and p(y) for a density), so every letter is read, not only those with several forms. Letters
in upright type (\\mathrm, \\text, \\operatorname) are left out, because an upright operator, constant or label is
exempt from the rule.

Measured on the 8 chapter files and 4 supplement files of a journal draft of 2026-12-10 that joins mechanics and
statistics: the first uses showed p as a density in one chapter and as the lumen pressure in another, and sigma as a
stress and, with a subscript, as the standard deviation of a noise.
"""
import re
import sys
from collections import Counter, defaultdict

GREEK = ("alpha beta gamma delta epsilon varepsilon zeta eta theta vartheta iota kappa lambda mu nu xi pi varpi rho "
         "varrho sigma varsigma tau upsilon phi varphi chi psi omega Gamma Delta Theta Lambda Xi Pi Sigma Upsilon Phi "
         "Psi Omega ell").split()
MATH = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$|\\\[(.+?)\\\]|\\begin\{(equation|align|gather|multline|aligned|split)\*?\}"
                  r"(.+?)\\end\{\4\*?\}", re.S)
UPRIGHT = re.compile(r"\\(?:text|textrm|textit|textbf|mathrm|operatorname|label|eqref|ref|cite|textsuperscript)"
                     r"\{[^{}]*\}|\\(?:begin|end)\{[A-Za-z*]+\}")
ATOM = re.compile(r"(\\math(?:cal|bb)\{[A-Z]\}|\\mathbf\{[A-Za-z]\}|\\boldsymbol\{\\?[A-Za-z]+\}|\\(?:" + "|".join(GREEK)
                  + r")(?![A-Za-z])|(?<![A-Za-z\\])[A-Za-z](?![A-Za-z]))(_\{[^{}]*\}|_\\[A-Za-z]+|_[A-Za-z0-9])?")


def scan(paths):
    forms = defaultdict(Counter)
    first = defaultdict(dict)
    for path in paths:
        name = path.rsplit("/", 1)[-1]
        with open(path, encoding="utf-8") as fh:
            text = re.sub(r"(?<!\\)%.*", "", fh.read())
        for m in MATH.finditer(text):
            body = UPRIGHT.sub(" ", next(g for g in (m.group(1), m.group(2), m.group(3), m.group(5)) if g))
            for a in ATOM.finditer(body):
                base = a.group(1)
                forms[base][base + (a.group(2) or "")] += 1
                if name not in first[base]:
                    around = text[max(0, m.start() - 70):min(len(text), m.end() + 50)]
                    first[base][name] = " ".join(around.split())
    return forms, first


def main(paths):
    forms, first = scan(paths)
    print(f"{len(forms)} letters in {len(paths)} files. For each letter: its forms, then its first use in each file. "
          "One letter, one meaning (C3).")
    for base in sorted(forms, key=lambda b: (b.lower().lstrip("\\"), b)):
        print(f"{base:<14} {'  '.join(f'{k}:{v}' for k, v in forms[base].most_common())}")
        for name, around in first[base].items():
            print(f"    {name}: ...{around}...")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
