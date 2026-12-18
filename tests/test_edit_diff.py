"""Tests of skills/paper-writer/scripts/edit_diff.py. The texts are short and synthetic. Known answers come first."""
import importlib.util
import json
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "paper-writer" / "scripts" / "edit_diff.py"
spec = importlib.util.spec_from_file_location("edit_diff", SCRIPT)
ed = importlib.util.module_from_spec(spec)
sys.modules["edit_diff"] = ed
spec.loader.exec_module(ed)

NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def make_docx(path, paragraphs):
    """Each paragraph is plain text or a string of run XML that starts with '<'."""
    def run(x):
        return x if x.startswith("<") else f"<w:r><w:t>{escape(x)}</w:t></w:r>"
    body = "".join(f"<w:p>{run(p)}</w:p>" for p in paragraphs)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><w:document xmlns:w="{NS}"><w:body>{body}</w:body></w:document>'
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", xml)
    return path


def compare(tmp_path, agent, author, ext=".txt"):
    a = put(tmp_path / ("agent" + ext), agent)
    b = put(tmp_path / ("author" + ext), author)
    return ed.compare(str(a), str(b))


def keys(rep):
    return sorted((g["kind"], g["old"], g["new"], g["count"]) for g in rep["groups"])


def zero_edits(rep):
    s = rep["summary"]
    return (rep["groups"] == [] and rep["numbers"] == []
            and all(s[k] == 0 for k in ("edited", "split", "joined", "deleted", "added", "moved")))


# ---------------------------------------------------------------------------------------- known answers

TEXT = ("We build the grid for the sample. The solver reads the volume and writes the stress to a file. "
        "Then the next stage checks the residual against a tolerance.")


def test_identical_files_give_zero_edits(tmp_path):
    rep = compare(tmp_path, TEXT, TEXT)
    assert zero_edits(rep)
    assert rep["summary"]["unchanged"] == 3
    assert rep["summary"]["agent_sentences"] == rep["summary"]["author_sentences"] == 3


def test_in_order_to_removed_in_three_sentences_is_one_group(tmp_path):
    agent = ("We use the filter in order to remove noise. The grid is refined in order to resolve the grains. "
             "In order to check the result, we compare it with a reference.")
    author = ("We use the filter to remove noise. The grid is refined to resolve the grains. "
              "To check the result, we compare it with a reference.")
    rep = compare(tmp_path, agent, author)
    assert keys(rep) == [("deletion", "in order", "", 3)]
    assert rep["groups"][0]["sentences"] == 3
    assert rep["summary"]["edited"] == 3 and rep["numbers"] == []


def test_replacement_group_by_lower_cased_pair(tmp_path):
    agent = "We utilize the filter on the data. Utilize the grid to find the grains. The model is fixed."
    author = "We use the filter on the data. Use the grid to find the grains. The model is fixed."
    rep = compare(tmp_path, agent, author)
    assert keys(rep) == [("replacement", "utilize", "use", 2)]


LONG = ("The solver reads the volume and builds the grid for every grain then computes the local fields at each "
        "voxel and writes the stress to a file that the next stage reads before it compares the residual with a "
        "tolerance")


def test_forty_word_sentence_split_in_two_is_one_split(tmp_path):
    assert len(LONG.split()) == 40
    first, second = LONG.split(" and writes ")
    agent = f"We start here. {LONG}. We end here."
    author = f"We start here. {first}. It writes {second}. We end here."
    rep = compare(tmp_path, agent, author)
    s = rep["summary"]
    assert (s["split"], s["joined"], s["deleted"], s["added"], s["edited"], s["moved"]) == (1, 0, 0, 0, 0, 0)
    assert s["unchanged"] == 2
    assert [g["kind"] for g in rep["groups"]] == ["split"]


def test_two_sentences_joined_is_one_join(tmp_path):
    first, second = LONG.split(" and writes ")
    agent = f"We start here. {first}. It writes {second}. We end here."
    author = f"We start here. {LONG}. We end here."
    rep = compare(tmp_path, agent, author)
    s = rep["summary"]
    assert (s["split"], s["joined"], s["deleted"], s["added"], s["edited"]) == (0, 1, 0, 0, 0)
    assert [g["kind"] for g in rep["groups"]] == ["join"]


@pytest.mark.parametrize("old,new", [("0.5 %", "0.4 %"), ("0.5%", "0.4%")])
def test_changed_number_is_a_number_change_only(tmp_path, old, new):
    rep = compare(tmp_path, f"The gap is {old} of the range.", f"The gap is {new} of the range.")
    assert rep["groups"] == []
    assert [(n["old"], n["new"]) for n in rep["numbers"]] == [(old.split()[0], new.split()[0])]
    assert rep["summary"]["edited"] == 1


