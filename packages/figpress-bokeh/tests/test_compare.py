"""figpress-bokeh's own default for the shared comparison (shared/tests covers the code itself):
panels are shorter than the page, so their frames count from a fifth of it."""

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt  # noqa: E402
import pytest  # noqa: E402

from figpress_bokeh import compare  # noqa: E402


def two_panels(path, shift=0.0):
    fig = plt.figure(figsize=(4, 2))
    fig.add_axes((0.1, 0.2, 0.35, 0.7))
    fig.add_axes((0.55 + shift / 288, 0.2, 0.35, 0.7))
    fig.savefig(path)
    plt.close(fig)
    return path


def test_each_panels_frame_is_measured_by_default(tmp_path):
    a, b = two_panels(tmp_path / "a.pdf"), two_panels(tmp_path / "b.pdf", shift=1.5)  # the right panel 1.5 pt right
    bad = {e.name: e.dx for e in compare(b, a).elements if not e.ok and e.kind == "frame"}
    assert set(bad) == {"x3", "x4"} and bad["x3"] == pytest.approx(1.5, abs=0.15)
    assert len([e for e in compare(a, a).elements if e.kind == "frame"]) == 6  # 4 vertical lines, 2 horizontal
