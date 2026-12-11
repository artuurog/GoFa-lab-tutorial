"""
Plot the force log written by FC_Push.modx.

Setup:
  1. Run FC_Push.modx on the controller. It writes HOME:/fc_push.csv.
  2. Copy fc_push.csv from the controller next to this script
     (FlexPendant file manager, RobotStudio File Transfer or FTP).
  3. Run:
        python ForceControl/plot_fc_push.py
     or give another file, and optionally save the figure:
        python ForceControl/plot_fc_push.py path/to/fc_push.csv --save fc_push.png

Three panels share the time axis: contact forces, torques and TCP travel.
The push phase is shaded and the target force F_PUSH is drawn as a dashed line.
The push statistics are computed as on the FlexPendant: |Fz| after SETTLE_TIME.
"""

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt

# ---------------------------------------------------------------- Configuration
# Must match the constants in FC_Push.modx
F_PUSH = 20.0       # [N] reference force while pushing
SETTLE_TIME = 0.5   # [s] start of the push left out of the statistics

DEFAULT_CSV = Path(__file__).with_name("fc_push.csv")

# Colors follow the axis: x, y and z have the same color in the force and torque panels.
AXIS_COLORS = {"x": "#257de0", "y": "#f47230", "z": "#00b894"}
INK = "#191919"
INK_SECONDARY = "#666666"
GRID = "#e7e7e7"
BASELINE = "#c2c2c2"
PUSH_SHADE = "#f3f3f3"


# ---------------------------------------------------------------- Data
def load(path):
    """Read the CSV into one list per column. Incomplete rows (aborted run) are skipped."""
    columns = None
    with open(path, newline="") as file:
        reader = csv.DictReader(file)
        columns = {name: [] for name in reader.fieldnames}
        for row in reader:
            try:
                values = {k: (v if k == "phase" else float(v)) for k, v in row.items()}
            except (TypeError, ValueError):
                continue
            for name, value in values.items():
                columns[name].append(value)
    if not columns or not columns["t_s"]:
        raise SystemExit(f"No samples in {path}")
    return columns


def push_stats(data):
    """Mean and max |Fz| of the push phase after SETTLE_TIME, and the push start time."""
    push = [i for i, phase in enumerate(data["phase"]) if phase == "push"]
    if not push:
        return None
    t_start = data["t_s"][push[0]]
    settled = [abs(data["fz_N"][i]) for i in push if data["t_s"][i] - t_start >= SETTLE_TIME]
    peak = max(abs(data["fz_N"][i]) for i in push)
    mean = sum(settled) / len(settled) if settled else float("nan")
    sign = -1.0 if sum(data["fz_N"][i] for i in push) < 0 else 1.0
    return {"t_start": t_start, "mean": mean, "max": peak, "n": len(settled), "sign": sign}


# ---------------------------------------------------------------- Plot
def style(ax, ylabel):
    ax.set_ylabel(ylabel, color=INK_SECONDARY)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=INK_SECONDARY, labelcolor=INK_SECONDARY)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(BASELINE)


def plot(data, stats, title):
    t = data["t_s"]
    fig, (ax_f, ax_t, ax_d) = plt.subplots(3, 1, sharex=True, figsize=(10, 8), layout="constrained")

    for axis in "xyz":
        color = AXIS_COLORS[axis]
        ax_f.plot(t, data[f"f{axis}_N"], color=color, linewidth=1.8, label=f"F{axis}")
        ax_t.plot(t, data[f"t{axis}_Nm"], color=color, linewidth=1.8, label=f"T{axis}")
    ax_d.plot(t, data["travel_mm"], color=INK, linewidth=1.8)

    if stats:
        # Shade the push phase and mark where contact was detected.
        for ax in (ax_f, ax_t, ax_d):
            ax.axvspan(stats["t_start"], t[-1], color=PUSH_SHADE, zorder=0)
            ax.axvline(stats["t_start"], color=BASELINE, linewidth=1)
        target = stats["sign"] * F_PUSH
        ax_f.axhline(target, color=INK_SECONDARY, linewidth=1, linestyle="--")
        ax_f.annotate(f"target {target:+.0f} N", (t[0], target), xytext=(4, 4),
                      textcoords="offset points", color=INK_SECONDARY, fontsize=9)
        trans = ax_f.get_xaxis_transform()
        ax_f.text((t[0] + stats["t_start"]) / 2, 1.02, "search", transform=trans,
                  ha="center", color=INK_SECONDARY, fontsize=9)
        ax_f.text((stats["t_start"] + t[-1]) / 2, 1.02, "push", transform=trans,
                  ha="center", color=INK_SECONDARY, fontsize=9)
        title += f"   |Fz| mean {stats['mean']:.1f} N, max {stats['max']:.1f} N"

    style(ax_f, "Force [N]")
    style(ax_t, "Torque [Nm]")
    style(ax_d, "TCP travel [mm]")
    ax_d.set_xlabel("Time [s]", color=INK_SECONDARY)
    for ax in (ax_f, ax_t):
        ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), frameon=False, labelcolor=INK)
    fig.suptitle(title, color=INK, x=0.01, ha="left", fontsize=12)
    return fig


def main():
    parser = argparse.ArgumentParser(description="Plot the force log of FC_Push.modx.")
    parser.add_argument("csv", nargs="?", default=DEFAULT_CSV, type=Path)
    parser.add_argument("--save", type=Path, help="save the figure to this file instead of showing it")
    args = parser.parse_args()

    data = load(args.csv)
    stats = push_stats(data)
    if stats:
        print(f"Push samples after {SETTLE_TIME} s: {stats['n']}")
        print(f"Mean |Fz| [N]: {stats['mean']:.2f}")
        print(f"Max  |Fz| [N]: {stats['max']:.2f}")
    else:
        print("No push phase in the log (the run was aborted during the search).")

    fig = plot(data, stats, f"Force Control push: {args.csv.name}")
    if args.save:
        fig.savefig(args.save, dpi=150)
        print(f"Saved {args.save}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
