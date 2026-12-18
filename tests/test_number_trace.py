"""Known answers for skills/paper-writer/scripts/number_trace.py. Every text here is synthetic."""
import importlib.util
import re
import subprocess
import sys
import zipfile
from decimal import Decimal as D
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "paper-writer" / "scripts" / "number_trace.py"
spec = importlib.util.spec_from_file_location("number_trace", SCRIPT)
nt = importlib.util.module_from_spec(spec)
sys.modules["number_trace"] = nt
spec.loader.exec_module(nt)

FACTS = """# Brief

## Notation
| symbol | meaning | unit | first defined in |
|---|---|---|---|
| $E$ | modulus 999 | GPa | Methods |

## Facts ledger
| fact or number | value with its unit | data set and condition | source | used in |
|---|---|---|---|---|
| weights | 12,345,678 weights | final net | S1 | Methods |
| latency | 3.2 ms | one GPU | S2 | Results |
| test error | 0.63 % | grid | S3 | Results |
| net shape | width 32, modes 8 | final net | S1 | Methods |
| speed-up | 12.5 times | vs solver | S4 | Results |
| rounding case | 12.346 | x | S5 | Results |
| share | 0.041 | x | S6 | Results |
"""


def facts_line(name, facts=FACTS):
    return next(i for i, ln in enumerate(facts.splitlines(), 1) if ln.startswith(f"| {name} |"))


def vals(text, kind="plain", comma=False):
    return [(n.value, n.unit) for n in nt.extract(text, kind, comma)]


def run(capsys, tmp_path, text, name="paper.tex", facts=FACTS, flags=(), more_facts=()):
    f = tmp_path / "brief.md"
    f.write_text(facts, encoding="utf-8")
    t = tmp_path / name
    t.write_text(text, encoding="utf-8")
    args = ["--facts", str(f)]
    for i, extra in enumerate(more_facts):
        g = tmp_path / f"more{i}.md"
        g.write_text(extra, encoding="utf-8")
        args += ["--facts", str(g)]
    code = nt.main(args + list(flags) + [str(t)])
    return code, capsys.readouterr().out, str(t), str(f)


def sections(out):
    res, cur = {}, None
    for ln in out.splitlines()[1:]:
        m = re.match(r"^(.+?) \((\d+)\):$", ln)
        if m:
            cur = m.group(1)
            res[cur] = []
        elif cur and ln.strip():
            res[cur].append(ln)
    return res


# ---- number forms -------------------------------------------------------------------------------------------------

PLAIN_FORMS = [
    ("0.95", [(D("0.95"), None)]),
    ("0,95", [(D(0), None), (D(95), None)]),
    ("1,234 and 12,345,678", [(D(1234), None), (D(12345678), None)]),
    ("12\u2009345\u2009678", [(D(12345678), None)]),
    ("12\u00a0345\u00a0678", [(D(12345678), None)]),
    ("12 345 678", [(D(12345678), None)]),
    ("12 345", [(D(12), None), (D(345), None)]),
    ("1e-3", [(D("0.001"), None)]),
    ("3.75e-4", [(D("0.000375"), None)]),
    ("3.75E-4", [(D("0.000375"), None)]),
    ("$10^{-10}$", [(D("1e-10"), None)]),
    ("$3.75 \\times 10^{-4}$", [(D("0.000375"), None)]),
    ("$3.75\\cdot10^{-4}$", [(D("0.000375"), None)]),
    ("10\u207b\u00b9\u2070", [(D("1e-10"), None)]),
    ("3.75 \u00d7 10\u207b\u2074", [(D("0.000375"), None)]),
    ("\u22123.2 %", [(D("3.2"), "%")]),
    ("-3.2 %", [(D("3.2"), "%")]),
    ("5 to 10", [(D(5), None), (D(10), None)]),
    ("5\u201310", [(D(5), None), (D(10), None)]),
    ("5-10", [(D(5), None), (D(10), None)]),
    ("5 to 10 ms", [(D(5), "ms"), (D(10), "ms")]),
    ("3.2 \u00b1 0.1 %", [(D("3.2"), "%"), (D("0.1"), "%")]),
    ("64\u00d764\u00d764 grid", [(D(64), None)] * 3),
    ("64x64", [(D(64), None)] * 2),
    ("32^3 grid", [(D(32), None)]),
]


