"""Known answers for skills/paper-writer/scripts/cite_check.py. Every text and card here is synthetic."""
import importlib.util
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "paper-writer" / "scripts" / "cite_check.py"
spec = importlib.util.spec_from_file_location("cite_check", SCRIPT)
cc = importlib.util.module_from_spec(spec)
sys.modules["cite_check"] = cc
spec.loader.exec_module(cc)

Q = "the network reproduces the local stress field with an error below two percent"
Q_JONES = "the surrogate runs in milliseconds on a single graphics card"
Q_HYPH = "the well-known grain boundary effect dominates the local stress response in steel"
Q_DASH = "the stress rises by 5-10 percent in the thin layers of the sample"
Q_ACCENT = "the M\u00fcller model predicts the stress field with an error of two percent"


def card_text(key, read_at="full text", rows=(("networks learn stress fields", Q, "p. 5"),), didnot="It did not test steel.",
              origin="Netherlands; Germany, Ukraine"):
    lines = [f"# {key}", "", "Reference: A. Author, 2019, A title, A journal", "DOI: none"]
    if read_at is not None:
        lines.append(f"Read at: {read_at}")
    lines.append("Read on: 2026-12-18")
    if origin is not None:
        lines.append(f"Origin: {origin}")
    lines += ["", "## Claims used in the paper",
              "| claim | quote (at most 25 words) | page or section |", "|---|---|---|"]
    lines += [f"| {c} | {q} | {p} |" for c, q, p in rows]
    lines += ["", "## What it did not do", didnot, ""]
    return "\n".join(lines)


def make_cards(tmp_path, **cards):
    d = tmp_path / "cards"
    d.mkdir(exist_ok=True)
    for key, text in cards.items():
        (d / f"{key}.md").write_text(text, encoding="utf-8")
    return d


STANDARD = {
    "smith2019": card_text("smith2019"),
    "jones2020": card_text("jones2020", "abstract", (("networks are fast", Q_JONES, "abstract"),)),
    "lee2021": card_text("lee2021", "metadata", (("a fast solver", "fast solver quote text here for the test only", "p. 1"),)),
    "hyph": card_text("hyph", rows=(("a known effect", Q_HYPH, "p. 2"),)),
    "dash": card_text("dash", rows=(("a rise", Q_DASH, "Sec. 3"),)),
    "accent": card_text("accent", rows=(("a model", Q_ACCENT, "p. 9"),)),
}


def run(capsys, tmp_path, text, name="paper.tex", cards=None, flags=(), bib=None, claims=None):
    d = make_cards(tmp_path, **(STANDARD if cards is None else cards))
    t = tmp_path / name
    t.write_text(text, encoding="utf-8")
    args = ["--cards", str(d)]
    if bib is not None:
        b = tmp_path / "refs.bib"
        b.write_text(bib, encoding="utf-8")
        args += ["--bib", str(b)]
    if claims:
        args += ["--claims", str(tmp_path / claims)]
    code = cc.main(args + list(flags) + [str(t)])
    return code, capsys.readouterr().out, str(t), str(d)


def sections(out):
    res, cur = {}, None
    for ln in out.splitlines()[1:]:
        m = re.match(r"^(Errors|Warnings) \((\d+)\):$", ln)
        if m:
            cur = m.group(1)
            res[cur] = []
        elif cur and ln.strip():
            res[cur].append(ln)
    return res


def header(out):
    return out.splitlines()[0]


# ---- citations found ----------------------------------------------------------------------------------------------

def test_clean_paper(capsys, tmp_path):
    text = "Networks learn stress fields \\cite{smith2019}.\nAnother network was fast~\\citep[p.~3]{jones2020}.\n"
    code, out, _, _ = run(capsys, tmp_path, text, cards={k: STANDARD[k] for k in ("smith2019", "jones2020")})
    assert code == 0
    assert header(out) == "citations found 2; keys 2; cards 2; errors 0; warnings 0"
    assert sections(out) == {"Errors": [], "Warnings": []}


