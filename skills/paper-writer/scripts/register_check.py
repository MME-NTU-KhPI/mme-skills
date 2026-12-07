#!/usr/bin/env python3
"""Measure the register of a paper text: is it plain academic (M45, 2026-11-25), and does it stay inside level B2 of
the CEFR (M46, 2026-11-27)?

Usage: python3 -I register_check.py FILE [FILE ...]   (.tex, .md or .txt; prose only, tables and displays are skipped)

It prints, for all files together and for each file:
  - the mean and median words per sentence, and the share of sentences over 35 words;
  - comma inserts that define a term ("X, the Y of Z, does ..."), per 100 sentences;
  - "of" per sentence, and the share of sentences with three or more "of";
  - the level B2: sentence builds above B2 and general words above B2, each per 100 sentences, and the share of
    sentences with three or more subordinate clauses;
then the sentences with the most flags, so that a writer can fix them first, and every place above level B2.

Reference values (common.md, section 5, "Register"), measured with this script: the body text of the model paper P9
(CEUR Vol-4220, paper 9; Introduction to the end of the Conclusions, captions left out) has
23.4 words per sentence, 2 inserts per 100 sentences, 1.19 "of" per sentence and 12 % of sentences with three or more
"of". A draft of 2026-11-20, which the mentor found too complex, had 23.9, 8, 1.42 and 16 % (Methods 24.5, 11,
1.53 and 19 %). So the length of a sentence was not the problem; its build was.

Level B2 (common.md, section 5, "Level B2"): the eight chapters of the same draft (1,066 sentences) had 19 builds
above B2 (1.8 per 100 sentences), every one a clause as the subject of its sentence ("Whether ... is judged by ...",
"What this work gives is ..."), 17 of them in the Results (5.3 per 100). They had no general word of the list below,
and 1 % of their sentences had three or more subordinate clauses. The target for the builds and the words is none. A term of the field is exempt: the word list below holds only
general words, and a flag is a candidate that the writer judges, not a verdict.
The numbers are a check, not a target to game: a sentence is fixed because it is hard to read, and the count follows.
"""
import re
import statistics
import sys

INSERT = re.compile(r",\s(?:the|a|an|that is|i\.e\.|called)\s[^,.;:]{3,60},")
OF = re.compile(r"\bof\b", re.I)

# Level B2 (M46). Sentence builds above B2: each has a plain form with the subject first (common.md, section 5).
AUX = r"(?:does|do|did|is|are|was|were|has|have|had|can|could|will|would|should|may|might|must)"
BUILDS = [
    # "That error is ..." (a demonstrative) and "Where X holds, Y ..." (an adverbial clause) are not this build.
    ("clause as subject", re.compile(
        r"^(?:Whether|How|What|Why|Which)\b|^That (?:the|a|an|this|these|each|every|no|all|both|its|their)\b"
        r"|^Where\b(?![^,]{0,70},)")),
    ("inversion", re.compile(
        r"^(?:Not only|Nor|Rarely|Seldom|Hardly|Scarcely|No sooner|(?:Under|At|In|On) no [a-z]+)\s+" + AUX + r"\b"
        r"|^Only (?:then|when|after|by|if|in|with)\b[^,.]{0,80}?\s" + AUX + r"\s+(?:the|a|an|this|these|it|they|each)\b")),
    ("inverted conditional", re.compile(r"^(?:Had|Should|Were)\b")),
    ("subjunctive", re.compile(
        r"\b(?:essential|important|necessary|imperative|vital|recommended|suggest(?:s|ed)?|demand(?:s|ed)?"
        r"|requires?|required|propos(?:es|ed)|insist(?:s|ed)?) that [^.;,]{1,60}? be\b|\blest\b", re.I)),
    ("perfect participle", re.compile(r"(?:^|, )[Hh]aving (?:been )?[a-z]+\b|\bhaving been\b")),
    ("absolute clause", re.compile(
        r"\b[Ww]ith (?:the|each|its|their|all|both) [^,.;]{1,40}? (?:being|having been)\b"
        r"|, (?:the|each|its|their) [^,.;]{1,40}? being\b")),
    ("it-cleft", re.compile(r"^It (?:is|was) (?:the|this|these|only|precisely|not) [^,.;]{1,50}? that\b")),
]
SUBORD = re.compile(r"\b(?:that|which|who|whose|because|although|though|whereas|while|if|unless|when|where|whether)\b",
                    re.I)