@pytest.mark.parametrize("text,expected", PLAIN_FORMS, ids=[t for t, _ in PLAIN_FORMS])
def test_plain_forms(text, expected):
    assert vals(text) == expected


TEX_FORMS = [
    (r"12\,345\,678", [(D(12345678), None)]),
    (r"12{,}345{,}678", [(D(12345678), None)]),
    (r"12~345~678", [(D(12345678), None)]),
    (r"$3.75 \times 10^{-4}$", [(D("0.000375"), None)]),
    (r"$3.75\times10^{-4}$", [(D("0.000375"), None)]),
    (r"$10^{-10}$", [(D("1e-10"), None)]),
    (r"$\lambda = 4.18$", [(D("4.18"), None)]),
    (r"3.2\,\%", [(D("3.2"), "%")]),
    (r"3.2\%", [(D("3.2"), "%")]),
    (r"\SI{3.2}{\milli\second}", [(D("3.2"), "ms")]),
    (r"\SI{70}{\giga\pascal}", [(D(70), "GPa")]),
    (r"\num{3.75e-4}", [(D("0.000375"), None)]),
    (r"5\,\mathrm{ms}", [(D(5), "ms")]),
    (r"5 per cent", [(D(5), "%")]),
    (r"\textbf{12} and \emph{0.5}", [(D(12), None), (D("0.5"), None)]),
    (r"\caption{A run of 250 volumes.}", [(D(250), None)]),
    (r"Text 5\% of 777 % comment 888", [(D(5), "%"), (D(777), None)]),
    (r"$\frac{1}{3}$", [(D(1), None), (D(3), None)]),
]


@pytest.mark.parametrize("text,expected", TEX_FORMS, ids=[t for t, _ in TEX_FORMS])
def test_tex_forms(text, expected):
    assert vals(text, "tex") == expected


def test_decimal_comma_flag():
    assert vals("0,95", comma=True) == [(D("0.95"), None)]
    assert vals("3,75 \u00d7 10\u207b\u2074", comma=True) == [(D("0.000375"), None)]
    assert vals("12 345 678,5", comma=True) == [(D("12345678.5"), None)]


UNITS = [
    ("3.2 %", "%"), ("3.2%", "%"), ("3.2 percent", "%"), ("3.2 per cent", "%"), ("2 times", "\u00d7"),
    ("2\u00d7 faster", "\u00d7"), ("5 ms", "ms"), ("5 s", "s"), ("5 h", "h"), ("5 min", "min"), ("2 GB", "GB"),
    ("3 GiB", "GiB"), ("10 MB", "MB"), ("70 Pa", "Pa"), ("70 kPa", "kPa"), ("70 MPa", "MPa"), ("70 GPa", "GPa"),
    ("2 mm", "mm"), ("2 m", "m"), ("12 \u00b5m", "\u00b5m"), ("12 \u03bcm", "\u00b5m"), ("300 K", "K"),
    ("20 \u00b0C", "\u00b0C"), ("50 Hz", "Hz"), ("50 kHz", "kHz"), ("50 MHz", "MHz"), ("3 FLOP", "FLOP"),
    ("3.2 GB/s", "GB/s"), ("5 m/s", "m/s"), ("12.5 ms/step", "ms"), ("20 \u2103", "\u00b0C"), ("20 degrees", None),
    ("250 volumes", None), ("128 voxels", None), ("40 grains", None), ("5 steps", None), ("100 epochs", None),
    ("16 weights", None), ("2 parameters", None), ("40 iterations", None), ("5 samples", None),
]


@pytest.mark.parametrize("text,unit", UNITS, ids=[t for t, _ in UNITS])
def test_units(text, unit):
    got = vals(text)
    assert len(got) == 1 and got[0][1] == unit


SKIPPED_PLAIN = [
    "Figure 3", "Fig. 4a", "Fig. 4(b)", "Table 2", "Section 3.2", "Eq. (5)", "Equation 5", "Figures 3 and 4",
    "Tables 2, 3 and 5", "Eqs. (3)\u2013(5)", "the loss (3) is", "SOLID185", "ResNet-50", "Python 3.11", "x86", "3D and 2D",
    "B2 M45 S28 H100", "https://example.org/a/123", "doi:10.1234/abc.56", "10.1234/abc.56", "[12]", "[3, 5]",
    "[3\u20135]", "[@key, p. 5]", "[@a; @b]", "@key2019", "`x = 12`", "2024-05-17", "version 1.2.3", "3rd and 4th",
    "```\n123\n```", "<!-- 456 -->", "[the page](https://example.org/p/77)", "x_1 and sigma_11",
]


