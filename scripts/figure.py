"""Render and validate the public stablecoin IV and Ethereum BUIDL figures."""
import argparse
import hashlib
import re
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from matplotlib import pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Patch
import numpy as np


INK, PAPER = "#142E28", "#F4F5EF"
FONT_DIR = Path(__file__).resolve().parent.parent / "assets/fonts"
FONT_HASHES = {
    "Archivo-VF.ttf": "0e094a7d3c7c4c25cf1310c4b30014f1dae9332220b1c2c88f4fa996f0b05053",
    "IBMPlexSans-Regular.ttf": "975dcda37d80f038dcd143c22e33ca2d97a0cc5a929aace1c749153b0fe1afa5",
}
FILES = {
    "stablecoin": ("stablecoin-extension.json", "stablecoin-yield-response.png"),
    "fund": ("fund-results.json", "fund-yield-response.png"),
}


def ordered(estimate, narrow, wide=None):
    low, high = narrow
    if not (np.all(low <= estimate) and np.all(estimate <= high)
            and (wide is None or np.all((wide[0] <= low) & (high <= wide[1])))):
        raise ValueError("Unordered intervals")


def stable_arrays(source):
    path = source["iv_inherited_modified_impact"]
    days = np.array(sorted(map(int, path)))
    series = [path[str(day)]["coefficients"]["flow"] for day in days]
    estimate = np.array([point["estimate"] for point in series]) * 3.5
    narrow, wide = (np.array([point[key] for point in series]).T * 3.5
                    for key in ("pointwise95", "simultaneous95"))
    if not np.array_equal(days, np.arange(41)):
        raise ValueError("Unexpected horizon range")
    ordered(estimate, narrow, wide)
    return days, estimate, narrow, wide


def stablecoin(source, font, heading, check):
    h, estimate, narrow, wide = stable_arrays(source)
    ink, paper = INK, PAPER
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=100, facecolor=paper)
    fig.subplots_adjust(left=0.09, right=0.947, top=0.755, bottom=0.18)
    ax.set_facecolor(paper)
    wide_artist = ax.fill_between(h, *wide, color=ink, alpha=0.12, linewidth=0)
    narrow_artist = ax.fill_between(h, *narrow, color=ink, alpha=0.24, linewidth=0)
    baseline = ax.axhline(0, linestyle=(0, (4, 4)), color=ink, lw=1.3, zorder=2)
    (line,) = ax.plot(h, estimate, color=ink, linewidth=2.6, zorder=3)
    impact = ax.scatter(0, estimate[0], marker="D", s=68, facecolor=paper, edgecolor=ink, lw=1.7, zorder=4)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xlim(-0.5, 40.5)
    low, high = float(np.min(wide)), float(np.max(wide))
    ax.set_ylim(min(-10, low - 0.5), max(5, high + 0.5))
    ax.set_yticks(np.arange(5*np.ceil(low/5), 5*np.floor(high/5)+1, 5))
    ax.set_xticks(range(0, 41, 10))
    ax.tick_params(length=0, labelsize=25, colors=ink)
    style_axes(ax, font, 25)
    fig.text(0.056, 0.907, "The yield dip is uncertain", color=ink, fontsize=43,
             fontproperties=heading, weight="bold")
    fig.text(0.056, 0.817, "bp per +$3.5B", color=ink, fontsize=25, fontproperties=font)
    legend = fig.legend(handles=[Patch(facecolor=ink, alpha=0.33, label="95% pointwise"),
                       Patch(facecolor=ink, alpha=0.12, label="95% simultaneous")],
              loc="upper right", bbox_to_anchor=(0.967, 0.86), ncols=2, frameon=False,
                        labelcolor=ink, borderaxespad=0, prop={"size": 25})
    for label in legend.get_texts():
        label.set_fontproperties(font)
        label.set_fontsize(25)
    fig.text(0.056, 0.048, "3-month yields · Stablecoin IV · 2021–26", color=ink, fontsize=25, fontproperties=font)
    fig.text(0.946, 0.048, "Weekdays ahead", color=ink, fontsize=25, ha="right", fontproperties=font)
    if check:
        np.testing.assert_array_equal(line.get_xdata(), h)
        np.testing.assert_array_equal(line.get_ydata(), estimate)
        np.testing.assert_array_equal(baseline.get_ydata(), [0, 0])
        np.testing.assert_array_equal(impact.get_offsets(), [[0, estimate[0]]])
        for artist, bounds in ((narrow_artist, narrow), (wide_artist, wide)):
            vertices = artist.get_paths()[0].vertices
            drawn = np.array([[vertices[vertices[:, 0] == day, 1].min() for day in h],
                              [vertices[vertices[:, 0] == day, 1].max() for day in h]])
            np.testing.assert_array_equal(drawn, bounds)
    copy = [label.get_text() for label in fig.texts + legend.get_texts()]
    return fig, copy


def style_axes(ax, font, size):
    for tick in ax.get_xticklabels() + ax.get_yticklabels():
        tick.set_fontproperties(font)
        tick.set_fontsize(size)


def fund_arrays(source, sample, treatment, side):
    point = source["samples"][sample]["scenarios"][treatment]["10"]["coefficients"][side]
    estimate, bounds = point["estimate"], np.array(point["pointwise95"])
    # Plot the predicted change for a positive size in either direction.
    if side == "negative":
        estimate, bounds = -estimate, -bounds[::-1]
    ordered(estimate, bounds)
    return estimate / 10, bounds / 10


