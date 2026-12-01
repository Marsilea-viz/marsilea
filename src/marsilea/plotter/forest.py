import numpy as np
import pandas as pd

from marsilea.plotter.base import StatsBase, RenderSpec


class ForestPlot(StatsBase):
    """Forest plot for displaying estimates and confidence intervals.

    Parameters
    ----------
    data : array-like or DataFrame
        A two-dimensional dataset with three columns:
        estimate, lower confidence bound, and upper confidence bound.
    reference : float, default: 0
        The reference value shown as a vertical or horizontal line.
    marker : str, default: 'o'
        Marker style for the estimates.
    markersize : float, default: 6
        Size of the estimate markers.
    color : str, default: '#3B82F6'
        Color of the estimate markers.
    edgecolor : str, default: 'black'
        Edge color of the estimate markers.
    linecolor : str, default: '#555555'
        Color of the confidence interval lines.
    linewidth : float, default: 1
        Width of the confidence interval lines.
    capsize : float, default: 3
        Size of the confidence interval end caps.
    reference_color : str, default: '#888888'
        Color of the reference line.
    reference_linewidth : float, default: 1
        Width of the reference line.
    label : str, default: None
        Label of the plot.

    Notes
    -----
    Data must be arranged as (estimate, lower, upper).
    The plot orientation is determined by its position on the board.
    """

    def __init__(
        self,
        data,
        reference=0,
        marker="o",
        markersize=6,
        color="#3B82F6",
        edgecolor="black",
        linecolor="#555555",
        linewidth=1,
        capsize=3,
        reference_color="#888888",
        reference_linewidth=1,
        label=None,
    ):
        if isinstance(data, pd.DataFrame):
            columns = ["estimate", "lower", "upper"]
            if all(column in data.columns for column in columns):
                data = data[columns].to_numpy()
            else:
                data = data.to_numpy()

        data = self.data_validator(data, target="2d")

        if data.shape[1] != 3:
            raise ValueError(
                "ForestPlot data must have exactly three columns: "
                "estimate, lower, and upper."
            )

        if not np.isfinite(data).all():
            raise ValueError("ForestPlot data must contain only finite values.")

        estimate, lower, upper = data.T

        if np.any(lower > upper):
            raise ValueError(
                "Lower confidence bounds must not exceed upper bounds."
            )

        if np.any(estimate < lower) or np.any(estimate > upper):
            raise ValueError(
                "Each estimate must lie between its lower and upper bounds."
            )

        self.set_data(data.T)
        self.set_label(label)

        self.reference = reference
        self.marker = marker
        self.markersize = markersize
        self.color = color
        self.edgecolor = edgecolor
        self.linecolor = linecolor
        self.linewidth = linewidth
        self.capsize = capsize
        self.reference_color = reference_color
        self.reference_linewidth = reference_linewidth

    def render_ax(self, spec: RenderSpec):
        ax = spec.ax
        data = spec.data.T

        estimate, lower, upper = data.T
        positions = np.arange(len(data)) + 0.5

        lower_error = estimate - lower
        upper_error = upper - estimate
        errors = np.vstack([lower_error, upper_error])

        if self.is_flank:
            ax.axvline(
                self.reference,
                color=self.reference_color,
                linewidth=self.reference_linewidth,
                linestyle="--",
                zorder=0,
            )

            ax.errorbar(
                estimate,
                positions,
                xerr=errors,
                fmt=self.marker,
                markersize=self.markersize,
                color=self.color,
                markeredgecolor=self.edgecolor,
                ecolor=self.linecolor,
                elinewidth=self.linewidth,
                capsize=self.capsize,
                capthick=self.linewidth,
                zorder=2,
            )

            ax.set_ylim(0, len(data))

            if self.side == "left":
                ax.invert_xaxis()

        else:
            ax.axhline(
                self.reference,
                color=self.reference_color,
                linewidth=self.reference_linewidth,
                linestyle="--",
                zorder=0,
            )

            ax.errorbar(
                positions,
                estimate,
                yerr=errors,
                fmt=self.marker,
                markersize=self.markersize,
                color=self.color,
                markeredgecolor=self.edgecolor,
                ecolor=self.linecolor,
                elinewidth=self.linewidth,
                capsize=self.capsize,
                capthick=self.linewidth,
                zorder=2,
            )

            ax.set_xlim(0, len(data))