@pytest.mark.parametrize("text", SKIPPED_PLAIN, ids=[t.replace("\n", "|") for t in SKIPPED_PLAIN])
def test_skipped_plain(text):
    assert vals(text) == []


SKIPPED_TEX = [
    r"\label{sec:1}", r"\ref{fig:2}", r"\eqref{eq:3}", r"\autoref{fig:4}", r"\cref{fig:5}", r"\cite{a1,b2}",
    r"\citep[p.~5]{a}", r"\citeauthor{k7}", r"\includegraphics[width=0.8\textwidth]{fig1.png}", r"\input{part2}",
    r"\bibliography{refs2}", r"\begin{tabular}{lp{3cm}}", r"\begin{tabular}{@{}lS[table-format=2.2]@{}}",
    r"0.8\textwidth", "2mm", "12pt", "1.5em", "% 777 comment", "\\begin{verbatim} 123 \\end{verbatim}",
    "$C_{11}$", "$a^2$", "$x_1$", r"$$E = mc^2 \tag{3}$$", r"\url{https://x.org/12}", r"\href{https://x.org/12}{text}",
    "Figure~3", "Fig.~4(a)", r"Table~\ref{t:1} and Table~2", "Section~3.2", "Eq.~(5)", r"\begin{equation} a = b \label{e:9} \end{equation}",
    "\\documentclass[12pt]{article}\n\\usepackage[margin=2.5cm]{geometry}\n\\begin{document}\n\\end{document}",
    "\\begin{thebibliography}{9}\n\\bibitem{a} A. Smith, 2019, 12 (3), 45--67.\n\\end{thebibliography}",
    r"\begin{tikzpicture}\draw (0,0) -- (4,5);\end{tikzpicture}", r"\vspace{2mm}", r"\hspace*{1cm}",
    r"\begin{minipage}{0.5\textwidth}", r"\multicolumn{2}{c}{text}", r"\\[2mm]", r"\item[(1)] text",
    "Python~3.11 and ResNet-50", r"\textsuperscript{1,2}", r"\section{3.2 Results}", r"\subsection*{2. Data}",
]


@pytest.mark.parametrize("text", SKIPPED_TEX, ids=[t.replace("\n", "|") for t in SKIPPED_TEX])
def test_skipped_tex(text):
    assert vals(text, "tex") == []


def test_markdown_list_markers_and_headings():
    text = "# 2.1 Data\n\n1. First item with 12 voxels.\n2. Second item.\n\nA wrapped line ends here\n300. The next sentence.\n"
    assert vals(text) == [(D(12), None), (D(300), None)]
    assert vals("## 3 Methods\n\nThe grid has 64 cells.\n") == [(D(64), None)]


def test_decimal_places_and_raw():
    nums = nt.extract(r"A value of $3.75 \times 10^{-4}$ and 12{,}345{,}678 and 3.20.", "tex")
    assert [n.raw for n in nums] == [r"3.75 \times 10^{-4}", "12{,}345{,}678", "3.20"]
    assert nums[2].dec == 2


# ---- the trace ---------------------------------------------------------------------------------------------------

def test_all_traced(capsys, tmp_path):
    text = ("The network has 12,345,678 weights, a latency of 3.2 ms and a test error of 0.63 %,\n"
            "width 32, modes 8, and a speed-up of 12.5 times.\n")
    code, out, _, _ = run(capsys, tmp_path, text, name="paper.md")
    assert code == 0
    assert out.splitlines()[0] == "numbers found 6; traced 6; rounded 0; unit mismatch 0; untraced 0; warnings 0"
    sec = sections(out)
    assert sec["Untraced"] == [] and sec["Unit mismatch"] == [] and sec["Rounded match"] == [] and sec["Warnings"] == []