def test_every_latex_cite_command(capsys, tmp_path):
    text = ("A \\cite{k1}. B \\citep{k2}. C \\citet[see][p.~4]{k3}. D \\citealp{k4}. E \\citeauthor{k5}. F \\citeyear{k6}.\n"
            "G \\parencite{k7}. H \\textcite{k8}. I \\autocite[5]{k9, k10}. J \\cite{ k11 ,\n k12 }. K \\nocite{*}.\n")
    code, out, _, _ = run(capsys, tmp_path, text, cards={})
    keys = re.findall(r"no card for key (\S+)", out)
    assert keys == [f"k{i}" for i in range(1, 13)]
    assert code == 1 and header(out) == "citations found 12; keys 12; cards 0; errors 12; warnings 0"


def test_pandoc_cites(capsys, tmp_path):
    text = ("A [@a1; @a2]. B [@a3, p. 5]. C @a4 says so. D [-@a5]. E mail me@x.org or `@code`.\n\n"
            "```\n@fenced\n```\n")
    code, out, _, _ = run(capsys, tmp_path, text, name="paper.md", cards={})
    assert re.findall(r"no card for key (\S+)", out) == ["a1", "a2", "a3", "a4", "a5"]
    assert header(out) == "citations found 5; keys 5; cards 0; errors 5; warnings 0"


def test_missing_card_error_line(capsys, tmp_path):
    code, out, t, _ = run(capsys, tmp_path, "One.\nTwo \\cite{smith2019,ghost} and \\cite{ghost}.\n")
    assert code == 1
    line = sections(out)["Errors"][0]
    assert line.startswith(f"{t}:2: no card for key ghost") and " | " in line
    assert len(sections(out)["Errors"]) == 1


def test_comments_and_escaped_percent(capsys, tmp_path):
    text = "% \\cite{ghost1}\nA gain of 5\\% \\cite{ghost2}. % \\cite{ghost3}\n"
    code, out, _, _ = run(capsys, tmp_path, text, cards={})
    assert re.findall(r"no card for key (\S+)", out) == ["ghost2"]


def test_docx(capsys, tmp_path):
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    paras = ["Claim one [@ghost].", "Claim two [@smith2019]."]
    body = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paras)
    d = tmp_path / "paper.docx"
    with zipfile.ZipFile(d, "w") as z:
        z.writestr("word/document.xml", f'<?xml version="1.0"?><w:document {ns}><w:body>{body}</w:body></w:document>')
    cards = make_cards(tmp_path, **STANDARD)
    code = cc.main(["--cards", str(cards), str(d)])
    out = capsys.readouterr().out
    assert code == 1 and sections(out)["Errors"][0].startswith(f"{d}:1: no card for key ghost")
    assert header(out).startswith("citations found 2; keys 2;")


# ---- bib ----------------------------------------------------------------------------------------------------------

BIB = """@article{smith2019,
  title = {X},
  year = {2019}
}

@book{ orphan2000 ,
  title = {Y}
}
@comment{nothing,}
@string{foo = "bar"}
"""


def test_bib(capsys, tmp_path):
    cards = {"smith2019": STANDARD["smith2019"], "nobib2018": card_text("nobib2018"), "lonely1999": card_text("lonely1999")}
    code, out, t, d = run(capsys, tmp_path, "A \\cite{smith2019}. B \\cite{nobib2018}.\n", cards=cards, bib=BIB)
    assert code == 1
    assert header(out) == "citations found 2; keys 2; cards 3; errors 1; warnings 3"
    err = sections(out)["Errors"][0]
    assert err.startswith(f"{t}:1: no bib entry for key nobib2018")
    warn = "\n".join(sections(out)["Warnings"])
    assert f"{d}/lonely1999.md:1: card has no bib entry" in warn
    assert f"{d}/nobib2018.md:1: card has no bib entry" in warn
    assert f"refs.bib:{BIB.splitlines().index('@book{ orphan2000 ,') + 1}: bib entry orphan2000 is never cited" in warn


def test_no_bib_checks_without_the_flag(capsys, tmp_path):
    code, out, _, _ = run(capsys, tmp_path, "A \\cite{smith2019}.\n")
    assert code == 0 and "bib" not in out


# ---- card form ---------------------------------------------------------------------------------------------------

