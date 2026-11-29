import matplotlib.colors as mcolors
import numpy as np
import pytest

import marsilea as ma
from marsilea.plotter import Numbers
from marsilea.upset import Upset, UpsetData


@pytest.mark.parametrize("side", ["left", "right", "top", "bottom"])
def test_numbers_per_bar_colors_match_values(side):
    values = [10, 20, 30]
    colors = ["red", "green", "blue"]
    h = ma.Heatmap(np.arange(9).reshape(3, 3))
    plotter = Numbers(values, color=colors)
    h.add_plot(side, plotter)
    h.render()

    if side in ("left", "right"):
        # Horizontal bars are drawn bottom-to-top, so highest y is row 0
        bars = sorted(plotter.bars, key=lambda b: b.get_y(), reverse=True)
        rendered_values = [b.get_width() for b in bars]
    else:
        bars = sorted(plotter.bars, key=lambda b: b.get_x())
        rendered_values = [b.get_height() for b in bars]

    rendered_colors = [mcolors.to_hex(b.get_facecolor()) for b in bars]
    expected_colors = [mcolors.to_hex(c) for c in colors]

    assert rendered_values == values
    assert rendered_colors == expected_colors


def test_numbers_horizontal_colors_with_row_groups():
    values = [10, 20, 30, 40]
    colors = ["red", "green", "blue", "orange"]
    h = ma.Heatmap(np.arange(12).reshape(4, 3))
    h.group_rows(["g1", "g1", "g2", "g2"], order=["g1", "g2"])
    plotter = Numbers(values, color=colors)
    h.add_left(plotter, name="nums")
    h.render()

    axes = h.get_ax("nums")
    rendered = []
    for ax in axes:
        bars = sorted(ax.patches, key=lambda b: b.get_y(), reverse=True)
        for b in bars:
            rendered.append((b.get_width(), mcolors.to_hex(b.get_facecolor())))

    expected = [(v, mcolors.to_hex(c)) for v, c in zip(values, colors)]
    assert rendered == expected


def test_upset_sets_size_bar_colors_match_sets_color():
    data = UpsetData.from_sets(
        [[1, 2, 3, 4], [3, 4, 5], [5, 6]], sets_names=["A", "B", "C"]
    )
    sets_color = ["red", "green", "blue"]
    u = Upset(data, sets_color=sets_color, sort_sets="descending")
    u.render()

    # Top-to-bottom order matches u.sets_size and u.sets_color
    bars = sorted(u._sets_size_bar.bars, key=lambda b: b.get_y(), reverse=True)
    rendered_sizes = [b.get_width() for b in bars]
    rendered_colors = [mcolors.to_hex(b.get_facecolor()) for b in bars]

    assert rendered_sizes == u.sets_size.tolist()
    assert rendered_colors == [mcolors.to_hex(c) for c in sets_color]