def test_untraced(capsys, tmp_path):
    code, out, t, _ = run(capsys, tmp_path, "Intro.\nThe grid is 999 voxels and the loss is 0.5.\n")
    assert code == 1
    assert out.splitlines()[0] == "numbers found 2; traced 0; rounded 0; unit mismatch 0; untraced 2; warnings 0"
    lines = sections(out)["Untraced"]
    assert len(lines) == 2
    assert lines[0].startswith(f"{t}:2: 999 | ") and lines[1].startswith(f"{t}:2: 0.5 | ")
    ctx = lines[0].split(" | ", 1)[1]
    assert "999 voxels" in ctx and 30 <= len(ctx) <= 60


def test_notation_table_is_not_a_ledger(capsys, tmp_path):
    code, out, _, _ = run(capsys, tmp_path, "The modulus is 999 GPa.\n")
    assert code == 1 and sections(out)["Untraced"]


def test_unit_mismatch(capsys, tmp_path):
    code, out, t, f = run(capsys, tmp_path, "The latency is 3.2 s.\n")
    assert code == 1
    assert out.splitlines()[0] == "numbers found 1; traced 0; rounded 0; unit mismatch 1; untraced 0; warnings 0"
    line = sections(out)["Unit mismatch"][0]
    assert line.startswith(f"{t}:1: 3.2 [s] | ")
    assert "latency" in line and "3.2 [ms]" in line and f"{f}:{facts_line('latency')}" in line


def test_rounded_match(capsys, tmp_path):
    code, out, t, f = run(capsys, tmp_path, "The value is 12.35.\n")
    assert code == 0
    assert out.splitlines()[0] == "numbers found 1; traced 0; rounded 1; unit mismatch 0; untraced 0; warnings 0"
    line = sections(out)["Rounded match"][0]
    assert line.startswith(f"{t}:1: 12.35 | ") and "12.346" in line and f"{f}:{facts_line('rounding case')}" in line


def test_sign_is_ignored(capsys, tmp_path):
    code, out, _, _ = run(capsys, tmp_path, "The latency fell by \u22123.2 ms and by -3.2 ms and by 3.2 ms.\n")
    assert code == 0
    assert out.splitlines()[0].startswith("numbers found 3; traced 3;")


def test_percent_against_fraction(capsys, tmp_path):
    code, out, t, f = run(capsys, tmp_path, "The share is 4.1 %.\n", name="paper.md")
    assert code == 0
    assert out.splitlines()[0] == "numbers found 1; traced 1; rounded 0; unit mismatch 0; untraced 0; warnings 0"
    note = sections(out)["Notes"][0]
    assert note.startswith(f"{t}:1: 4.1 [%] | ") and "0.041" in note and f"{f}:{facts_line('share')}" in note


def test_fraction_against_percent(capsys, tmp_path):
    code, out, _, _ = run(capsys, tmp_path, "The error is 0.0063.\n")
    assert code == 0 and out.splitlines()[0].startswith("numbers found 1; traced 1;")


def test_missing_unit_on_one_side_is_a_match_with_a_note(capsys, tmp_path):
    code, out, _, _ = run(capsys, tmp_path, "The latency is 3.2 in a table cell.\n")
    assert code == 0 and out.splitlines()[0].startswith("numbers found 1; traced 1;")
    assert len(sections(out)["Notes"]) == 1


def test_small_integers_and_years_warn(capsys, tmp_path):
    text = "In 2019 we used 5 runs and 21 layers (Smith et al., 2021).\n"
    code, out, t, _ = run(capsys, tmp_path, text)
    assert code == 1  # 21 is not a small integer
    assert out.splitlines()[0] == "numbers found 4; traced 0; rounded 0; unit mismatch 0; untraced 1; warnings 3"
    assert [ln.split(" | ")[0].split(": ")[1] for ln in sections(out)["Warnings"]] == ["2019", "5", "2021"]
    code, out, _, _ = run(capsys, tmp_path, "In 2019 we used 5 runs.\n")
    assert code == 0 and out.splitlines()[0].endswith("warnings 2")
    code, out, _, _ = run(capsys, tmp_path, "In 2019 we used 5 runs.\n", flags=["--strict"])
    assert code == 1 and out.splitlines()[0] == "numbers found 2; traced 0; rounded 0; unit mismatch 0; untraced 2; warnings 0"


def test_year_ranges_are_years(capsys, tmp_path):
    code, out, _, _ = run(capsys, tmp_path, "2019 to 2021 saw growth, and 2015\u20132017 too.\n")
    assert code == 0 and out.splitlines()[0] == "numbers found 4; traced 0; rounded 0; unit mismatch 0; untraced 0; warnings 4"