def test_card_form(capsys, tmp_path):
    def words(n):
        return " ".join(["alpha"] * n)

    cards = {
        "ok1": card_text("ok1"),
        "noread": card_text("noread", None),
        "weird": card_text("weird", "skimmed"),
        "noclaims": card_text("noclaims", rows=()),
        "nopage": card_text("nopage", rows=(("claim", Q, ""),)),
        "longq": card_text("longq", rows=(("claim", words(26), "p. 1"),)),
        "edge25": card_text("edge25", rows=(("claim", words(25), "p. 1"),)),
    }
    code, out, _, d = run(capsys, tmp_path, "No citation here.\n", cards=cards)
    assert code == 1
    assert header(out) == "citations found 0; keys 0; cards 7; errors 2; warnings 3"
    errs, warns = "\n".join(sections(out)["Errors"]), "\n".join(sections(out)["Warnings"])
    assert f"{d}/noread.md:" in errs and "Read at" in errs
    assert f"{d}/weird.md:5:" in errs and "skimmed" in errs
    assert f"{d}/noclaims.md:" in warns and "no claims row" in warns
    assert f"{d}/nopage.md:" in warns and "no page or section" in warns
    assert f"{d}/longq.md:" in warns and "26 words" in warns
    assert "edge25" not in out


def test_origin_of_a_card(capsys, tmp_path):
    cards = {
        "good": card_text("good"),
        "publisher": card_text("publisher", origin="russia; Germany"),
        "affiliation": card_text("affiliation", origin="USA; France, " + "russian federation".title()),
        "prussian": card_text("prussian", origin="USA; Prussian Academy, Germany"),
        "none": card_text("none", origin=None),
        "template": card_text("template", origin="<the country of the publisher; the country of each affiliation>"),
    }
    code, out, _, d = run(capsys, tmp_path, "No citation here.\n", cards=cards)
    assert code == 1
    errs, warns = sections(out)["Errors"], sections(out)["Warnings"]
    assert len(errs) == 2 and len(warns) == 2
    assert all("(C21)" in e for e in errs + warns)
    assert any(f"{d}/publisher.md:7:" in e for e in errs) and any("/affiliation.md:7:" in e for e in errs)
    assert any("/none.md:" in w for w in warns) and any("/template.md:" in w for w in warns)


def test_template_row_is_no_claim(capsys, tmp_path):
    cards = {"tmpl": card_text("tmpl", rows=(("<what the paper says the work showed>", "<quote copied from the source>", "<p. 5, Sec. 3.2>"),))}
    code, out, _, _ = run(capsys, tmp_path, "Nothing.\n", cards=cards)
    assert code == 0 and "no claims row" in out and header(out).endswith("errors 0; warnings 1")


# ---- metadata and abstract --------------------------------------------------------------------------------------

def test_metadata_and_abstract(capsys, tmp_path):
    text = ("Line one claim \\cite{lee2021}.\nLine two with 3.2 percent \\cite{jones2020}.\n"
            "Line three without any number \\cite{jones2020}.\nLine four joint \\cite{smith2019,lee2021}.\n")
    code, out, t, _ = run(capsys, tmp_path, text, cards={k: STANDARD[k] for k in ("smith2019", "jones2020", "lee2021")})
    assert code == 1
    assert header(out) == "citations found 5; keys 3; cards 3; errors 2; warnings 1"
    errs = sections(out)["Errors"]
    assert errs[0].startswith(f"{t}:1:") and "lee2021" in errs[0] and "metadata" in errs[0]
    assert errs[1].startswith(f"{t}:4:") and "lee2021" in errs[1] and "smith2019" not in errs[1].split(" | ")[0]
    warn = sections(out)["Warnings"]
    assert len(warn) == 1 and warn[0].startswith(f"{t}:2:") and "abstract" in warn[0] and "jones2020" in warn[0]


# ---- quotations --------------------------------------------------------------------------------------------------