def test_number_with_unit_and_number_alone_stay_out_of_style_groups(tmp_path):
    rep = compare(tmp_path, "The model uses 120 samples of 3 MPa.", "The model uses 119 samples of 4 GPa.")
    assert rep["groups"] == []
    assert [(n["old"], n["new"]) for n in rep["numbers"]] == [("120", "119"), ("3 mpa", "4 gpa")]


def test_unit_only_change_is_a_number_change(tmp_path):
    rep = compare(tmp_path, "The cell is 10 mm wide.", "The cell is 10 cm wide.")
    assert rep["groups"] == []
    assert [(n["old"], n["new"]) for n in rep["numbers"]] == [("mm", "cm")]


def test_unit_spelling_is_a_style_edit_not_a_number_change(tmp_path):
    rep = compare(tmp_path, "The error is 30 % of the scale.", "The error is 30 percent of the scale.")
    assert keys(rep) == [("replacement", "%", "percent", 1)]
    assert rep["numbers"] == []


def test_same_edit_in_tex_and_docx_gives_the_same_group(tmp_path):
    agent = ["We utilize the filter in order to remove noise.", "Then the grid is refined.",
             "We utilize the solver in order to compute the stress."]
    author = ["We use the filter to remove noise.", "Then the grid is refined.",
              "We use the solver to compute the stress."]
    def wrap(paragraphs):
        return "\\documentclass{article}\n\\begin{document}\n" + "\n\n".join(paragraphs) + "\n\\end{document}\n"
    tex = compare(tmp_path, wrap(agent), wrap(author), ".tex")
    a = make_docx(tmp_path / "a.docx", agent)
    b = make_docx(tmp_path / "b.docx", author)
    docx = ed.compare(str(a), str(b))
    assert keys(tex) == keys(docx) == [("deletion", "in order", "", 2), ("replacement", "utilize", "use", 2)]


def test_docx_lines_count_non_empty_paragraphs_and_nested_runs_do_not_overflow(tmp_path):
    deep = "<w:r>" * 3000 + "<w:t>Deep text here.</w:t>" + "</w:r>" * 3000
    f = make_docx(tmp_path / "a.docx", ["First one.", "", deep])
    assert [(s.line, s.text) for s in ed.read_sentences(str(f))] == [(1, "First one."), (2, "Deep text here.")]


def test_docx_reads_insertions_and_leaves_out_deletions(tmp_path):
    agent = make_docx(tmp_path / "a.docx", ["We utilize the filter.", "", "Plain text here."])
    tracked = ("<w:r><w:t xml:space=\"preserve\">We </w:t></w:r><w:del><w:r><w:t>utilize</w:t></w:r>"
               "<w:r><w:delText>utilize</w:delText></w:r></w:del><w:ins><w:r><w:t>use</w:t></w:r></w:ins>"
               "<w:r><w:t xml:space=\"preserve\"> the filter.</w:t></w:r>")
    author = make_docx(tmp_path / "b.docx", [tracked, "Plain text here."])
    sents = ed.read_sentences(str(author))
    assert [s.text for s in sents] == ["We use the filter.", "Plain text here."]
    assert [s.line for s in sents] == [1, 2]
    rep = ed.compare(str(agent), str(author))
    assert keys(rep) == [("replacement", "utilize", "use", 1)]


def test_citation_moved_inside_a_sentence_is_not_an_edit(tmp_path):
    agent = "We use the method \\cite{a} to compute the stress at each voxel. The grid is fixed."
    author = "We use the method to compute the stress at each voxel \\cite{a,b}. The grid is fixed."
    rep = compare(tmp_path, agent, author, ".tex")
    assert zero_edits(rep)
    assert rep["summary"]["unchanged"] == 2


def test_citation_mark_stays_in_the_sentence_text(tmp_path):
    f = put(tmp_path / "a.tex", "The method~\\cite{a} works. See Fig.~\\ref{f1} and \\eqref{e1}.")
    assert [s.text for s in ed.read_sentences(str(f))] == ["The method [CITE] works.", "See Fig. [REF] and [REF]."]


# -------------------------------------------------------------------------------------- sentence kinds

S = ["The first stage reads the volume and builds the grid.",
     "The second stage computes the local fields at each voxel.",
     "The third stage writes the stress to a file for the next run.",
     "The fourth stage compares the residual with a fixed tolerance.",
     "The fifth stage stops the run when the residual is small enough.",
     "The sixth stage saves the final state of the solver."]