def test_small_integer_with_a_unit_is_not_a_warning(capsys, tmp_path):
    code, out, _, _ = run(capsys, tmp_path, "The run took 5 s.\n")
    assert code == 1 and out.splitlines()[0].endswith("untraced 1; warnings 0")


def test_year_is_traced_when_the_ledger_holds_it(capsys, tmp_path):
    facts = FACTS + "| year of data | 2019 | x | S7 | Methods |\n"
    code, out, _, _ = run(capsys, tmp_path, "In 2019 we ran.\n", facts=facts)
    assert code == 0 and out.splitlines()[0].startswith("numbers found 1; traced 1;")


def test_a_big_integer_is_not_a_year_before_a_noun(capsys, tmp_path):
    code, out, _, _ = run(capsys, tmp_path, "We used a grid of 2000 voxels.\n")
    assert code == 1 and sections(out)["Untraced"]


def test_unused(capsys, tmp_path):
    code, out, _, f = run(capsys, tmp_path, "The latency is 3.2 ms.\n", flags=["--unused"])
    assert code == 0
    unused = sections(out)["Ledger values not found in the text"]
    joined = "\n".join(unused)
    assert f"{f}:{facts_line('weights')}: weights | 12,345,678" in joined
    assert f"{f}:{facts_line('net shape')}: net shape | 32" in joined
    assert "| 3.2" not in joined
    code, out, _, _ = run(capsys, tmp_path, "The latency is 3.2 ms.\n")
    assert "Ledger values not found" not in out


def test_every_value_of_a_cell_is_a_ledger_value(capsys, tmp_path):
    code, out, _, _ = run(capsys, tmp_path, "Width 32, modes 8 and 12,345,678 weights.\n")
    assert code == 0 and out.splitlines()[0].startswith("numbers found 3; traced 3;")


def test_ledger_header_variants_and_second_file(capsys, tmp_path):
    other = ("| name | Value with unit |\n|---|---|\n| depth | 7.7 mm |\n\n"
             "| name | remark |\n|---|---|\n| junk | 8.8 mm |\n")
    code, out, _, _ = run(capsys, tmp_path, "The depth is 7.7 mm and 8.8 mm.\n", more_facts=[other])
    assert code == 1
    assert out.splitlines()[0] == "numbers found 2; traced 1; rounded 0; unit mismatch 0; untraced 1; warnings 0"


def test_ledger_with_a_math_cell_and_code(capsys, tmp_path):
    facts = ("| fact | value |\n|---|---|\n| tol | $10^{-10}$ |\n| lr | `3.75e-4` |\n| seeds | 200301 to 200650 |\n")
    code, out, _, _ = run(capsys, tmp_path, r"A tolerance of $10^{-10}$, a rate of $3.75 \times 10^{-4}$, seeds 200301 to 200650." + "\n",
                          facts=facts)
    assert code == 0 and out.splitlines()[0].startswith("numbers found 4; traced 4;")


def test_decimal_comma_trace(capsys, tmp_path):
    facts = "| fact | value |\n|---|---|\n| err | 0,63 % |\n"
    code, out, _, _ = run(capsys, tmp_path, "Der Fehler ist 0,63 %.\n", name="paper.md", facts=facts, flags=["--decimal-comma"])
    assert code == 0 and out.splitlines()[0].startswith("numbers found 1; traced 1;")


def test_line_numbers_in_tex(capsys, tmp_path):
    text = "\\documentclass{article}\n\\begin{document}\n% 55\nOne line.\nThe loss is 0.5.\n\\end{document}\n"
    code, out, t, _ = run(capsys, tmp_path, text)
    assert sections(out)["Untraced"][0].startswith(f"{t}:5: 0.5 | ")


def test_markdown_text_is_checked(capsys, tmp_path):
    text = "# Results\n\nThe latency is 3.2 ms [@smith2019, p. 5] and the loss 0.5 (see [12]).\n"
    code, out, t, _ = run(capsys, tmp_path, text, name="paper.md")
    assert out.splitlines()[0] == "numbers found 2; traced 1; rounded 0; unit mismatch 0; untraced 1; warnings 0"