def fund(source, font, heading, check):
    fig, axes = plt.subplots(1, 2, figsize=(12, 6.75), dpi=100, facecolor=PAPER, sharex=True)
    fig.subplots_adjust(left=0.22, right=0.93, top=0.56, bottom=0.20, wspace=0.18)
    title = fig.text(0.056, 0.92, "2026 BUIDL outflows\npreceded higher bill yields", va="top",
                     color=INK, fontsize=42, fontproperties=heading)
    subtitle = fig.text(0.056, 0.67, "Ethereum · Day 10 · bp/$100M · 95% pointwise",
                        color=INK, fontsize=24, fontproperties=font)
    copy = [title.get_text(), subtitle.get_text()]
    x_min, x_max = -3, 8.5
    sides = (("positive", 0.16, "o", "Inflow"), ("negative", -0.16, "D", "Outflow"))
    treatments = (("primary", 1), ("net_mapped_reserve", 0))
    for ax, sample, label in zip(axes, ("full", "2026"), ("Full", "2026"), strict=True):
        ax.set_facecolor(PAPER)
        ax.set_title(label, color=INK, fontproperties=font, loc="left", pad=15).set_fontsize(27)
        copy.append(label)
        for spine in ax.spines.values():
            spine.set_visible(False)
        zero = ax.axvline(0, linestyle=(0, (4, 4)), color=INK, lw=1.3)
        if check:
            np.testing.assert_array_equal(zero.get_xdata(), [0, 0])
        for treatment, row in treatments:
            for side, offset, marker, _ in sides:
                estimate, bounds = fund_arrays(source, sample, treatment, side)
                at = row + offset
                whisker = ax.hlines(at, *bounds, color=INK, lw=2.3)
                dot = ax.scatter(estimate, at, marker=marker, s=52, color=INK,
                                 facecolor=INK if side == "negative" else PAPER, linewidth=1.8, zorder=3)
                if check:
                    if bounds[0] < x_min or bounds[1] > x_max:
                        raise ValueError("Clipped fund interval")
                    np.testing.assert_array_equal(whisker.get_segments()[0], [[bounds[0], at], [bounds[1], at]])
                    np.testing.assert_array_equal(dot.get_offsets(), [[estimate, at]])
        ax.set_ylim(-0.42, 1.42)
        ax.set_xticks([-2.5, 0, 2.5, 5, 7.5])
        ax.set_xlim(x_min, x_max)
        ax.tick_params(length=0, colors=INK, pad=9)
    axes[0].set_yticks([1, 0], ["Gross", "Less reserves"])
    axes[1].set_yticks([])
    copy.extend(["Gross", "Less reserves"])
    for ax in axes:
        style_axes(ax, font, 22)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], marker=marker, linestyle="none", markersize=9, color=INK,
                      markerfacecolor=INK if side == "negative" else PAPER, label=label)
               for side, _, marker, label in sides]
    copy.extend(handle.get_label() for handle in handles)
    legend = fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.52, 0.035),
                        ncols=2, frameon=False, labelcolor=INK, prop=font)
    for label in legend.get_texts():
        label.set_fontsize(24)
    return fig, copy


def verify_layout(fig, copy):
    words = sum(len(re.findall(r"\b[\w$%/]+(?:[–-][\w$%/]+)*", label)) for label in copy)
    if words > 20:
        raise ValueError(f"Card uses {words} words")
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    width, height = fig.canvas.get_width_height()
    text_artists = [artist for artist in fig.findobj(matplotlib.text.Text)
                    if artist.get_visible() and artist.get_text().strip()]
    boxes = []
    for artist in text_artists:
        box = artist.get_window_extent(renderer)
        if not (0 <= box.x0 < box.x1 <= width and 0 <= box.y0 < box.y1 <= height):
            raise ValueError(f"Clipped text: {artist.get_text()}")
        if any(box.overlaps(other) for other in boxes):
            raise ValueError(f"Overlapping text: {artist.get_text()}")
        boxes.append(box)
    def luminance(color):
        rgb = np.array(matplotlib.colors.to_rgb(color))
        linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055)**2.4)
        return float(linear @ [0.2126, 0.7152, 0.0722])
    contrast = (luminance(PAPER) + 0.05) / (luminance(INK) + 0.05)
    if contrast < 4.5:
        raise ValueError("Insufficient text contrast")
    print(f"Verified plotted arrays, interval order, zero line, text bounds, {words} words, {contrast:.2f}:1 contrast")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kind", choices=FILES, default="stablecoin")
    parser.add_argument("--input", type=Path)
    parser.add_argument("--font-dir", type=Path, default=FONT_DIR,
                        help="Directory with the pinned Proofline font files (default: bundled)")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", action="store_true", help="Check plotted arrays, layout and copy")
    args = parser.parse_args()
    source, output = (Path("evidence") / filename for filename in FILES[args.kind])
    for name, expected in FONT_HASHES.items():
        if hashlib.sha256((args.font_dir / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Font fingerprint differs: {name}")
    font = FontProperties(fname=args.font_dir / "IBMPlexSans-Regular.ttf")
    with TemporaryDirectory() as directory:
        heading_path = Path(directory) / "Archivo-850.ttf"
        with TTFont(args.font_dir / "Archivo-VF.ttf") as variable:
            instantiateVariableFont(variable, {"wght": 850}, inplace=True).save(heading_path)
        heading = FontProperties(fname=heading_path)
        render = {"stablecoin": stablecoin, "fund": fund}[args.kind]
        fig, copy = render(json.loads((args.input or source).read_text()), font, heading, args.check)
        if args.check:
            verify_layout(fig, copy)
        fig.savefig(args.output or output, facecolor=PAPER, metadata={"Description": "Proofline v1.0.0"})
        plt.close(fig)


if __name__ == "__main__":
    main()
