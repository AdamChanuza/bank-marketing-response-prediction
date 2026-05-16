from __future__ import annotations

from csv import DictReader
from html import escape
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "outputs"
FIGURES = ROOT / "reports" / "figures"

WIDTH = 1000
HEIGHT = 620
COLORS = {
    "blue": "#2f6f9f",
    "green": "#6f8f3d",
    "orange": "#c47f2f",
    "dark": "#333333",
    "grid": "#d9dee4",
    "text": "#1f2933",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as file:
        return list(DictReader(file))


def number(value: str) -> float:
    return float(value)


def pct_label(value: float) -> str:
    return f"{value * 100:.0f}%"


def svg_document(title: str, body: list[str], width: int = WIDTH, height: int = HEIGHT) -> str:
    style = """
    <style>
      text { font-family: Arial, Helvetica, sans-serif; fill: #1f2933; }
      .title { font-size: 28px; font-weight: 700; }
      .label { font-size: 15px; }
      .small { font-size: 13px; fill: #52606d; }
      .legend { font-size: 14px; }
      .axis { stroke: #333333; stroke-width: 1.2; }
      .grid { stroke: #d9dee4; stroke-width: 1; }
    </style>
    """.strip()
    return "\n".join(
        [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
            '<rect width="100%" height="100%" fill="#ffffff"/>',
            style,
            f'<text x="56" y="52" class="title">{escape(title)}</text>',
            *body,
            "</svg>",
            "",
        ]
    )


def write_svg(filename: str, title: str, body: list[str], height: int = HEIGHT) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    (FIGURES / filename).write_text(svg_document(title, body, height=height), encoding="utf-8")


def add_grid(body: list[str], x: float, y: float, width: float, height: float, ticks: int = 5) -> None:
    for idx in range(ticks + 1):
        tick_x = x + width * idx / ticks
        tick_y = y + height * idx / ticks
        body.append(f'<line x1="{tick_x:.1f}" y1="{y:.1f}" x2="{tick_x:.1f}" y2="{y + height:.1f}" class="grid"/>')
        body.append(f'<line x1="{x:.1f}" y1="{tick_y:.1f}" x2="{x + width:.1f}" y2="{tick_y:.1f}" class="grid"/>')


def plot_model_comparison() -> None:
    rows = read_csv(OUTPUTS / "model_comparison_results.csv")
    rows.sort(key=lambda row: number(row["f1"]))

    left = 235
    top = 95
    plot_width = 680
    row_gap = 74
    bar_height = 22
    body: list[str] = []

    add_grid(body, left, top - 18, plot_width, row_gap * len(rows), ticks=5)
    body.append(f'<line x1="{left}" y1="{top - 18}" x2="{left}" y2="{top + row_gap * len(rows)}" class="axis"/>')
    body.append(f'<line x1="{left}" y1="{top + row_gap * len(rows)}" x2="{left + plot_width}" y2="{top + row_gap * len(rows)}" class="axis"/>')

    for idx, row in enumerate(rows):
        y = top + idx * row_gap
        model = row["model"]
        f1 = number(row["f1"])
        roc_auc = number(row["roc_auc"])
        body.append(f'<text x="56" y="{y + 17}" class="label">{escape(model)}</text>')
        body.append(f'<rect x="{left}" y="{y}" width="{plot_width * f1:.1f}" height="{bar_height}" fill="{COLORS["blue"]}"/>')
        body.append(f'<rect x="{left}" y="{y + 29}" width="{plot_width * roc_auc:.1f}" height="{bar_height}" fill="{COLORS["orange"]}"/>')
        body.append(f'<text x="{left + plot_width * f1 + 8:.1f}" y="{y + 16}" class="small">{f1:.3f}</text>')
        body.append(f'<text x="{left + plot_width * roc_auc + 8:.1f}" y="{y + 45}" class="small">{roc_auc:.3f}</text>')

    body.extend(
        [
            f'<rect x="720" y="76" width="16" height="16" fill="{COLORS["blue"]}"/>',
            '<text x="744" y="89" class="legend">F1-score</text>',
            f'<rect x="820" y="76" width="16" height="16" fill="{COLORS["orange"]}"/>',
            '<text x="844" y="89" class="legend">ROC-AUC</text>',
        ]
    )
    write_svg("model_comparison_metrics.svg", "Model comparison: F1-score and ROC-AUC", body)


def line_chart(
    title: str,
    filename: str,
    series: dict[str, list[tuple[float, float]]],
    x_label: str,
    y_label: str,
    y_max: float,
    x_tick_formatter,
    y_tick_formatter,
    best_x: float | None = None,
    best_label: str | None = None,
) -> None:
    left = 96
    top = 95
    plot_width = 790
    plot_height = 410
    all_x = [point[0] for points in series.values() for point in points]
    x_min = min(all_x)
    x_max = max(all_x)

    def sx(value: float) -> float:
        return left + (value - x_min) / (x_max - x_min) * plot_width

    def sy(value: float) -> float:
        return top + plot_height - value / y_max * plot_height

    body: list[str] = []
    add_grid(body, left, top, plot_width, plot_height, ticks=5)
    body.append(f'<line x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_height}" class="axis"/>')
    body.append(f'<line x1="{left}" y1="{top + plot_height}" x2="{left + plot_width}" y2="{top + plot_height}" class="axis"/>')

    for idx in range(6):
        x_value = x_min + (x_max - x_min) * idx / 5
        y_value = y_max * idx / 5
        body.append(f'<text x="{sx(x_value) - 18:.1f}" y="{top + plot_height + 30}" class="small">{escape(x_tick_formatter(x_value))}</text>')
        body.append(f'<text x="48" y="{sy(y_value) + 5:.1f}" class="small">{escape(y_tick_formatter(y_value))}</text>')

    palette = [COLORS["blue"], COLORS["green"], COLORS["orange"], "#7f5f9f"]
    for idx, (name, points) in enumerate(series.items()):
        color = palette[idx % len(palette)]
        path_points = " ".join(f'{sx(x):.1f},{sy(y):.1f}' for x, y in points)
        body.append(f'<polyline points="{path_points}" fill="none" stroke="{color}" stroke-width="3"/>')
        for x, y in points:
            body.append(f'<circle cx="{sx(x):.1f}" cy="{sy(y):.1f}" r="4.5" fill="{color}"/>')
        legend_y = 82 + idx * 24
        body.append(f'<line x1="715" y1="{legend_y}" x2="743" y2="{legend_y}" stroke="{color}" stroke-width="3"/>')
        body.append(f'<text x="752" y="{legend_y + 5}" class="legend">{escape(name)}</text>')

    if best_x is not None:
        x = sx(best_x)
        body.append(f'<line x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top + plot_height}" stroke="{COLORS["dark"]}" stroke-width="1.5" stroke-dasharray="7 6"/>')
        if best_label:
            body.append(f'<text x="{x + 12:.1f}" y="{top + 28}" class="small">{escape(best_label)}</text>')

    body.append(f'<text x="{left + plot_width / 2 - 60:.1f}" y="580" class="label">{escape(x_label)}</text>')
    body.append(f'<text x="18" y="{top + plot_height / 2 + 50:.1f}" class="label" transform="rotate(-90 18 {top + plot_height / 2 + 50:.1f})">{escape(y_label)}</text>')
    write_svg(filename, title, body)


def plot_threshold_tradeoff() -> None:
    rows = [
        row
        for row in read_csv(OUTPUTS / "threshold_analysis_results.csv")
        if row["model"] == "Random Forest"
    ]
    series = {
        "Precision": [(number(row["threshold"]), number(row["precision"])) for row in rows],
        "Recall": [(number(row["threshold"]), number(row["recall"])) for row in rows],
        "F1-score": [(number(row["threshold"]), number(row["f1"])) for row in rows],
    }
    best = max(rows, key=lambda row: number(row["f1"]))
    line_chart(
        "Random Forest threshold trade-off",
        "random_forest_threshold_tradeoff.svg",
        series,
        "Decision threshold",
        "Score",
        1.0,
        lambda value: f"{value:.2f}",
        lambda value: f"{value:.1f}",
        best_x=number(best["threshold"]),
        best_label=f"Best F1 at {number(best['threshold']):.2f}",
    )


def plot_campaign_targeting() -> None:
    rows = read_csv(OUTPUTS / "campaign_targeting_results.csv")
    series: dict[str, list[tuple[float, float]]] = {}
    for row in rows:
        segment = number(row["top_segment"].replace("Top ", "").replace("%", ""))
        series.setdefault(row["model"], []).append((segment, number(row["lift_vs_baseline"])))
    for points in series.values():
        points.sort()
    max_lift = max(y for points in series.values() for _, y in points)
    line_chart(
        "Campaign targeting lift by contact volume",
        "campaign_targeting_lift.svg",
        series,
        "Top clients targeted",
        "Lift vs baseline",
        max_lift * 1.08,
        lambda value: f"{value:.0f}%",
        lambda value: f"{value:.1f}x",
    )


def plot_permutation_importance() -> None:
    rows = read_csv(OUTPUTS / "random_forest_permutation_importance.csv")[:12]
    rows.sort(key=lambda row: number(row["importance_mean"]))

    left = 260
    top = 92
    plot_width = 625
    row_gap = 40
    max_value = max(number(row["importance_mean"]) for row in rows)
    body: list[str] = []

    add_grid(body, left, top - 12, plot_width, row_gap * len(rows), ticks=5)
    body.append(f'<line x1="{left}" y1="{top - 12}" x2="{left}" y2="{top + row_gap * len(rows)}" class="axis"/>')
    body.append(f'<line x1="{left}" y1="{top + row_gap * len(rows)}" x2="{left + plot_width}" y2="{top + row_gap * len(rows)}" class="axis"/>')

    for idx, row in enumerate(rows):
        y = top + idx * row_gap
        value = number(row["importance_mean"])
        std = number(row["importance_std"])
        bar_width = value / max_value * plot_width
        err_x = left + (value + std) / max_value * plot_width
        body.append(f'<text x="56" y="{y + 17}" class="label">{escape(row["feature"])}</text>')
        body.append(f'<rect x="{left}" y="{y}" width="{bar_width:.1f}" height="22" fill="{COLORS["blue"]}"/>')
        body.append(f'<line x1="{err_x:.1f}" y1="{y - 3}" x2="{err_x:.1f}" y2="{y + 25}" stroke="{COLORS["dark"]}" stroke-width="1.4"/>')
        body.append(f'<text x="{left + bar_width + 8:.1f}" y="{y + 17}" class="small">{value:.4f}</text>')

    write_svg(
        "random_forest_permutation_importance.svg",
        "Random Forest permutation importance",
        body,
        height=650,
    )


def main() -> None:
    plot_model_comparison()
    plot_threshold_tradeoff()
    plot_campaign_targeting()
    plot_permutation_importance()
    print(f"Saved report figures to {FIGURES}")


if __name__ == "__main__":
    main()
