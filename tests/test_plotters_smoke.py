"""Smoke tests: each plotter renders without error."""

import matplotlib.colors as mcolors
import numpy as np
import pandas as pd
import pytest
import marsilea as ma
import marsilea.plotter as mp
from marsilea.plotter.mesh import MeshBase


@pytest.fixture
def rng():
    return np.random.default_rng(0)


@pytest.fixture
def data_2d(rng):
    return rng.standard_normal((8, 6))


@pytest.fixture
def data_1d(rng):
    return rng.standard_normal(6)


@pytest.fixture
def data_1d_row(rng):
    return rng.standard_normal(8)


@pytest.fixture
def text_1d():
    return [f"L{i}" for i in range(6)]


@pytest.fixture
def text_1d_row():
    return [f"R{i}" for i in range(8)]


# --- Numbers ---


def test_numbers(data_2d, data_1d):
    h = ma.Heatmap(data_2d)
    h.add_top(mp.Numbers(data_1d))
    h.render()


# --- StackBar ---


def test_stackbar(data_2d, rng):
    stack_data = pd.DataFrame(rng.random((3, 6)), index=["cat_a", "cat_b", "cat_c"])
    h = ma.Heatmap(data_2d)
    h.add_top(mp.StackBar(stack_data))
    h.render()


def test_stackbar_legend_default_palette(data_2d, rng):
    # The default palette is 16 colors regardless of item count; the legend must
    # trim it to the labels or legendkit rejects the length mismatch.
    stack_data = pd.DataFrame(rng.random((3, 6)), index=["cat_a", "cat_b", "cat_c"])
    h = ma.Heatmap(data_2d)
    h.add_top(mp.StackBar(stack_data))
    h.add_legends()
    h.render()


# --- legend kwargs isolation ---


def test_set_legends_does_not_leak_between_plotters(data_2d):
    # `_legend_kws` starts as a class attribute on MeshBase; set_legends must
    # not write through to it
    a = mp.SizedMesh(data_2d)
    b = mp.MarkerMesh(data_2d > 0.5)
    a.set_legends(title="A")
    assert a._legend_kws == {"title": "A"}
    assert b._legend_kws == {}
    assert MeshBase._legend_kws == {}


def test_set_legends_on_stackbar(data_2d, rng):
    # StackBar holds `_legend_kws` but used to inherit the RenderPlan stub
    stack_data = pd.DataFrame(rng.random((3, 6)), index=["cat_a", "cat_b", "cat_c"])
    sb = mp.StackBar(stack_data)
    sb.set_legends(title="Cats")
    assert sb._legend_kws == {"title": "Cats", "size": 1}
    h = ma.Heatmap(data_2d)
    h.add_top(sb)
    h.add_legends()
    h.render()


def test_set_legends_unsupported_raises(data_1d):
    with pytest.raises(NotImplementedError):
        mp.Numbers(data_1d).set_legends(title="x")


# --- CenterBar ---


def test_centerbar(data_2d, rng):
    center_data = rng.random((6, 2))  # (n_items, 2) shape
    h = ma.Heatmap(data_2d)
    h.add_top(mp.CenterBar(center_data, names=["A", "B"]))
    h.render()


@pytest.mark.parametrize("side", ["top", "left"])
def test_centerbar_colors_follow_series(side):
    # Each series must keep its own color whatever the orientation. The
    # horizontal layout used to swap the colors of the two series.
    small = np.arange(1, 6)
    large = small * 10
    cb = mp.CenterBar(
        np.column_stack([small, large]), names=["A", "B"], colors=["red", "blue"]
    )
    h = ma.Heatmap(np.random.default_rng(0).random((5, 5)))
    getattr(h, f"add_{side}")(cb)
    h.render()

    ax = next(a for a in h.figure.axes if len(a.patches) == 10)
    sizes = {}
    for patch in ax.patches:
        size = patch.get_height() if side == "top" else patch.get_width()
        sizes.setdefault(mcolors.to_hex(patch.get_facecolor()), []).append(abs(size))
    assert sorted(sizes[mcolors.to_hex("red")]) == sorted(small)
    assert sorted(sizes[mcolors.to_hex("blue")]) == sorted(large)


