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
INK = "#17292e"
MUTED = "#526467"
PAPER = "#f6f2e9"
RULE = "#bdc6bc"
TEAL = "#1a6661"
RUST = "#984c2a"
LIGHT = "#dce5d9"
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
    ax.add_patch(Rectangle((0, 0), width, 12, color=TEAL, lw=0))
    text(ax, 34, 39, "NEW YORK / TRANSIT & TABLE", 10, TEAL, "bold")
    text(ax, width - 34, 39, number + "  /  29 DEC 2026", 9, MUTED, ha="right")
    text(ax, 34, 85, title, 23, INK, "bold", fontfamily="DejaVu Serif")
    text(ax, 34, 120, deck, 12, MUTED)
    line(ax, 34, width - 34, 147, TEAL, 1.4)


def footer(ax, width, y, title, body):
    line(ax, 34, width - 34, y, TEAL, 1.4)
    text(ax, 34, y + 29, title, 11, RUST, "bold")
    text(ax, 34, y + 53, body, 10, MUTED)


def score_ledger(study):
    fig, ax = paper(10.4, 8.1)
    header(ax, 1040, "01", "Where subway access meets food permits",
           "A receipt-verified historical proxy, ranked across station complexes.")
    rows = study["scenarios"]["all_matched"]["top10"]
    assert len(rows) == 10 and {r["station_complex_id"] for r in rows} == set(STATIONS)
    xbar, max_width = 430, 355
    maximum = max(r["total_proxy"] for r in rows)
    text(ax, 34, 181, "RANK  /  STATION COMPLEX", 10, MUTED, "bold")
    text(ax, xbar, 181, "SUMMED PROXY / MILLIONS", 10, MUTED, "bold")
    text(ax, 1006, 181, "PERMITS", 10, MUTED, "bold", ha="right")
    for i, row in enumerate(rows):
        y = 221 + i * 45
        if i == 2:
            ax.add_patch(Rectangle((23, y - 22), 994, 44, color=LIGHT, lw=0))
        color = TEAL if i < 3 else "#76908b"
        text(ax, 35, y, f"{i+1:02d}", 11, TEAL, "bold")
        text(ax, 77, y, STATIONS[row["station_complex_id"]], 11, INK,
             "bold" if i < 3 else "normal")
        width = row["total_proxy"] / maximum * max_width
        ax.add_patch(Rectangle((xbar, y - 8), width, 16, color=color, lw=0))
        text(ax, xbar + width + 12, y, f'{row["total_proxy"]/1e6:.1f} M',
             11, INK, "bold" if i < 3 else "normal")
        text(ax, 1006, y, f'{row["permits"]:,}', 12, INK,
             "bold" if i < 3 else "normal", ha="right")
        line(ax, 34, 1006, y + 22)
    text(ax, 35, 690, "26,624 permits linked to 424 candidate station groups; 420 with matches.", 11, INK)
    text(ax, 35, 719, "Proxy = station entries ÷ (straight-line metres + 50), summed per complex.", 10, MUTED)
    footer(ax, 1040, 747, "NOT LIVE DEMAND OR RESTAURANT WAIT TIMES",
           "MTA reported entries, Jan 2020–Dec 2024; NYC inspection permits. Six-scenario audit.")
    return fig


def stress_ledger(study):
    fig, ax = paper(10.4, 6.9)
    header(ax, 1040, "02", "The ranking held; coverage changed.",
           "Same nearest assignments; only the inclusion filters change.")
    base = study["scenarios"]["all_matched"]["permits_retained"]
    xbar, totalw = 350, 360
    text(ax, 35, 180, "INCLUSION RULE", 10, MUTED, "bold")
    text(ax, xbar, 180, "PERMITS RETAINED", 10, MUTED, "bold")
    text(ax, 1006, 180, "TOP 10 IN COMMON", 10, MUTED, "bold", ha="right")
    for i, (key, label) in enumerate(SCENARIOS):
        row = study["scenarios"][key]
        y = 222 + i * 45
        color = TEAL if key == "all_matched" else RUST if key == "within_1000m_and_full_rows" else "#76908b"
        text(ax, 35, y, label, 12, INK, "bold" if i in (0, 5) else "normal")
        ax.add_patch(Rectangle((xbar, y - 10), totalw, 20, color=LIGHT, lw=0))
        ax.add_patch(Rectangle((xbar, y - 10), row["permits_retained"] / base * totalw,
                               20, color=color, lw=0))
        text(ax, xbar + totalw + 12, y, f'{row["permits_retained"]:,}', 12, INK, "bold")
        # Station-like marker is an original graphic, not an MTA route mark.
        ax.add_patch(Circle((898, y), 9, facecolor=TEAL, edgecolor="none"))
        text(ax, 1006, y, f'{row["top10_overlap_with_all_matched"]}/10', 12, INK, "bold", ha="right")
        line(ax, 34, 1006, y + 22)
    ax.add_patch(Rectangle((34, 500), 972, 96, facecolor="#e8dfc9", lw=0))
    smallest = study["scenarios"]["within_1000m_and_full_rows"]["permits_retained"]
    a, b = (next(r for r in study["scenarios"][k]["top10"] if r["station_complex_id"] == "447")
            for k in ("all_matched", "within_1000m_and_full_rows"))
    text(ax, 50, 526, f"{base-smallest:,} permits excluded in the strictest scenario", 14, INK, "bold")
    text(ax, 50, 554, f"Flushing–Main St: {a['permits']:,} → {b['permits']:,} permits; "
         f"proxy {a['total_proxy']/1e6:.1f} M → {b['total_proxy']/1e6:.1f} M.", 11, INK)
    text(ax, 50, 578, "It retained rank 3 in every documented scenario; not evidence of unchanged demand.", 10, RUST)
    footer(ax, 1040, 622, "COVERAGE IS A MODELING CHOICE",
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