def _docx(path, paragraphs):
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    body = "".join(f"<w:p>{p}</w:p>" for p in paragraphs)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><w:document {ns}><w:body>{body}</w:body></w:document>'
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", xml)


def test_docx(capsys, tmp_path):
    f = tmp_path / "brief.md"
    f.write_text(FACTS, encoding="utf-8")
    d = tmp_path / "paper.docx"
    def run_(t):
        return f"<w:r><w:t>{t}</w:t></w:r>"

    _docx(d, [run_("First: 3.2 ms."),
              run_("Second ") + f'<w:ins w:id="1">{run_("5.5 ms")}</w:ins>'
              + '<w:del w:id="2"><w:r><w:delText>7.7 ms</w:delText></w:r></w:del>',
              run_("Third ") + run_("8.8") + run_(" %")])
    code = nt.main(["--facts", str(f), str(d)])
    out = capsys.readouterr().out
    assert code == 1
    assert out.splitlines()[0] == "numbers found 3; traced 1; rounded 0; unit mismatch 0; untraced 2; warnings 0"
    lines = sections(out)["Untraced"]
    assert lines[0].startswith(f"{d}:2: 5.5 [ms] | ") and lines[1].startswith(f"{d}:3: 8.8 [%] | ")
    assert "7.7" not in out


def test_a_whole_tex_paper(capsys, tmp_path):
    text = r"""\documentclass{article}
\usepackage[margin=2.5cm]{geometry}
\begin{document}
\begin{abstract}
The network has 12{,}345{,}678 weights and a latency of $3.2\,\mathrm{ms}$.
\end{abstract}
\section{Methods}\label{sec:m1}
See Figure~3, Fig.~4a, Table~2, Section~3.2 and Eq.~(5). The ResNet-50 and SOLID185 run on H100 in 3D.
\begin{figure}[htbp]
\includegraphics[width=0.8\textwidth]{fig1.png}
\caption{A test error of 0.63\,\% on the grid~\cite[p.~5]{k1,k2}.}
\end{figure}
\begin{table}
\begin{tabular}{lcc}
Width & 32 & 0.99 \\
\end{tabular}
\end{table}
\begin{equation}
\sigma_{11} = C_{11}\epsilon^2 \qquad (12)
\end{equation}
Python 3.11 [12], [3, 5], https://example.org/a/123, $x_1$, $a^2$ and $\lambda = 4.18$, $10^{-10}$.
\end{document}
"""
    code, out, t, _ = run(capsys, tmp_path, text)
    untraced = [ln.split(" | ")[0].split(": ", 1)[1] for ln in sections(out)["Untraced"]]
    warn = [ln.split(" | ")[0].split(": ", 1)[1] for ln in sections(out)["Warnings"]]
    assert untraced == ["0.99", "4.18", "10^{-10}"]
    assert warn == []
    assert out.splitlines()[0] == "numbers found 7; traced 4; rounded 0; unit mismatch 0; untraced 3; warnings 0"