# --- Labels ---


def test_labels(data_2d, text_1d):
    h = ma.Heatmap(data_2d)
    h.add_top(mp.Labels(text_1d))
    h.render()


def test_labels_left(data_2d, text_1d_row):
    h = ma.Heatmap(data_2d)
    h.add_left(mp.Labels(text_1d_row))
    h.render()


# --- Title ---


def test_title_plotter(data_2d):
    h = ma.Heatmap(data_2d)
    h.add_top(mp.Title("Top Title"))
    h.add_left(mp.Title("Left Title"))
    h.render()


# --- Chunk ---


def test_chunk(data_2d):
    h = ma.Heatmap(data_2d)
    labels = ["A"] * 3 + ["B"] * 3  # 6 cols
    h.group_cols(labels, order=["A", "B"])
    h.add_top(mp.Chunk(["A", "B"]))
    h.render()


# --- TextMesh ---


def test_textmesh(rng):
    text_data = rng.choice(list("ABCD"), (8, 6))
    wb = ma.WhiteBoard()
    wb.add_layer(mp.TextMesh(text_data))
    wb.render()


# --- AnnoLabels ---


def test_anno_labels_mark(data_2d, text_1d_row):
    # The `mark` path is numpy-API sensitive: it broke silently on a numpy bump
    # and only the docs build caught it.
    h = ma.Heatmap(data_2d)
    h.add_right(mp.AnnoLabels(text_1d_row, mark=[text_1d_row[0], text_1d_row[-1]]))
    h.render()


# --- MarkerMesh ---


def test_markermesh(rng):
    bool_data = rng.random((8, 6)) > 0.5
    wb = ma.WhiteBoard()
    wb.add_layer(mp.MarkerMesh(bool_data))
    wb.render()


# --- Area ---


def test_area(data_2d, data_1d):
    h = ma.Heatmap(data_2d)
    h.add_top(mp.Area(np.abs(data_1d)))
    h.render()


# --- Arc ---


def test_arc(data_2d):
    anchors = np.arange(6)
    links = [(0, 3), (1, 5), (2, 4)]
    h = ma.Heatmap(data_2d)
    h.add_top(mp.Arc(anchors, links))
    h.render()


# --- Range ---


def test_range(data_2d, rng):
    df = pd.DataFrame({"low": rng.random(8), "high": rng.random(8) + 1})
    h = ma.Heatmap(data_2d)
    h.add_left(mp.Range(df))
    h.render()


# --- Seaborn wrappers ---


@pytest.mark.parametrize(
    "PlotClass", [mp.Bar, mp.Box, mp.Boxen, mp.Violin, mp.Point, mp.Strip, mp.Swarm]
)
def test_seaborn_wrappers(rng, PlotClass):
    data = rng.standard_normal((8, 6))
    side_data = rng.standard_normal((3, 6))  # 3 replicates per column
    cb = ma.ClusterBoard(data)
    cb.add_layer(mp.ColorMesh(data))
    cb.add_top(PlotClass(side_data))
    cb.render()


@pytest.mark.parametrize(
    "PlotClass", [mp.Bar, mp.Box, mp.Boxen, mp.Violin, mp.Point, mp.Strip, mp.Swarm]
)
@pytest.mark.parametrize("side", ["top", "bottom", "left", "right"])
@pytest.mark.parametrize("native_scale", [False, True])
def test_seaborn_cat_axis_stays_aligned(rng, PlotClass, side, native_scale):
    """The categorical axis must span one unit per category, even after an autoscale.

    Seaborn leaves autoscaling on for the categorical axis, so anything that
    triggers a rescale (an overlay, ``ax.margins``, a shared axis) used to move
    the plot out of alignment with the rest of the canvas. Under
    ``native_scale`` seaborn skips its adjustment entirely, so the span and the
    direction both have to come from us.
    """
    is_horizontal = side in ("left", "right")
    n_cat = 8 if is_horizontal else 6
    h = ma.Heatmap(rng.standard_normal((8, 6)))
    h.add_plot(
        side,
        PlotClass(rng.standard_normal((20, n_cat)), native_scale=native_scale),
        name="p",
    )
    h.render()

    ax = h.get_ax("p")
    ax.scatter([0], [0])  # an overlay requests an autoscale on the next draw
    h.figure.canvas.draw()

    lo, hi = ax.get_ylim() if is_horizontal else ax.get_xlim()
    assert abs(hi - lo) == pytest.approx(n_cat)
    # a horizontal plot runs top-to-bottom, like the rows of the main canvas
    assert (lo > hi) == is_horizontal