OK_QUOTES = [
    "As they write, ``The network reproduces the local stress field with an error below two percent.'' \\cite{smith2019}.",
    "As they write, \\enquote{the network reproduces the local stress field with an error below two percent}~\\cite{smith2019}.",
    'As they write, "the network reproduces the local stress field with an error below two percent" \\cite{smith2019}.',
    "As they write, \u201cthe network reproduces the local stress field with an error below two percent\u201d \\cite{smith2019}.",
    "As they write, \u00abthe network reproduces the local stress field with an error below two percent\u00bb \\cite{smith2019}.",
    "As they write, `the network reproduces the local stress field with an error below two percent' \\cite{smith2019}.",
    "As they write, ``the network   reproduces the local\nstress field with an error below\ntwo percent'' \\cite{smith2019}.",
    "As they write, ``the \\emph{network} reproduces the local stress field with an error below two percent'' \\cite{smith2019}.",
    "As they write, ``the network re-\nproduces the local stress field with an error below two percent'' \\cite{smith2019}.",
    "As they write, ``the network reproduces ... below two percent'' \\cite{smith2019}.",
    "As they write, ``the network reproduces [...] below two percent'' \\cite{smith2019}.",
    "As they write, ``the network reproduces \\ldots{} below two percent'' \\cite{smith2019}.",
    "As they write, ``the network reproduces the local stress field'' \\cite{smith2019}.",
    "As they write, ``the local stress field'' \\cite{jones2020}.",
    "As they write, ``the well known grain boundary effect dominates the local stress response in steel'' \\cite{hyph}.",
    "As they write, ``the well-\nknown grain boundary effect dominates the local stress response in steel'' \\cite{hyph}.",
    "As they write, ``the stress rises by 5--10 percent in the thin layers of the sample'' \\cite{dash}.",
    "As they write, ``the stress rises by 5\u201310 percent in the thin layers of the sample'' \\cite{dash}.",
    "As they write, ``the M\\\"uller model predicts the stress field with an error of two percent'' \\cite{accent}.",
    "As they write, ``the M{\\\"u}ller model predicts the stress field with an error of two percent'' \\cite{accent}.",
    "As they write, ``the Muller model predicts the stress field with an error of two percent'' \\cite{accent}.",
]


@pytest.mark.parametrize("text", OK_QUOTES, ids=[f"ok{i}" for i in range(len(OK_QUOTES))])
def test_quotation_found(capsys, tmp_path, text):
    code, out, _, _ = run(capsys, tmp_path, text + "\n")
    assert code == 0, out
    assert header(out).endswith("errors 0; warnings 0"), out


BAD_QUOTES = [
    "``the network predicts the local stress field with an error below two percent'' \\cite{smith2019}.",
    "``the network reproduces the local stress field with an error below three percent'' \\cite{smith2019}.",
    "``below two percent ... the network reproduces'' \\cite{smith2019}.",
    "``the surrogate runs in milliseconds on a single graphics card'' \\cite{smith2019}.",
    "``the network reproduces below two percent'' \\cite{smith2019}.",
    "``the network reproduces the local stress field with an error below two percent'' \\cite{jones2020}.",
    "``the network reproduces the local stress field with an error below two percent'' \\cite{ghost}.",
]


@pytest.mark.parametrize("text", BAD_QUOTES, ids=[f"bad{i}" for i in range(len(BAD_QUOTES))])
def test_quotation_not_found(capsys, tmp_path, text):
    code, out, t, _ = run(capsys, tmp_path, "Intro.\n" + text + "\n")
    errs = sections(out)["Errors"]
    assert code == 1
    assert any(f"{t}:2:" in e and ("not found" in e or "no card" in e) for e in errs), out


def test_short_quotation_is_not_checked(capsys, tmp_path):
    code, out, _, _ = run(capsys, tmp_path, "``a wrong five word quote'' \\cite{smith2019}.\n")
    assert code == 0 and header(out).endswith("errors 0; warnings 0")


def test_quotation_without_citation_warns(capsys, tmp_path):
    text = "Intro.\nAs they write, ``" + Q + "'' and so on.\n"
    code, out, t, _ = run(capsys, tmp_path, text)
    assert code == 0 and header(out).endswith("errors 0; warnings 1")
    assert sections(out)["Warnings"][0].startswith(f"{t}:2:") and "no citation" in sections(out)["Warnings"][0]


def test_quotation_with_a_citation_in_the_paragraph(capsys, tmp_path):
    ok = "As they write, ``" + Q + "''. This holds for fields \\cite{smith2019}.\n"
    code, out, _, _ = run(capsys, tmp_path, ok)
    assert code == 0 and header(out).endswith("errors 0; warnings 1") and "no citation in its sentence" in out
    bad = ok.replace("local stress", "global stress")
    code, out, _, _ = run(capsys, tmp_path, bad)
    assert code == 1 and "not found" in sections(out)["Errors"][0]


def test_markdown_block_quote(capsys, tmp_path):
    ok = "Intro text.\n\n> The network reproduces the local stress field with an error below two percent [@smith2019, p. 5]\n\nNext.\n"
    code, out, _, _ = run(capsys, tmp_path, ok, name="paper.md")
    assert code == 0 and header(out).endswith("errors 0; warnings 0")
    bad = ok.replace("reproduces", "estimates")
    code, out, t, _ = run(capsys, tmp_path, bad, name="paper.md")
    assert code == 1 and sections(out)["Errors"][0].startswith(f"{t}:3:")


