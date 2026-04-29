"""
Project 3: Merge Sort Visualization
====================================
Tools: Matplotlib
Goal: Show how merge sort works visually with splitting and merging phases.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import random
import time

# ─────────────────────────────────────────────
# CONFIGURATION
ARRAY_SIZE = 18          # between 15 and 20
ANIMATION_DELAY = 0.4    # seconds between frames

# Color scheme
COLOR_DEFAULT   = "#4A90D9"   # blue   – untouched
COLOR_SPLIT     = "#E67E22"   # orange – currently splitting
COLOR_MERGE     = "#2ECC71"   # green  – currently merging
COLOR_SORTED    = "#9B59B6"   # purple – fully sorted
COLOR_BG        = "#1C1C2E"
COLOR_TEXT      = "#FFFFFF"

# GLOBAL STATE  (shared between sort & draw)
steps = []        # list of (array_snapshot, highlight_indices, phase_label, step_desc)

# MERGE SORT (records every step)
def merge_sort(arr, left, right, working):
    """Recursive merge sort that records split and merge steps."""
    if left >= right:
        return

    mid = (left + right) // 2

    # ── SPLIT PHASE ──────────────────────────
    highlight = list(range(left, right + 1))
    steps.append((
        working[:],
        highlight, 
        "SPLITTING",
        f"Splitting indices [{left}…{right}]  →  left [{left}…{mid}] | right [{mid+1}…{right}]"
    ))

    merge_sort(arr, left, mid, working)
    merge_sort(arr, mid + 1, right, working)

    # ── MERGE PHASE ──────────────────────────
    merge(arr, left, mid, right, working)


def merge(arr, left, mid, right, working):
    """Merge two sorted halves and record each placement."""
    left_part  = working[left : mid + 1]
    right_part = working[mid + 1 : right + 1]

    i = j = 0
    k = left

    while i < len(left_part) and j < len(right_part):
        if left_part[i] <= right_part[j]:
            working[k] = left_part[i]
            i += 1
        else:
            working[k] = right_part[j]
            j += 1

        steps.append((
            working[:],
            [k],
            "MERGING",
            f"Merging [{left}…{mid}] and [{mid+1}…{right}]  →  placed {working[k]} at index {k}"
        ))
        k += 1

    while i < len(left_part):
        working[k] = left_part[i]
        steps.append((working[:], [k], "MERGING",
                      f"Placing remaining {working[k]} at index {k}"))
        i += 1; k += 1

    while j < len(right_part):
        working[k] = right_part[j]
        steps.append((working[:], [k], "MERGING",
                      f"Placing remaining {working[k]} at index {k}"))
        j += 1; k += 1

    # Mark whole merged segment as sorted
    steps.append((
        working[:],
        list(range(left, right + 1)),
        "SORTED_SEGMENT",
        f"Segment [{left}…{right}] is now sorted ✓"
    ))


# VISUALIZATION
def get_bar_colors(n, highlight, phase):
    colors = [COLOR_DEFAULT] * n
    for idx in highlight:
        if 0 <= idx < n:
            if phase == "SPLITTING":
                colors[idx] = COLOR_SPLIT
            elif phase == "MERGING":
                colors[idx] = COLOR_MERGE
            elif phase == "SORTED_SEGMENT":
                colors[idx] = COLOR_SORTED
    return colors


def visualize(original, final_sorted):
    n = len(steps)
    print(f"\n▶  Total steps recorded: {n}")
    print(f"   Original array : {original}")
    print(f"   Sorted  array  : {final_sorted}\n")

    fig, axes = plt.subplots(1, 2, figsize=(16, 7),
                             gridspec_kw={"width_ratios": [3, 1]})
    fig.patch.set_facecolor(COLOR_BG)

    ax_bar   = axes[0]   # bar chart
    ax_info  = axes[1]   # info panel

    for ax in axes:
        ax.set_facecolor(COLOR_BG)
        for spine in ax.spines.values():
            spine.set_visible(False)

    plt.ion()
    plt.tight_layout(pad=3)

    # ── legend ────────────────────────────────
    legend_elements = [
        mpatches.Patch(color=COLOR_DEFAULT, label="Untouched"),
        mpatches.Patch(color=COLOR_SPLIT,   label="Splitting"),
        mpatches.Patch(color=COLOR_MERGE,   label="Merging"),
        mpatches.Patch(color=COLOR_SORTED,  label="Sorted segment"),
    ]

    for step_num, (snapshot, highlight, phase, desc) in enumerate(steps):
        # ── bar chart ─────────────────────────
        ax_bar.clear()
        ax_bar.set_facecolor(COLOR_BG)
        colors = get_bar_colors(len(snapshot), highlight, phase)
        bars = ax_bar.bar(range(len(snapshot)), snapshot,
                          color=colors, edgecolor="#2C2C3E", linewidth=1.2,
                          width=0.75)

        # value labels on bars
        for bar, val in zip(bars, snapshot):
            ax_bar.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + 0.5,
                        str(val),
                        ha="center", va="bottom",
                        color=COLOR_TEXT, fontsize=9, fontweight="bold")

        ax_bar.set_title("Merge Sort Visualization",
                         color=COLOR_TEXT, fontsize=15, fontweight="bold", pad=14)
        ax_bar.set_xlabel("Array Index", color=COLOR_TEXT, fontsize=11)
        ax_bar.set_ylabel("Value",       color=COLOR_TEXT, fontsize=11)
        ax_bar.tick_params(colors=COLOR_TEXT)
        ax_bar.set_xlim(-0.5, len(snapshot) - 0.5)
        ax_bar.set_ylim(0, max(snapshot) + 8)
        ax_bar.legend(handles=legend_elements, loc="upper right",
                      facecolor="#2C2C3E", labelcolor=COLOR_TEXT, fontsize=9)

        # phase badge
        badge_color = {"SPLITTING": COLOR_SPLIT,
                       "MERGING":   COLOR_MERGE,
                       "SORTED_SEGMENT": COLOR_SORTED}.get(phase, COLOR_DEFAULT)
        ax_bar.text(0.02, 0.97, f"⬤  {phase}",
                    transform=ax_bar.transAxes,
                    color=badge_color, fontsize=12, fontweight="bold",
                    va="top")

        # ── info panel ────────────────────────
        ax_info.clear()
        ax_info.set_facecolor(COLOR_BG)
        ax_info.axis("off")

        info_lines = [
            ("STEP", f"{step_num + 1} / {n}"),
            ("PHASE", phase.replace("_", " ")),
            ("ACTION", desc),
            ("", ""),
            ("ARRAY", str(snapshot)),
            ("", ""),
            ("ORIGINAL", str(original)),
            ("SORTED", str(final_sorted)),
        ]

        y = 0.95
        for label, value in info_lines:
            if label:
                ax_info.text(0.05, y, f"{label}:", color="#AAAAAA",
                             fontsize=8, va="top", transform=ax_info.transAxes)
                y -= 0.04
                ax_info.text(0.05, y, value, color=COLOR_TEXT,
                             fontsize=8.5, va="top", wrap=True,
                             transform=ax_info.transAxes)
                y -= 0.05
            else:
                y -= 0.02

        # progress bar
        progress = (step_num + 1) / n
        ax_info.add_patch(mpatches.FancyBboxPatch(
            (0.05, 0.04), 0.9, 0.03,
            boxstyle="round,pad=0.01",
            facecolor="#2C2C3E", transform=ax_info.transAxes, clip_on=False))
        ax_info.add_patch(mpatches.FancyBboxPatch(
            (0.05, 0.04), 0.9 * progress, 0.03,
            boxstyle="round,pad=0.01",
            facecolor=badge_color, transform=ax_info.transAxes, clip_on=False))
        ax_info.text(0.5, 0.01, f"Progress: {int(progress*100)}%",
                     ha="center", color=COLOR_TEXT, fontsize=8,
                     transform=ax_info.transAxes)

        plt.pause(ANIMATION_DELAY)

    # ── final sorted state ───────────────────
    ax_bar.clear()
    ax_bar.set_facecolor(COLOR_BG)
    final_colors = [COLOR_SORTED] * len(final_sorted)
    bars = ax_bar.bar(range(len(final_sorted)), final_sorted,
                      color=final_colors, edgecolor="#2C2C3E", linewidth=1.2,
                      width=0.75)
    for bar, val in zip(bars, final_sorted):
        ax_bar.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 0.5, str(val),
                    ha="center", va="bottom",
                    color=COLOR_TEXT, fontsize=9, fontweight="bold")

    ax_bar.set_title("✅  Merge Sort Complete — Array Fully Sorted!",
                     color="#2ECC71", fontsize=14, fontweight="bold", pad=14)
    ax_bar.set_xlabel("Array Index", color=COLOR_TEXT, fontsize=11)
    ax_bar.set_ylabel("Value",       color=COLOR_TEXT, fontsize=11)
    ax_bar.tick_params(colors=COLOR_TEXT)
    ax_bar.set_xlim(-0.5, len(final_sorted) - 0.5)
    ax_bar.set_ylim(0, max(final_sorted) + 8)
    ax_bar.legend(handles=legend_elements, loc="upper right",
                  facecolor="#2C2C3E", labelcolor=COLOR_TEXT, fontsize=9)
    plt.ioff()
    plt.show()


# STEP-PRINT FALLBACK  (text mode)
def print_steps():
    print("\n" + "═"*70)
    print("  MERGE SORT — STEP-BY-STEP TRACE")
    print("═"*70)
    for i, (snapshot, highlight, phase, desc) in enumerate(steps):
        phase_tag = {"SPLITTING": "🔀 SPLIT", "MERGING": "🔗 MERGE",
                     "SORTED_SEGMENT": "✅ SORTED"}.get(phase, phase)
        print(f"\nStep {i+1:03d}  [{phase_tag}]")
        print(f"  {desc}")
        # annotated array display
        display = ""
        for idx, val in enumerate(snapshot):
            if idx in highlight:
                display += f"[{val:2d}] "
            else:
                display += f" {val:2d}  "
        print(f"  Array: {display}")
    print("\n" + "═"*70)



# MAIN

def main():
    random.seed(42)   # remove for truly random each run
    original = random.sample(range(1, 100), ARRAY_SIZE)
    working  = original[:]

    print("=" * 60)
    print("  PROJECT 3 — MERGE SORT VISUALIZATION")
    print("=" * 60)
    print(f"  Array size : {ARRAY_SIZE}")
    print(f"  Original   : {original}")

    # Run merge sort (populates global `steps`)
    merge_sort(original, 0, len(working) - 1, working)
    final_sorted = working[:]

    print(f"  Sorted     : {final_sorted}")
    print(f"  Total steps: {len(steps)}")
    print("=" * 60)

    # Print text trace
    print_steps()

    # Matplotlib animation
    try:
        visualize(original, final_sorted)
    except Exception as e:
        print(f"\n[Visualization error: {e}]")
        print("Text-mode trace printed above instead.")


if __name__ == "__main__":
    main()
