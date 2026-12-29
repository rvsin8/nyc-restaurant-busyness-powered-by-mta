"""Render the published December 29 aggregate accessibility sensitivity audit.

No raw permits, network calls, maps, or analyses are needed. This is solely a
visualization of the frozen receipt-verified, historical proxy (not demand).
"""

import argparse
import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

ROOT = Path(__file__).resolve().parents[1]
INK = "#161e2a"
MUTED = "#586579"
PAPER = "#f8fafc"
RULE = "#cdd5df"
TEAL = "#174b9d"
RUST = "#8a5200"
LIGHT = "#e7eef9"
WHITE = "#ffffff"
STATIONS = {
    "611": "Times Square–42 St / Port Authority",
    "610": "Grand Central–42 St",
    "447": "Flushing–Main St",
    "607": "34 St–Herald Sq",
    "318": "34 St–Penn Station (1, 2, 3)",
    "164": "34 St–Penn Station (A, C, E)",
    "612": "Lexington Av / 51–53 Sts",
    "602": "14 St–Union Sq",
    "628": "Fulton St",
    "609": "42 St–Bryant Pk / 5 Av",
}
SCENARIOS = [
    ("all_matched", "All matched"),
    ("within_2000m", "Within 2 km"),
    ("within_1000m", "Within 1 km"),
    ("full_60_reported_rows", "≥60 reported rows"),
    ("within_2000m_and_full_rows", "2 km + ≥60 rows"),
    ("within_1000m_and_full_rows", "1 km + ≥60 rows"),
]

plt.rcParams.update({
    "font.family": "DejaVu Sans", "svg.fonttype": "none",
    "svg.hashsalt": "nyc-turnstile-ledger-20261229",
    "axes.unicode_minus": False,
})


def paper(width, height):
    fig = plt.figure(figsize=(width, height), facecolor=PAPER, dpi=150)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=PAPER)
    ax.set_xlim(0, width * 100)
    ax.set_ylim(height * 100, 0)
    ax.axis("off")
    return fig, ax


def text(ax, x, y, value, size=12, color=INK, weight="normal", **kwargs):
    ax.text(x, y, value, fontsize=size, color=color, fontweight=weight,
            va="center", **kwargs)


def line(ax, x1, x2, y, color=RULE, lw=0.7):
    ax.plot([x1, x2], [y, y], color=color, lw=lw, solid_capstyle="butt")


def header(ax, width, number, title, deck):
    ax.add_patch(Rectangle((0, 0), width, 150, color=INK, lw=0))
    ax.add_patch(Rectangle((31, 24), 42, 34, color="#ffce55", lw=0))
    text(ax, 52, 41, number, 12, INK, "bold", ha="center", fontfamily="DejaVu Sans Mono")
    text(ax, 85, 41, "NYC ACCESSIBILITY STUDY", 10, WHITE, "bold")
    text(ax, width - 34, 41, "29 DEC 2026  /  AGGREGATE", 9, "#d6e1ee", ha="right", fontfamily="DejaVu Sans Mono")
    text(ax, 34, 87, title, 26, WHITE, "bold", fontfamily=["Inter", "DejaVu Sans"])
    text(ax, 34, 123, deck, 12, "#d6e1ee")


def footer(ax, width, y, title, body):
    line(ax, 34, width - 34, y, INK, 1.3)
    text(ax, 34, y + 27, title, 10, RUST, "bold", fontfamily="DejaVu Sans Mono")
    text(ax, 34, y + 50, body, 10, MUTED)


def score_ledger(study):
    fig, ax = paper(10.4, 8.5)
    header(ax, 1040, "01", "Subway access / food permits",
           "Station rank schematic · historical proxy, not restaurant demand.")
    rows = study["scenarios"]["all_matched"]["top10"]
    assert len(rows) == 10 and {r["station_complex_id"] for r in rows} == set(STATIONS)
    # The rail connects rank positions, not geographic positions or actual lines.
    ax.plot([55, 55], [233, 233 + 9 * 45], color=TEAL, lw=3, solid_capstyle="round")
    xbar, max_width = 458, 348
    scale = 180e6
    text(ax, 35, 181, "RANK", 9, MUTED, "bold", fontfamily="DejaVu Sans Mono")
    text(ax, 90, 181, "STATION COMPLEX", 10, MUTED, "bold")
    text(ax, xbar, 181, "SUMMED PROXY / MILLIONS", 10, MUTED, "bold")
    text(ax, 1006, 181, "PERMITS", 10, MUTED, "bold", ha="right")
    for v in (0, 60, 120, 180):
        x = xbar + v / 180 * max_width
        text(ax, x, 204, str(v), 9, MUTED, ha="center", fontfamily="DejaVu Sans Mono")
        ax.plot([x, x], [216, 657], color=RULE, lw=0.6)
    for i, row in enumerate(rows):
        y = 233 + i * 45
        color = "#ffce55" if i == 2 else TEAL if i < 3 else "#ffffff"
        ax.add_patch(Circle((55, y), 13, edgecolor=TEAL, facecolor=color, lw=1.7, zorder=3))
        text(ax, 55, y, f"{i+1}", 9, WHITE if i < 2 else INK, "bold", ha="center",
             fontfamily="DejaVu Sans Mono", zorder=4)
        text(ax, 89, y, STATIONS[row["station_complex_id"]], 11, INK,
             "bold" if i < 3 else "normal")
        width = row["total_proxy"] / scale * max_width
        ax.plot([xbar, xbar + width], [y, y], color=TEAL if i < 3 else "#7f9ac5",
                lw=2.5, solid_capstyle="round")
        ax.add_patch(Circle((xbar + width, y), 6, edgecolor=TEAL,
                            facecolor="#ffce55" if i == 2 else TEAL, lw=1))
        text(ax, xbar + width + 12, y, f'{row["total_proxy"]/1e6:.1f} M',
             10, INK, "bold", fontfamily="DejaVu Sans Mono")
        text(ax, 1006, y, f'{row["permits"]:,}', 11, INK, "bold" if i < 3 else "normal",
             ha="right", fontfamily="DejaVu Sans Mono")
        line(ax, 84, 1006, y + 22)
    ax.add_patch(Rectangle((34, 695), 972, 60, facecolor=LIGHT, lw=0))
    text(ax, 49, 714, "26,624 permits · 424 station candidates · 420 station groups with matches", 11, INK, "bold")
    text(ax, 49, 738, "Rank schematic, not geography or an official subway map. Station labels abbreviated.", 10, MUTED)
    footer(ax, 1040, 779, "NOT LIVE DEMAND OR RESTAURANT WAIT TIMES",
           "Proxy = MTA reported entries (2020–24) ÷ (straight-line metres + 50), summed by complex.")
    return fig