def test_deleted_and_added_sentences(tmp_path):
    new = "A completely different remark closes the text with other words only."
    rep = compare(tmp_path, " ".join(S[:3]), " ".join([S[0], S[2], new]))
    s = rep["summary"]
    assert (s["deleted"], s["added"], s["moved"], s["edited"], s["unchanged"]) == (1, 1, 0, 0, 2)
    assert sorted(g["kind"] for g in rep["groups"]) == ["added sentence", "deleted sentence"]


def test_moved_sentence_is_not_a_deletion_and_an_addition(tmp_path):
    moved = [S[0], S[2], S[3], S[4], S[5], S[1]]
    rep = compare(tmp_path, "\n\n".join(S), "\n\n".join(moved))
    s = rep["summary"]
    assert (s["moved"], s["deleted"], s["added"], s["edited"], s["split"], s["joined"]) == (1, 0, 0, 0, 0, 0)
    assert [g["kind"] for g in rep["groups"]] == ["moved sentence"]
    ex = rep["groups"][0]["examples"][0]
    assert (ex["agent_line"], ex["author_line"]) == (3, 11)
    assert ex["author_context"] == "(moved here from line 3)"


def test_moved_and_slightly_edited_sentence_also_gives_the_word_edit(tmp_path):
    moved = [S[0], S[2], S[3], S[4], S[5], S[1].replace("second", "2nd")]
    rep = compare(tmp_path, " ".join(S), " ".join(moved))
    assert sorted(g["kind"] for g in rep["groups"]) == ["moved sentence", "replacement"]


def test_case_and_curly_quote_changes_are_not_edits(tmp_path):
    rep = compare(tmp_path, "The stage's output is stored. The Grid is fixed.",
                  "The stage\u2019s output is stored. The GRID is fixed.")
    assert zero_edits(rep)


# --------------------------------------------------------------------------------------------- splitting

def split(text):
    return [s for _, s in ed.split_sentences(text)]


def test_sentence_splitter_keeps_abbreviations_decimals_and_initials():
    text = ("We follow e.g. Smith et al. in Fig. 3 and Eq. 5. The value is 0.57 in Sec. 4. J. Smith agrees. "
            "This holds, i.e. the stress vanishes. It works!")
    assert split(text) == [
        "We follow e.g. Smith et al. in Fig. 3 and Eq. 5.", "The value is 0.57 in Sec. 4.", "J. Smith agrees.",
        "This holds, i.e. the stress vanishes.", "It works!"]


def test_sentence_ending_in_a_single_capital_letter_is_split():
    text = "The tensor is A. The next sentence follows. Use Table B. Then stop. See J. Smith for it."
    assert split(text) == ["The tensor is A.", "The next sentence follows.", "Use Table B.", "Then stop.",
                           "See J. Smith for it."]


def test_sentence_splitter_is_linear_on_one_long_block():
    text = " ".join(f"Sentence number {i} ends here." for i in range(20000))
    start = time.perf_counter()
    assert len(split(text)) == 20000
    assert time.perf_counter() - start < 10


def test_sentence_splitter_closing_quotes_and_lowercase_start():
    got = split('He said "stop." Then he left. the end of it. Fin.')
    assert got == ['He said "stop."', "Then he left. the end of it.", "Fin."]


# -------------------------------------------------------------------------------------------- LaTeX reader

TEX = r"""\documentclass{article}
\usepackage{amsmath}
\title{Words of the preamble must not appear}
\begin{document}
\section{Method}   % the title is a sentence
We solve $x = 0.5$ here. % a comment
% a full comment line
The \emph{energy} is minimal\footnote{A short note.} at 50\% load.

\begin{equation}
  E = \int f \, dx \label{eq:e}
\end{equation}
Where $E$ is the energy.
\begin{figure}
\includegraphics{pic}
\caption{Stress map of the grain.}
\label{fig:a}
\end{figure}
\begin{tabular}{ll}
Table body & must not appear \\
\end{tabular}
\begin{itemize}
\item First item text.
\item Second item text.
\end{itemize}
\end{document}
Words after the document must not appear.
"""


def test_tex_reader_text_and_line_numbers(tmp_path):
    f = put(tmp_path / "a.tex", TEX)
    got = [(s.line, s.text) for s in ed.read_sentences(str(f))]
    lines = TEX.split("\n")

    def at(prefix):
        return next(i for i, ln in enumerate(lines, 1) if prefix in ln)
    assert got == [
        (at(r"\section"), "Method"),
        (at("We solve"), "We solve $x = 0.5$ here."),
        (at("The \\emph"), "The energy is minimal at 50% load."),
        (at("The \\emph"), "A short note."),
        (at("Where"), "Where $E$ is the energy."),
        (at("caption"), "Stress map of the grain."),
        (at("First item"), "First item text."),
        (at("Second item"), "Second item text."),
    ]


