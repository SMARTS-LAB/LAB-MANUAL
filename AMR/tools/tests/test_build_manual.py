"""Tests for build_manual.py: run from AMR/tools with `pytest`."""
import sys
from pathlib import Path

import pytest
from docx import Document
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build_manual as bm  # noqa: E402


def make_manual(tmp_path, text, image=True):
    page = tmp_path / "00-test"
    (page / "images").mkdir(parents=True)
    if image:
        Image.new("RGB", (400, 200), "white").save(page / "images" / "pic.png")
    (page / "README.md").write_text(text, encoding="utf-8")
    return tmp_path


def build_text(tmp_path, text):
    out = tmp_path / "out.docx"
    bm.build(make_manual(tmp_path, text), out)
    return Document(out)


def test_headings_paragraphs_and_inline(tmp_path):
    doc = build_text(tmp_path, "# EXP 1: Title\n\n## AIM\n\nUse **bold**, *italic* and `ros2 run`.\n")
    styles = [p.style.name for p in doc.paragraphs if p.text]
    assert styles[:2] == ["Heading 1", "Heading 2"]
    body = next(p for p in doc.paragraphs if "bold" in p.text)
    assert body.text == "Use bold, italic and ros2 run."
    runs = {r.text: r for r in body.runs}
    assert runs["bold"].bold and runs["italic"].italic
    assert runs["ros2 run"].font.name == bm.CODE_FONT


def test_code_block_keeps_lines_and_symbols(tmp_path):
    doc = build_text(tmp_path, "```bash\nros2 topic pub \"{linear: {x: 0.2}}\"\n# **not bold**\n```\n")
    code = next(p for p in doc.paragraphs if "ros2" in p.text)
    assert "**not bold**" in code.text and '"{linear: {x: 0.2}}"' in code.text


def test_table_with_header_and_code_pipe(tmp_path):
    doc = build_text(tmp_path, "| A | B |\n|---|---|\n| `a|b` | 2 |\n")
    t = doc.tables[0]
    assert [c.text for c in t.rows[0].cells] == ["A", "B"]
    assert [c.text for c in t.rows[1].cells] == ["a|b", "2"]


def test_image_and_link(tmp_path):
    doc = build_text(tmp_path, "![Figure](images/pic.png)\n\nSee [repo](https://example.org/x).\n")
    assert len(doc.inline_shapes) == 1
    assert any(p.text == "See repo (https://example.org/x)." for p in doc.paragraphs)


def test_autolink_is_kept(tmp_path):
    doc = build_text(tmp_path, "Code: **<https://github.com/SMARTS-LAB/x>**. Done.\n")
    assert any(p.text == "Code: https://github.com/SMARTS-LAB/x. Done." for p in doc.paragraphs)


def test_missing_image_is_an_error(tmp_path):
    with pytest.raises(bm.BuildError, match="image not found: images/nope.png"):
        bm.build(make_manual(tmp_path, "![x](images/nope.png)\n"), tmp_path / "o.docx")


def test_unclosed_code_block_is_an_error(tmp_path):
    with pytest.raises(bm.BuildError, match="never closed"):
        bm.build(make_manual(tmp_path, "```\nno end\n"), tmp_path / "o.docx")


def test_real_manual_builds(tmp_path):
    out, n = bm.build(bm.AMR, tmp_path / "manual.docx")
    assert n >= 13 and out.stat().st_size > 1_000_000