def test_cli_isolated(tmp_path):
    f = tmp_path / "brief.md"
    f.write_text(FACTS, encoding="utf-8")
    t = tmp_path / "paper.tex"
    t.write_text("A latency of 3.2 ms and a loss of 0.5.\n", encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--facts", str(f), str(t)], capture_output=True, text=True)
    assert r.returncode == 1 and r.stderr == ""
    assert r.stdout.splitlines()[0] == "numbers found 2; traced 1; rounded 0; unit mismatch 0; untraced 1; warnings 0"
    r = subprocess.run([sys.executable, "-I", str(SCRIPT), "--facts", str(f), str(tmp_path / "none.tex")],
                       capture_output=True, text=True)
    assert r.returncode == 2 and "none.tex" in r.stderr
    r = subprocess.run([sys.executable, "-I", str(SCRIPT)], capture_output=True, text=True)
    assert r.returncode == 2 and "Usage" in (r.stdout + r.stderr)


MALFORMED = ["", "\n\n", "\\cite{", "{{{", "}}}", "$", "$$ 3.2", "\\begin{equation} 3", "\\SI{3.2}{", "10^{-", "```\n5", "<!--",
             "\\begin{tabular}{", "[", "[@", "\x01 5 \x02", "1e", "1e+", ".", "..5", "5\u2009", "\\\\[", "%", "\\verb|", "\ufeff5"]


@pytest.mark.parametrize("text", MALFORMED, ids=[repr(t) for t in MALFORMED])
@pytest.mark.parametrize("name", ["bad.tex", "bad.md"])
def test_malformed_input_does_not_crash(capsys, tmp_path, text, name):
    code, out, _, _ = run(capsys, tmp_path, text, name=name)
    assert code in (0, 1) and out.startswith("numbers found ")


# ---- findings of the code review ----------------------------------------------------------------------------------

COUNTS_AFTER_REFERENCES = [
    ("As shown in Figure 3, 47 of the cases failed.", [(D(47), None)]),
    ("See Table 2, 1.5 ms is the latency.", [(D("1.5"), "ms")]),
    ("Figures 2 and 47 samples", [(D(47), None)]),
    ("Figure 3 or 5 times", [(D(5), "\u00d7")]),
    ("Tables 2, 3 and 5 show it", []),
    ("Sections 3.2 and 4.1 show it", []),
]


@pytest.mark.parametrize("text,expected", COUNTS_AFTER_REFERENCES, ids=[t for t, _ in COUNTS_AFTER_REFERENCES])
def test_a_count_after_a_reference_is_not_part_of_its_list(text, expected):
    assert vals(text) == expected


def test_si_with_a_braced_decimal_comma():
    assert vals(r"\SI{12{,}345}{\milli\second}", "tex") == [(D(12345), "ms")]
    assert vals(r"\num{1{,}234}", "tex") == [(D(1234), None)]
    assert vals(r"\SI{1{,}5}{\milli\second}", "tex", comma=True) == [(D("1.5"), "ms")]


def test_an_interval_in_brackets_with_a_unit_is_not_a_citation():
    assert vals("The stress lies in [150, 420] MPa.") == [(D(150), None), (D(420), "MPa")]
    assert vals("The stress lies in [150, 420].") == []
    assert vals("As shown in [12] and [3, 5].") == []


def test_a_unit_is_shared_across_and_only_after_between_or_from():
    assert vals("It rose by 0.95 and 12.5 % in total.") == [(D("0.95"), None), (D("12.5"), "%")]
    assert vals("Between 5 and 10 ms it ran.") == [(D(5), "ms"), (D(10), "ms")]
    assert vals("From 5 or 10 ms it ran.") == [(D(5), "ms"), (D(10), "ms")]
    assert vals("It took 5 to 10 ms and 3 - 4 s.") == [(D(5), "ms"), (D(10), "ms"), (D(3), "s"), (D(4), "s")]
    assert vals("A value of 3 \u00b1 0.5 ms.") == [(D(3), "ms"), (D("0.5"), "ms")]


def test_a_unit_does_not_jump_over_a_blanked_mark():
    assert vals("(1) first 47 (2) second 48") == [(D(47), None), (D(48), None)]
    assert vals("The run took 47 [12] times more.") == [(D(47), None)]
    assert vals("The run took 47 [12] s.") == [(D(47), None)]
    assert vals("The run took 47 s.") == [(D(47), "s")]
    assert vals("5~ms and 6\\,ms and 7\\ ms", "tex") == [(D(5), "ms"), (D(6), "ms"), (D(7), "ms")]


def test_docx_text_box_fallback_is_read_once(capsys, tmp_path):
    ns = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
          'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"')
    box = "<w:p><w:r><w:t>Boxed: 5.5 ms.</w:t></w:r></w:p>"
    body = ("<w:p><w:r><w:t>Plain: 3.2 ms.</w:t></w:r></w:p>"
            f"<w:p><w:r><mc:AlternateContent><mc:Choice><w:txbxContent>{box}</w:txbxContent></mc:Choice>"
            f"<mc:Fallback><w:txbxContent>{box}</w:txbxContent></mc:Fallback></mc:AlternateContent></w:r></w:p>")
    d = tmp_path / "paper.docx"
    with zipfile.ZipFile(d, "w") as z:
        z.writestr("word/document.xml", f'<?xml version="1.0"?><w:document {ns}><w:body>{body}</w:body></w:document>')
    f = tmp_path / "brief.md"
    f.write_text(FACTS, encoding="utf-8")
    nt.main(["--facts", str(f), str(d)])
    assert capsys.readouterr().out.splitlines()[0].startswith("numbers found 2;")