def test_tex_math_is_one_word_and_is_compared_as_one_word(tmp_path):
    rep = compare(tmp_path, "We set $x = 0.5$ and $y = 1$ here.", "We set $x = 0.6$ and $y = 1$ here.", ".tex")
    assert keys(rep) == [("replacement", "$x = 0.5$", "$x = 0.6$", 1)]


def test_tex_percent_sign_is_not_a_comment_when_escaped(tmp_path):
    f = put(tmp_path / "a.tex", "The load is 50\\% of the limit. % comment\nThe next one follows.")
    assert [s.text for s in ed.read_sentences(str(f))] == ["The load is 50% of the limit.", "The next one follows."]


def test_tex_example_carries_the_author_line(tmp_path):
    agent = "\\begin{document}\n% a\n% b\nThe first sentence is here.\n\\[ x = 1 \\]\nWe utilize the filter.\n"
    author = "\\begin{document}\n% a\n% b\nThe first sentence is here.\n\\[ x = 1 \\]\nWe use the filter.\n"
    rep = compare(tmp_path, agent, author, ".tex")
    (g,) = rep["groups"]
    assert g["examples"][0]["author_line"] == g["examples"][0]["agent_line"] == 6
    assert g["examples"][0]["agent_context"] == "We <<utilize>> the filter"
    assert g["examples"][0]["author_context"] == "We <<use>> the filter"


def test_tex_author_date_and_environment_arguments_stay_out_of_the_text(tmp_path):
    tex = ("\\begin{document}\n\\author{A. Writer}\n\\date{May}\n\\begin{minipage}[t]{0.5\\textwidth}\n"
           "The first sentence is here.\n\\end{minipage}\n\\begin{theorem}[Name]\nA claim holds.\n"
           "\\end{theorem}\n\\end{document}\n")
    f = put(tmp_path / "a.tex", tex)
    assert [s.text for s in ed.read_sentences(str(f))] == ["The first sentence is here.", "A claim holds."]


def test_markdown_reader_skips_code_and_tables_and_marks(tmp_path):
    md = ("# Title here\n\nSome **bold** text with `code` and a [link](http://x.y).\n\n```\nnot prose.\n```\n\n"
          "| a | b |\n|---|---|\n- item one.\n- item two.\n")
    f = put(tmp_path / "a.md", md)
    assert [s.text for s in ed.read_sentences(str(f))] == [
        "Title here", "Some bold text with code and a link.", "item one.", "item two."]


# ------------------------------------------------------------------------------------------- folders, output

def test_folders_pair_files_by_relative_path(tmp_path):
    put(tmp_path / "ag" / "a.txt", "We utilize the filter on the data.")
    put(tmp_path / "ag" / "sub" / "b.txt", "The grid is fixed for the run.")
    put(tmp_path / "ag" / "only_agent.txt", "Nothing here.")
    put(tmp_path / "au" / "a.txt", "We use the filter on the data.")
    put(tmp_path / "au" / "sub" / "b.txt", "The grid is fixed for the run.")
    put(tmp_path / "au" / "only_author.md", "Nothing there.")
    rep = ed.compare(str(tmp_path / "ag"), str(tmp_path / "au"))
    assert rep["files"] == [{"file": "a.txt", "status": "compared"}, {"file": "sub/b.txt", "status": "compared"},
                            {"file": "only_agent.txt", "status": "only in agent"},
                            {"file": "only_author.md", "status": "only in author"}]
    assert keys(rep) == [("replacement", "utilize", "use", 1)]
    assert rep["summary"]["agent_sentences"] == 2


def test_style_signals(tmp_path):
    agent = "We show that it holds; we prove it. Long " + " ".join(["word"] * 34) + "."
    author = "It holds. The proof follows. Long " + " ".join(["word"] * 34) + "."
    sig = compare(tmp_path, agent, author)["signals"]
    assert sig["agent"]["sentences"] == 2 and sig["author"]["sentences"] == 3
    assert (sig["agent"]["semicolons"], sig["author"]["semicolons"]) == (1, 0)
    assert (sig["agent"]["we"], sig["author"]["we"]) == (2, 0)
    assert (sig["agent"]["share_over_30_words"], sig["author"]["share_over_30_words"]) == (50.0, 33.3)


