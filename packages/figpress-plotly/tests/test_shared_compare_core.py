# Generated from shared/tests/test_compare_core.py by scripts/sync_shared.py; edit the source, not this file.
"""The shared PDF comparison: text matched by content and every panel's frame, within a tolerance."""

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt  # noqa: E402
import pypdfium2 as pdfium  # noqa: E402
import pytest  # noqa: E402

from _core import core  # noqa: E402

cc = core("compare_core")
compare = cc.compare


def page(path, label_x=0.5, title="Hello", size=(3, 2), axes=(0.2, 0.2, 0.7, 0.7), rule=None):
    """One framed panel, a rotated label and a title; `rule` (a fraction of the page width) adds a
    short dark horizontal line, such as a legend's."""
    plt.rcParams["pdf.fonttype"] = 42
    fig = plt.figure(figsize=size)
    ax = fig.add_axes(axes)
    ax.set_ylabel("Rotated label")
    fig.text(label_x, 0.95, title, ha="center", va="top")
    if rule:
        fig.add_artist(plt.Line2D([0.3, 0.3 + rule], [0.05, 0.05], color="black", lw=1, transform=fig.transFigure))
    fig.savefig(path)
    plt.close(fig)
    return path


def two_panels(path, shift=0.0):
    fig = plt.figure(figsize=(4, 2))
    fig.add_axes((0.1, 0.2, 0.35, 0.7))
    fig.add_axes((0.55 + shift / 288, 0.2, 0.35, 0.7))
    fig.savefig(path)
    plt.close(fig)
    return path


def frames(c):
    return {e.name: e for e in c.elements if e.kind == "frame"}


def test_identical_pdfs_pass(tmp_path):
    a = page(tmp_path / "a.pdf")
    c = compare(a, a, overlay=tmp_path / "o.png")
    assert c.ok and (tmp_path / "o.png").exists()
    assert {"Hello", "Rotatedlabel", "left", "right", "top", "bottom"} <= {e.name for e in c.elements}


def test_a_moved_label_fails_and_is_named(tmp_path):
    a, b = page(tmp_path / "a.pdf"), page(tmp_path / "b.pdf", label_x=0.5 + 2 / 216)  # 2 pt right
    c = compare(b, a, tol=1)
    bad = [e for e in c.elements if not e.ok]
    assert [e.name for e in bad] == ["Hello"] and bad[0].dx == pytest.approx(2, abs=0.1)
    assert compare(b, a, tol=3).ok


def test_a_missing_label_fails(tmp_path):
    a, b = page(tmp_path / "a.pdf"), page(tmp_path / "b.pdf", title="Bye")
    assert [e.name for e in compare(b, a).elements if not e.ok] == ["Hello"]


def test_a_single_frame_keeps_its_four_names(tmp_path):
    a, b = page(tmp_path / "a.pdf"), page(tmp_path / "b.pdf", axes=(0.2 + 1.5 / 216, 0.2, 0.7, 0.7))
    f = frames(compare(b, a))
    assert set(f) == {"left", "right", "top", "bottom"}
    bad = {n for n, e in f.items() if not e.ok}
    assert bad == {"left", "right"} and f["left"].dx == pytest.approx(1.5, abs=0.15)


def test_page_sizes_must_agree(tmp_path):
    with pytest.raises(ValueError, match="page sizes differ"):
        compare(page(tmp_path / "a.pdf"), page(tmp_path / "b.pdf", size=(3, 2.5)))


def test_each_panels_frame_is_measured(tmp_path):
    a, b = two_panels(tmp_path / "a.pdf"), two_panels(tmp_path / "b.pdf", shift=1.5)  # the right panel 1.5 pt right
    f = frames(compare(b, a, share=0.2))  # a panel here is 35% of the page wide: below the default 50%
    assert {n for n, e in f.items() if not e.ok} == {"x3", "x4"} and f["x3"].dx == pytest.approx(1.5, abs=0.15)
    assert len(frames(compare(a, a, share=0.2))) == 6  # 4 vertical lines, 2 horizontal
    assert len(frames(compare(a, a))) == 4  # at the default only the vertical lines are long enough


def test_panel_counts_must_agree(tmp_path):
    with pytest.raises(ValueError, match="panel counts differ"):
        compare(two_panels(tmp_path / "a.pdf"), page(tmp_path / "b.pdf", size=(4, 2)), share=0.2)


def test_share_says_how_long_a_line_must_be_to_count_as_a_frame(tmp_path):
    a = page(tmp_path / "a.pdf", rule=0.35)  # a rule 35% of the page wide, such as a legend's
    assert len(frames(compare(a, a))) == 4  # the default: only lines over half the page
    assert len(frames(compare(a, a, share=0.2))) == 5  # a lower share counts the rule as a frame line


def test_lines_are_positions_in_pt(tmp_path):
    a = page(tmp_path / "a.pdf")
    img = cc._render(pdfium.PdfDocument(str(a))[0])
    found = cc._lines(img)
    assert set(found) == {"x", "y"} and len(found["x"]) == 2 and len(found["y"]) == 2
    assert found["x"] == pytest.approx([0.2 * 216, 0.9 * 216], abs=0.6)
