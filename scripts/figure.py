"""Render the public IV path and both 95% uncertainty bands."""
import argparse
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("evidence/stablecoin-extension.json"))
    parser.add_argument("--output", type=Path, default=Path("evidence/stablecoin-yield-response.png"))
    parser.add_argument("--font-dir", type=Path, help="Directory with the Proofline Archivo and IBM Plex font files")
    args = parser.parse_args()
    path = json.loads(args.input.read_text())["iv_inherited_modified_impact"]
    h = np.array(sorted(map(int, path)))
    series = [path[str(day)]["coefficients"]["flow"] for day in h]
    estimate = np.array([point["estimate"] for point in series]) * 3.5
    narrow, wide = (np.array([point[key] for point in series]).T * 3.5
                    for key in ("pointwise95", "simultaneous95"))
    if not (np.array_equal(h, np.arange(41)) and np.all(wide[0] <= narrow[0])
            and np.all(narrow[0] <= estimate) and np.all(estimate <= narrow[1])
            and np.all(narrow[1] <= wide[1])):
        raise ValueError("Unexpected horizon range or unordered intervals")

    ink, paper = "#142E28", "#F4F5EF"
    font = FontProperties(fname=args.font_dir / "IBMPlexSans-Regular.ttf") if args.font_dir else None
    font_scratch = TemporaryDirectory()
    heading = None
    if args.font_dir:
        heading_path = Path(font_scratch.name) / "Archivo-850.ttf"
        with TTFont(args.font_dir / "Archivo-VF.ttf") as variable:
            instantiateVariableFont(variable, {"wght": 850}, inplace=True).save(heading_path)
        heading = FontProperties(fname=heading_path)
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=100, facecolor=paper)
    fig.subplots_adjust(left=0.09, right=0.947, top=0.755, bottom=0.18)
    ax.set_facecolor(paper)
    ax.fill_between(h, *wide, color=ink, alpha=0.12, linewidth=0)
    ax.fill_between(h, *narrow, color=ink, alpha=0.24, linewidth=0)
    ax.axhline(0, linestyle=(0, (4, 4)), color=ink, lw=1.3, zorder=2)
    ax.plot(h, estimate, color=ink, linewidth=2.6, zorder=3)
    ax.scatter(0, estimate[0], marker="D", s=68, facecolor=paper, edgecolor=ink, lw=1.7, zorder=4)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xlim(-0.5, 40.5)
    low, high = float(np.min(wide)), float(np.max(wide))
    ax.set_ylim(min(-10, low - 0.5), max(5, high + 0.5))
    ax.set_yticks(np.arange(5*np.ceil(low/5), 5*np.floor(high/5)+1, 5))
    ax.set_xticks(range(0, 41, 10))
    ax.tick_params(length=0, labelsize=25, colors=ink)
    if font:
        for tick in ax.get_xticklabels() + ax.get_yticklabels():
            tick.set_fontproperties(font)
            tick.set_fontsize(25)
    fig.text(0.056, 0.907, "The yield dip is uncertain", color=ink, fontsize=43,
             fontproperties=heading, weight="bold")
    fig.text(0.056, 0.817, "bp per +$3.5B", color=ink, fontsize=25, fontproperties=font)
    legend = fig.legend(handles=[Patch(facecolor=ink, alpha=0.33, label="95% pointwise"),
                       Patch(facecolor=ink, alpha=0.12, label="95% simultaneous")],
              loc="upper right", bbox_to_anchor=(0.967, 0.86), ncols=2, frameon=False,
                        labelcolor=ink, borderaxespad=0, prop={"size": 25})
    if font:
        for label in legend.get_texts():
            label.set_fontproperties(font)
            label.set_fontsize(25)
    fig.text(0.056, 0.048, "Public stablecoin IV · 2021–26", color=ink, fontsize=25, fontproperties=font)
    fig.text(0.946, 0.048, "Weekdays ahead", color=ink, fontsize=25, ha="right", fontproperties=font)
    fig.savefig(args.output, facecolor=paper, metadata={"Description": "Proofline v1.0.0; public IV path"})
    plt.close(fig)
    font_scratch.cleanup()


if __name__ == "__main__":
    main()