def test_card_quote_with_an_ellipsis_keeps_its_gap(capsys, tmp_path):
    cards = {"gap": card_text("gap", rows=(("a claim", '"the network reproduces ... below two percent"', "p. 5"),))}
    ok = "``the network reproduces ... below two percent'' \\cite{gap}.\n"
    code, out, _, _ = run(capsys, tmp_path, ok, cards=cards)
    assert code == 0
    bad = "``the network reproduces below two percent'' \\cite{gap}.\n"
    code, out, _, _ = run(capsys, tmp_path, bad, cards=cards)
    assert code == 1


# ---- claims list -------------------------------------------------------------------------------------------------

def test_claims_file(capsys, tmp_path):
    text = ("Networks learn stress fields \\cite{smith2019}.\n"
            "They are \\emph{fast} \\citep[p.~3]{jones2020,ghost}. No citation here.\n")
    code, out, t, _ = run(capsys, tmp_path, text, cards={k: STANDARD[k] for k in ("smith2019", "jones2020")}, claims="claims.md")
    body = (tmp_path / "claims.md").read_text(encoding="utf-8")
    assert f"## {t}:1" in body and f"## {t}:2" in body
    assert body.count("\n## ") + body.startswith("## ") == 2
    assert "Sentence: Networks learn stress fields [smith2019]." in body
    assert "Sentence: They are fast [jones2020, ghost]." in body and "\\emph" not in body
    assert "Keys: smith2019" in body and "Keys: jones2020, ghost" in body
    assert "smith2019 (Read at: full text)" in body and "jones2020 (Read at: abstract)" in body
    assert f"claim: networks learn stress fields | quote: {Q} | where: p. 5" in body
    assert "did not do: It did not test steel." in body
    assert "ghost: no card" in body
    assert "No citation here" not in body


def test_tex_specials_in_the_claims_sentence(capsys, tmp_path):
    text = "A gain of 5\\% and R\\&D in M\\\"uller's {braced} work, $\\sigma_1 = 3$, \\cite{smith2019}.\n"
    run(capsys, tmp_path, text, claims="claims.md")
    body = (tmp_path / "claims.md").read_text(encoding="utf-8")
    assert "Sentence: A gain of 5% and R&D in M\u00fcller's braced work, $\\sigma_1 = 3$, [smith2019]." in body


def test_claims_cap(capsys, tmp_path):
    text = "".join(f"Claim number {chr(97 + i % 26)}{chr(97 + i // 26)} \\cite{{smith2019}}.\n" for i in range(203))
    run(capsys, tmp_path, text, claims="claims.md")
    body = (tmp_path / "claims.md").read_text(encoding="utf-8")
    assert len(re.findall(r"^## ", body, flags=re.M)) == 200
    assert "3 more entries left out" in body


def test_cite_after_the_period_and_abbreviations(capsys, tmp_path):
    text = "First claim here. [@lee2021] Second sentence is here. As shown by Smith et al. [@smith2019], the effect is large. A third.\n"
    code, out, t, _ = run(capsys, tmp_path, text, name="paper.md", claims="claims.md")
    body = (tmp_path / "claims.md").read_text(encoding="utf-8")
    assert "Sentence: First claim here. [lee2021]" in body and "Second sentence" not in body.split("Keys: lee2021")[0].split("Sentence:")[-1]
    assert "Sentence: As shown by Smith et al. [smith2019], the effect is large." in body
    assert "A third" not in body
    assert sections(out)["Errors"][0].startswith(f"{t}:1:")


# ---- findings of the code review ----------------------------------------------------------------------------------

def test_a_sentence_that_ends_with_an_abbreviation_word_still_ends(capsys, tmp_path):
    text = "The effect is large [@smith2019], no. The next one is small [@jones2020]. Finally, see ref. [@smith2019].\n"
    run(capsys, tmp_path, text, name="paper.md", claims="claims.md")
    body = (tmp_path / "claims.md").read_text(encoding="utf-8")
    assert "Sentence: The effect is large [smith2019], no." in body
    assert "Sentence: The next one is small [jones2020]." in body
    assert body.count("## ") == 3