def test_min_count_and_examples_in_the_text_output(tmp_path):
    agent = ("We utilize the filter. Then we utilize the grid. Also we utilize the solver. "
             "The model is big. We compute stress.")
    author = ("We use the filter. Then we use the grid. Also we use the solver. "
              "The model is large. We compute the stress.")
    rep = compare(tmp_path, agent, author)
    text = ed.render(rep, min_count=2, examples=2)
    assert '3\u00d7 replacement: "utilize" \u2192 "use"  [in 3 sentences]' in text
    assert text.count("author.txt:") == 2
    assert "Single edits (groups with a count below 2), count for each kind: 1 replacement, 1 insertion" in text
    assert "big" not in text.split("Single edits")[0]
    full = ed.render(rep, min_count=1, examples=1)
    assert 'replacement: "big" \u2192 "large"' in full and "Single edits" not in full
    none = ed.render(rep, min_count=5, examples=3)
    assert "Repeated edits (count 5 or more; 0 groups):\nnone" in none


def test_number_changes_are_listed_with_file_and_line(tmp_path):
    rep = compare(tmp_path, "First line here.\n\nThe gap is 0.5 % wide.",
                  "First line here.\n\nThe gap is 0.4 % wide.")
    text = ed.render(rep)
    assert "Number changes (facts, not style): 1" in text
    assert "- author.txt:3: 0.5 \u2192 0.4" in text


def test_empty_files_do_not_fail(tmp_path):
    rep = compare(tmp_path, "", "")
    assert zero_edits(rep) and rep["signals"]["agent"]["words_per_sentence"] is None
    assert "n/a" in ed.render(rep)


# ------------------------------------------------------------------------------------------- command line

def run_cli(cwd, *args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", timeout=60)


def test_command_line_with_isolated_python_and_json(tmp_path):
    a = put(tmp_path / "agent.tex", "We use it in order to compute x. The grid is refined in order to resolve it.\n")
    b = put(tmp_path / "author.tex", "We use it to compute x. The grid is refined to resolve it.\n")
    out = tmp_path / "out.json"
    r = run_cli(tmp_path, "--json", str(out), str(a), str(b))
    assert r.returncode == 0, r.stderr
    assert '2\u00d7 deletion: "in order" \u2192 ""  [in 2 sentences]' in r.stdout
    assert "author.tex:1: We use it <<in order>> to compute x" in r.stdout
    data = json.loads(out.read_text(encoding="utf-8"))
    got = [(g["kind"], g["old"], g["count"], len(g["examples"])) for g in data["groups"]]
    assert got == [("deletion", "in order", 2, 2)]
    assert data["summary"]["edited"] == 2


def test_command_line_exit_code_2_on_bad_input(tmp_path):
    a = put(tmp_path / "a.txt", "One sentence here.")
    assert run_cli(tmp_path, str(a), str(tmp_path / "missing.txt")).returncode == 2
    assert run_cli(tmp_path, "--min-count", "0", str(a), str(a)).returncode == 2
    assert run_cli(tmp_path, "--examples", "x", str(a), str(a)).returncode == 2
    assert run_cli(tmp_path, str(a)).returncode == 2
    assert run_cli(tmp_path, str(a), str(tmp_path)).returncode == 2
    pdf = put(tmp_path / "a.pdf", "x")
    assert run_cli(tmp_path, str(pdf), str(pdf)).returncode == 2
    bad = put(tmp_path / "bad.docx", "not a zip file")
    r = run_cli(tmp_path, str(bad), str(bad))
    assert r.returncode == 2 and "cannot read" in r.stderr
    assert run_cli(tmp_path, str(a), str(a)).returncode == 0


def test_damaged_and_unsafe_docx_give_exit_code_2(tmp_path):
    good = make_docx(tmp_path / "good.docx", ["A fairly long sentence that is stored in the member " * 20])
    data = bytearray(good.read_bytes())
    start = 30 + int.from_bytes(data[26:28], "little") + int.from_bytes(data[28:30], "little")
    data[start:start + 8] = b"\xff" * 8
    damaged = tmp_path / "damaged.docx"
    damaged.write_bytes(bytes(data))
    r = run_cli(tmp_path, str(damaged), str(damaged))
    assert r.returncode == 2 and "cannot read" in r.stderr and "Traceback" not in r.stderr
    xml = f'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><w:document xmlns:w="{NS}"><w:body/></w:document>'
    for name, payload in (("entity.docx", xml.encode("utf-8")), ("utf16.docx", xml.encode("utf-16"))):
        with zipfile.ZipFile(tmp_path / name, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("word/document.xml", payload)
        r = run_cli(tmp_path, str(tmp_path / name), str(tmp_path / name))
        assert r.returncode == 2 and "Traceback" not in r.stderr, name