def stress_ledger(study):
    fig, ax = paper(10.4, 7.2)
    header(ax, 1040, "02", "Coverage changes. The top ten stay.",
           "Same nearest-station assignments, different inclusion filters; schematic comparison order, not time.")
    base = study["scenarios"]["all_matched"]["permits_retained"]
    xs = [100, 265, 430, 595, 760, 925]
    text(ax, 34, 182, "ALL SIX FILTERS: TOP TEN STATION MEMBERSHIP", 10, MUTED, "bold")
    ax.plot([xs[0], xs[-1]], [221, 221], color=TEAL, lw=4, solid_capstyle="round")
    for i, (key, label) in enumerate(SCENARIOS):
        row = study["scenarios"][key]
        x = xs[i]
        ax.add_patch(Circle((x, 221), 13, edgecolor=TEAL, facecolor="#ffce55" if i == 5 else WHITE, lw=2, zorder=3))
        text(ax, x, 255, f'{row["top10_overlap_with_all_matched"]}/10', 11, TEAL, "bold",
             ha="center", fontfamily="DejaVu Sans Mono")
    text(ax, 34, 294, "PERMITS RETAINED PER FILTER", 10, MUTED, "bold")
    for i, (key, label) in enumerate(SCENARIOS):
        row = study["scenarios"][key]
        x = xs[i]
        ybase, bar_max = 480, 142
        h = row["permits_retained"] / base * bar_max
        color = "#ffce55" if i == 5 else TEAL
        ax.add_patch(Rectangle((x - 33, ybase - bar_max), 66, bar_max, facecolor=LIGHT, lw=0))
        ax.add_patch(Rectangle((x - 33, ybase - h), 66, h, facecolor=color, lw=0))
        text(ax, x, ybase - h - 14, f'{row["permits_retained"]:,}', 10, INK,
             "bold", ha="center", fontfamily="DejaVu Sans Mono")
        text(ax, x, 506, label, 9, INK, "bold" if i == 5 else "normal", ha="center")
    line(ax, 34, 1006, 480, INK, 1)
    smallest = study["scenarios"]["within_1000m_and_full_rows"]["permits_retained"]
    a, b = (next(r for r in study["scenarios"][k]["top10"] if r["station_complex_id"] == "447")
            for k in ("all_matched", "within_1000m_and_full_rows"))
    ax.add_patch(Rectangle((34, 549), 972, 94, facecolor="#fff3cf", lw=0))
    text(ax, 49, 571, f"STRICTEST FILTER: {base-smallest:,} permits excluded", 13, INK, "bold")
    text(ax, 49, 598, f"Flushing–Main St: {a['permits']:,} → {b['permits']:,} permits; "
         f"proxy {a['total_proxy']/1e6:.1f} M → {b['total_proxy']/1e6:.1f} M.", 11, INK)
    text(ax, 49, 623, "Rank 3 under all six rules; unchanged rank does not mean unchanged demand.", 10, RUST)
    footer(ax, 1040, 658, "COVERAGE IS A MODELING CHOICE",
           "The ≥60-row rule counts reported month rows, not proof of complete service or restaurant visits.")
    return fig

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=ROOT / "images")
    ap.add_argument("--png", action="store_true", help="Also render PNG previews.")
    args = ap.parse_args()
    study = json.loads((ROOT / "repro/sensitivity-dec29.json").read_text())
    assert study["source_receipt_verified"] is True
    args.out.mkdir(parents=True, exist_ok=True)
    for name, fig in [("turnstile-ledger-dec29", score_ledger(study)),
                      ("turnstile-sensitivity-dec29", stress_ledger(study))]:
        fig.savefig(args.out / (name + ".svg"), format="svg", facecolor=PAPER,
                    metadata={"Date": None, "Title": name, "Creator": "NYC accessibility aggregate review"})
        if args.png:
            fig.savefig(args.out / (name + ".png"), dpi=150, facecolor=PAPER)
        plt.close(fig)


if __name__ == "__main__":
    main()