def test_stackbar_plain_array(data_2d, rng):
    # A 2D numpy array without item names used to fail with a TypeError while
    # checking the number of colors against the (missing) item names.
    stack_data = rng.random((3, 6))
    h = ma.Heatmap(data_2d)
    h.add_top(mp.StackBar(stack_data))
    h.add_legends()
    h.render()


def test_stackbar_plain_array_too_few_colors(rng):
    with pytest.raises(ValueError, match="number of colors"):
        mp.StackBar(rng.random((3, 6)), colors=["red", "blue"])


# --- Color limits ---


@pytest.mark.parametrize("legend", [False, True])
@pytest.mark.parametrize("split", [False, True])
@pytest.mark.parametrize(
    "options",
    [
        lambda: {"center": 0},
        lambda: {"norm": mcolors.Normalize()},
        lambda: {"norm": mcolors.LogNorm()},
    ],
    ids=["center", "Normalize", "LogNorm"],
)
def test_heatmap_color_limits_cover_all_data(options, split, legend):
    # The first block only spans 1 to 2, the largest value is in the second.
    data = np.array([[1.0, 2.0], [2.0, 1.0], [4.0, 100.0], [0.5, 50.0]])
    kws = options()
    h = ma.Heatmap(data, **kws)
    if split:
        h.cut_rows([2])
    if legend:
        h.add_legends()
    h.render()
    for ax in np.ravel(h.get_main_ax()):
        norm = ax.collections[0].norm
        assert norm.vmax == 100
        # all values are above the center, which then sits in the middle
        assert norm.vmin == (-100 if "center" in kws else 0.5)


def test_sized_heatmap_color_limits_cover_all_data():
    color = np.array([[-1.0, 1.0], [1.0, -1.0], [-10.0, 20.0], [5.0, -5.0]])
    h = ma.SizedHeatmap(np.abs(color), color=color, center=0)
    h.cut_rows([2])
    h.render()
    for ax in np.ravel(h.get_main_ax()):
        norm = ax.collections[0].norm
        assert (norm.vmin, norm.vmax) == (-10, 20)


def test_color_limits_skip_masked_and_nan_cells():
    data = np.array([[-1.0, 1.0], [np.nan, 3.0], [-2.0, 100.0]])
    mesh = mp.ColorMesh(data, center=0, mask=data == 100)
    assert (mesh.norm.vmin, mesh.norm.vmax) == (-2, 3)


# --- Forest Plot ---


def test_forest_plot(data_2d):
    data = pd.DataFrame({
        "estimate": [0.8, 1.2, 1.5, 0.9, 1.1, 1.4, 0.7, 1.3],
        "lower": [0.5, 0.9, 1.1, 0.6, 0.8, 1.0, 0.4, 1.0],
        "upper": [1.1, 1.5, 1.9, 1.2, 1.4, 1.8, 1.0, 1.6],
    })

    h = ma.Heatmap(data_2d)
    h.add_left(mp.ForestPlot(data))
    h.render()


def test_forest_plot_top(data_2d):
    data = np.array([
    [0.8, 0.5, 1.1],
    [1.2, 0.9, 1.5],
    [1.5, 1.1, 1.9],
    [0.9, 0.6, 1.2],
    [1.1, 0.8, 1.4],
    [1.4, 1.0, 1.8],
])

    h = ma.Heatmap(data_2d)
    h.add_top(mp.ForestPlot(data))
    h.render()


def test_forest_plot_invalid_data():
    data = np.array([
        [0.8, 0.9, 1.1],
        [1.2, 0.9, 1.5],
    ])

    with pytest.raises(ValueError):
        mp.ForestPlot(data)
