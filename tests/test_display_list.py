"""Known answers for skills/paper-writer/scripts/display_list.py. Every text here is synthetic."""
import importlib.util
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "paper-writer" / "scripts" / "display_list.py"
spec = importlib.util.spec_from_file_location("display_list", SCRIPT)
dl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dl)


def table(caption, rows, extra=""):
    return "\\begin{table}\n\\caption{" + caption + "}\n" + extra + "\\begin{tabular}{lr}\n" + rows + "\n\\end{tabular}\n\\end{table}\n"


ERRORS = table("The error $e$ of \\textbf{both} models. A second sentence.", "1 & 12.31 \\\\ 2 & 4.075 \\\\ 4 & 0.8123 \\\\ 8 & 1{,}250")
GRAINS = table("Errors per grain.", "1 & 12.31 & 5.501 \\\\ 2 & 4.075 & 2.204 \\\\ 4 & 0.8123 & 0.4417")
TIMES = table("The times.", "1 & 2.114 \\\\ 2 & 4.075 \\\\ 4 & 8.330")


def write(tmp_path, name, text):
    f = tmp_path / name
    f.write_text(text, encoding="utf-8")
    return str(f)


def test_list_gives_number_section_and_caption(tmp_path):
    a = write(tmp_path, "a.tex", "\\section{Methods}\n\\begin{figure*}\n\\includegraphics{x.pdf}\n"
              "\\caption[short]{The {\\em whole} model. (a) One step.}\n\\end{figure*}\n% \\begin{figure}\\end{figure}\n")
    b = write(tmp_path, "b.tex", "\\section{Results}\n\\subsection{Errors}\n" + ERRORS + "\\begin{figure}x\\end{figure}\n")
    rows = dl.items([a, b])
    assert [(r["name"], r["file"], r["section"]) for r in rows] == [
        ("Figure 1", "a.tex", "Methods"), ("Table 1", "b.tex", "Errors"), ("Figure without a number", "b.tex", "Errors")]
    assert dl.plain(rows[0]["caption"]) == "The whole model. (a) One step."
    assert rows[2]["caption"] == ""


def test_values_leave_out_small_counts_the_caption_and_settings():
    body = table("On 1200 volumes.", "1 & 12.31 \\\\ 40 & 1{,}250 \\\\ 0.05 & 0.0335", "\\setlength{\\tabcolsep}{4.55pt}\\label{tab:123}")
    assert dl.values(body) == {"12.31", "1250", "0.0335"}


def test_tables_with_the_same_values_are_marked(tmp_path):
    rows = dl.items([write(tmp_path, "r.tex", ERRORS + GRAINS + TIMES)])
    pairs = [(a["name"], b["name"], both) for a, b, both in dl.same_values(rows)]
    assert pairs == [("Table 1", "Table 2", ["0.8123", "4.075", "12.31"])]


def test_three_shared_values_in_two_large_tables_are_no_pair(tmp_path):
    many = " \\\\ ".join(f"{i} & {100 + i}.5" for i in range(20))
    other = " \\\\ ".join(f"{i} & {117 + i}.5" for i in range(20))
    assert not list(dl.same_values(dl.items([write(tmp_path, "r.tex", table("A.", many) + table("B.", other))])))


def test_markdown_images_and_tables(tmp_path):
    f = write(tmp_path, "p.md", "# Results\n\n![The field](f.png)\n\n**Table 1.** Errors\n\n| K | e |\n|---|---|\n| 1 | 12.31 |\n")
    rows = dl.items([f])
    assert [(r["name"], r["section"], r["caption"]) for r in rows] == [
        ("Figure 1", "Results", "The field"), ("Table 1", "Results", "**Table 1.** Errors")]
    assert rows[1]["values"] == {"12.31"}


def test_command_line(tmp_path):
    f = write(tmp_path, "r.tex", "\\section{Results}\n" + ERRORS + GRAINS)
    out = subprocess.run([sys.executable, "-I", str(SCRIPT), f], capture_output=True, text=True, check=True).stdout
    assert "0 figures and 2 tables" in out
    assert "- Table 1 | r.tex: Results | The error of both models\n" in out
    assert "- Table 1 and Table 2: 3 shared values" in out
    assert subprocess.run([sys.executable, "-I", str(SCRIPT)], capture_output=True).returncode == 1