# General words and phrases above B2, each with its plain form. Terms of the field stay out of this list.
PLAIN = {
    "albeit": "although", "notwithstanding": "despite", "hitherto": "until now", "henceforth": "from here on",
    "heretofore": "until now", "herein": "in this paper", "therein": "in it", "thereof": "of it",
    "thereby": "and so", "whereby": "by which", "wherein": "in which", "thereafter": "after that",
    "insofar as": "as far as", "in so far as": "as far as", "inasmuch as": "because", "hence": "so, therefore",
    "conversely": "in contrast", "nonetheless": "nevertheless", "likewise": "in the same way",
    "accordingly": "therefore", "whilst": "while", "amongst": "among", "aforementioned": "this, or the name again",
    "owing to": "because of", "by virtue of": "because of", "on account of": "because of",
    "in light of": "because of", "in view of": "because of", "prior to": "before", "subsequent to": "after",
    "in lieu of": "in place of", "in conjunction with": "with", "in the vicinity of": "near",
    "a multitude of": "many", "a plethora of": "many", "a myriad of": "many", "with a view to": "to",
    "akin to": "like", "amenable to": "suited to", "commensurate with": "in proportion to",
    "conducive to": "helps", "devoid of": "without", "tantamount to": "equal to", "per se": "itself",
    "elucidate": "explain", "ascertain": "find", "corroborate": "confirm", "substantiate": "support",
    "necessitate": "need", "preclude": "prevent", "impede": "slow", "hinder": "limit", "exacerbate": "worsen",
    "ameliorate": "improve", "alleviate": "reduce", "delineate": "describe", "elicit": "cause",
    "engender": "cause", "entail": "need", "obviate": "remove the need for", "endeavor": "try",
    "endeavour": "try", "commence": "start", "utilize": "use", "utilise": "use", "discern": "see",
    "posit": "assume", "purport": "claim", "juxtapose": "compare", "culminate": "end", "stem from": "come from",
    "underpin": "support", "underscore": "show", "encompass": "cover", "pertain to": "concern",
    "comprise": "consist of", "attain": "reach", "ascribe": "explain by", "ubiquitous": "common",
    "salient": "main", "paramount": "most important", "intricate": "complex", "cumbersome": "hard to use",
    "erroneous": "wrong", "arduous": "hard", "nascent": "new", "judicious": "careful", "stringent": "strict",
    "prohibitive": "too high",
}
WORDS = re.compile(r"\b(" + "|".join(sorted((re.escape(k) for k in PLAIN), key=len, reverse=True)) +
                   r")(?:s|es|d|ed|ing)?\b", re.I)


def strip_tex(t):
    t = re.sub(r"(?<!\\)%.*", "", t)
    t = re.sub(r"\\begin\{(table\*?|figure\*?|equation\*?|align\*?|tabular|longtable)\}.*?\\end\{\1\}", " ", t, flags=re.S)
    t = re.sub(r"\\\[.*?\\\]", " ", t, flags=re.S)
    t = re.sub(r"\$[^$]*\$", "X", t)
    t = re.sub(r"\\(cite|ref|label|eqref|citep|citet)\{[^}]*\}", "", t)
    t = re.sub(r"\\(section|subsection|subsubsection|paragraph)\*?\{[^}]*\}", "\n\n", t)
    t = re.sub(r"\\(emph|textit|textbf|mathrm|text)\{([^}]*)\}", r"\2", t)
    t = re.sub(r"\\begin\{(itemize|enumerate)\}|\\end\{(itemize|enumerate)\}|\\item", "\n\n", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", t)
    return re.sub(r"[{}~]", " ", t)


def strip_md(t):
    t = re.sub(r"```.*?```", " ", t, flags=re.S)
    t = re.sub(r"^\s*(#|\|).*$", "", t, flags=re.M)
    return re.sub(r"[*_`]", "", t)


def sentences(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    t = strip_tex(t) if path.endswith(".tex") else strip_md(t)
    out = []
    for p in re.split(r"\n\s*\n", t):
        p = " ".join(p.split())
        if len(p.split()) <= 25 or "&" in p:
            continue
        out += [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(])", p) if len(s.split()) >= 3]
    return out


def builds(s):
    return [name for name, rx in BUILDS if rx.search(s)]


def words(s):
    return [f"{m.group(0)} -> {PLAIN[m.group(1).lower()]}" for m in WORDS.finditer(s)]


def stats(S):
    n = [len(s.split()) for s in S]
    ofs = [len(OF.findall(s)) for s in S]
    return (f"{len(S)} sentences; words per sentence: mean {statistics.mean(n):.1f}, median {statistics.median(n)}, "
            f"over 35 words {100 * sum(x > 35 for x in n) / len(n):.0f} %; defining comma inserts per 100 sentences "
            f"{100 * sum(len(INSERT.findall(s)) for s in S) / len(S):.0f}; 'of' per sentence {sum(ofs) / len(S):.2f}, "
            f"sentences with 3 or more 'of' {100 * sum(x >= 3 for x in ofs) / len(S):.0f} %; level B2: builds above "
            f"B2 per 100 sentences {100 * sum(len(builds(s)) for s in S) / len(S):.1f}, general words above B2 per "
            f"100 sentences {100 * sum(len(words(s)) for s in S) / len(S):.1f}, sentences with 3 or more "
            f"subordinate clauses {100 * sum(len(SUBORD.findall(s)) >= 3 for s in S) / len(S):.0f} %")


def main(files):
    rows, every = [], []
    for f in files:
        S = sentences(f)
        if S:
            rows.append(f"{f}: {stats(S)}")
            every += [(f, s) for s in S]
    if not every:
        sys.exit("no prose found")
    print("ALL: " + stats([s for _, s in every]))
    print("\n".join(rows))
    flagged, above = [], []
    for f, s in every:
        b2 = builds(s) + words(s)
        flags = [x for x, on in (("long", len(s.split()) > 35), ("of-chain", len(OF.findall(s)) >= 3),
                                 ("insert", bool(INSERT.search(s))),
                                 ("3+ clauses", len(SUBORD.findall(s)) >= 3)) if on] + b2
        if flags:
            flagged.append((len(flags), len(s.split()), f, flags, s))
        if b2:
            above.append((f, b2, s))
    flagged.sort(reverse=True)
    print(f"\nSentences to fix first ({len(flagged)} flagged; the 15 worst):")
    for _, n, f, flags, s in flagged[:15]:
        print(f"- [{', '.join(flags)}; {n} words] {f.rsplit('/', 1)[-1]}: {s[:300]}")
    print(f"\nAbove level B2 (M46; {len(above)} sentences; a term of the field is exempt, so judge each place):")
    for f, b2, s in above[:60]:
        print(f"- [{'; '.join(b2)}] {f.rsplit('/', 1)[-1]}: {s[:200]}")
    if len(above) > 60:
        print(f"- ... and {len(above) - 60} more; run the script on one chapter to see them all")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