@pytest.mark.parametrize("sentence", ["As in Fig. 3 [@smith2019], it holds.", "As in Fig. A1 [@smith2019], it holds.",
                                      "As in Eq. (3) [@smith2019], it holds.", "As in No. 5 [@smith2019], it holds.",
                                      "As on p. 5 [@smith2019], it holds.", "As in Sec. 3.2 [@smith2019], it holds.",
                                      "As in Ref. [3] and [@smith2019], it holds."])
def test_a_numbered_abbreviation_does_not_split_a_sentence(capsys, tmp_path, sentence):
    run(capsys, tmp_path, sentence + "\n", name="paper.md", claims="claims.md")
    body = (tmp_path / "claims.md").read_text(encoding="utf-8")
    assert f"Sentence: {sentence.replace('@smith2019', 'smith2019')}" in body
    assert body.count("## ") == 1


def test_a_claims_row_that_starts_with_claim_is_kept(capsys, tmp_path):
    quote = "we found that dropout helps clearly in every single run"
    cards = {"smith2019": card_text("smith2019", rows=(("Claim that dropout helps", quote, "Section 4"),))}
    code, out, _, _ = run(capsys, tmp_path, f"They report \u201c{quote}\u201d [@smith2019].\n", name="paper.md", cards=cards)
    assert code == 0 and header(out) == "citations found 1; keys 1; cards 1; errors 0; warnings 0"


def test_docx_text_box_fallback_is_read_once(capsys, tmp_path):
    ns = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
          'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"')
    box = "<w:p><w:r><w:t>Boxed claim [@smith2019].</w:t></w:r></w:p>"
    body = ("<w:p><w:r><w:t>Plain claim [@smith2019].</w:t></w:r></w:p>"
            f"<w:p><w:r><mc:AlternateContent><mc:Choice><w:txbxContent>{box}</w:txbxContent></mc:Choice>"
            f"<mc:Fallback><w:txbxContent>{box}</w:txbxContent></mc:Fallback></mc:AlternateContent></w:r></w:p>")
    d = tmp_path / "paper.docx"
    with zipfile.ZipFile(d, "w") as z:
        z.writestr("word/document.xml", f'<?xml version="1.0"?><w:document {ns}><w:body>{body}</w:body></w:document>')
    cards = make_cards(tmp_path, **STANDARD)
    cc.main(["--cards", str(cards), str(d)])
    assert header(capsys.readouterr().out).startswith("citations found 2; keys 1;")


# ---- the command line --------------------------------------------------------------------------------------------

def test_cli_isolated(tmp_path):
    cards = make_cards(tmp_path, smith2019=STANDARD["smith2019"])
    t = tmp_path / "paper.tex"
    t.write_text("A \\cite{smith2019}. B \\cite{ghost}.\n", encoding="utf-8")
    out_md = tmp_path / "claims.md"
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--cards", str(cards), "--claims", str(out_md), str(t)],
                       capture_output=True, text=True)
    assert r.returncode == 1 and r.stderr == ""
    assert r.stdout.splitlines()[0] == "citations found 2; keys 2; cards 1; errors 1; warnings 0"
    assert out_md.read_text(encoding="utf-8").startswith("# ")
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--cards", str(tmp_path / "nodir"), str(t)],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "nodir" in r.stderr
    r = subprocess.run([sys.executable, "-I", str(SCRIPT)], capture_output=True, text=True)
    assert r.returncode == 2 and "Usage" in (r.stdout + r.stderr)


MALFORMED = ["", "\n\n", "\\cite{", "\\cite{a", "\\cite[", "[@", "[@a", "@", "``", "\u201c", "\"", "$", "$$ \\cite{a}", "\\enquote{",
             "\\begin{quote}", "> ", "```\n@a", "<!--", "\\footnote{", "\\section{", "\x01 0 \x02", "\x04 0 \x05", "\\item", "&&", "\\\\"]


@pytest.mark.parametrize("text", MALFORMED, ids=[repr(t) for t in MALFORMED])
@pytest.mark.parametrize("name", ["bad.tex", "bad.md"])
def test_malformed_input_does_not_crash(capsys, tmp_path, text, name):
    code, out, _, _ = run(capsys, tmp_path, text, name=name, claims="claims.md")
    assert code in (0, 1) and out.startswith("citations found ")
