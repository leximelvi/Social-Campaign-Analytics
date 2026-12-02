"""Helper functions shared by all the notebooks."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

PLAYERS = ["Player 1", "Player 2", "Player 3", "Player 4", "Player 5", "Multi Player"]
PLACEHOLDERS = ["-", "Unknown", "unknown", ""]


# ------------------------------------------------------------------ cleaning
def find_player(text, players=PLAYERS, default=None):
    """Return the player named anywhere in a free-text field (case-insensitive)."""
    text_lower = str(text).lower()
    for name in players:
        if name.lower() in text_lower:
            return name
    return default


def to_number(series: pd.Series) -> pd.Series:
    """Convert a column to numbers; placeholders like '-' become missing (NaN)."""
    return pd.to_numeric(series.replace(PLACEHOLDERS, np.nan), errors="coerce")


def standardize_demographics(df: pd.DataFrame) -> pd.DataFrame:
    """Make Age/Gender consistent: one label ('Unknown') for every placeholder."""
    out = df.copy()
    for col in ["Age", "Gender"]:
        out[col] = out[col].astype(str).str.strip()
        out[col] = out[col].replace({"-": "Unknown", "unknown": "Unknown", "nan": "Unknown"})
        if col == "Gender":
            out[col] = out[col].str.title()
    return out


def known_demographics(df: pd.DataFrame) -> pd.DataFrame:
    """Rows where both age and gender are known."""
    return df[(df["Age"] != "Unknown") & (df["Gender"] != "Unknown")]


# ------------------------------------------------------------------ metrics
def rate(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """A rate calculated from totals (sum ÷ sum), safe when the denominator is 0."""
    return numerator / denominator.replace(0, np.nan)


def scale_to_best(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Divide each column by its best (highest) value, so 1 = best and 0.8 = 80% of the best.

    This lets metrics with different units share one radar chart without
    exaggerating small differences (min-max scaling would turn 29% vs 30% into 0 vs 1).
    """
    out = df.copy()
    for c in cols:
        best = out[c].max()
        out[c] = out[c] / best if best else 0
    return out


# ------------------------------------------------------------------ charts
def pie_with_legend(ax, values: pd.Series, labels, title, min_label=0.025):
    """Pie chart with percentages on slices of at least `min_label`; a legend names every slice."""
    share = values / values.sum()
    wedges, _, _ = ax.pie(values, startangle=140, wedgeprops={"edgecolor": "white"},
                          autopct=lambda p: f"{p:.1f}%" if p >= min_label * 100 else "",
                          textprops={"fontsize": 9}, colors=plt.get_cmap("tab20").colors[:len(values)])
    ax.legend(wedges, [f"{l} ({s:.1%})" for l, s in zip(labels, share)], fontsize=8,
              loc="center left", bbox_to_anchor=(1.02, 0.5), title="Age, Gender")
    ax.set_title(title, fontsize=14)

def label_bars(ax, bars, fmt="{:,.0f}", inside=False, color="black", horizontal=False, fontsize=9):
    """Write each bar's value on or next to it."""
    for bar in bars:
        v = bar.get_width() if horizontal else bar.get_height()
        if horizontal:
            x = v * 0.97 if inside else v
            ax.text(x, bar.get_y() + bar.get_height() / 2, " " + fmt.format(v),
                    va="center", ha="right" if inside else "left", fontsize=fontsize,
                    color=color, fontweight="bold")
        else:
            ax.text(bar.get_x() + bar.get_width() / 2, v, fmt.format(v),
                    ha="center", va="bottom", fontsize=fontsize, color=color)


def radar(ax, values, labels, color, title):
    """Draw one radar (spider) chart on a polar axis. Values should be 0–1."""
    vals = list(values) + [values[0]]
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]
    ax.plot(angles, vals, color=color, linewidth=2)
    ax.fill(angles, vals, color=color, alpha=0.25)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_yticks([0, 0.5, 1])
    ax.set_yticklabels(["0", "0.5", "1"], fontsize=7)
    ax.set_ylim(0, 1)
    ax.set_rlabel_position(105)
    ax.set_title(title, fontsize=11, pad=16)


def radar_grid(scaled: pd.DataFrame, name_col: str, metrics: list[str], labels: list[str],
               cmap: str, suptitle: str):
    """One radar chart per row of `scaled`, side by side."""
    n = len(scaled)
    fig, axes = plt.subplots(1, n, figsize=(3.6 * n, 4), subplot_kw=dict(polar=True))
    axes = np.atleast_1d(axes)
    colors = plt.get_cmap(cmap, n)
    for i, (ax, (_, row)) in enumerate(zip(axes, scaled.iterrows())):
        radar(ax, row[metrics].astype(float).tolist(), labels, colors(i), row[name_col])
    fig.suptitle(suptitle, fontweight="bold", y=1.02)
    plt.tight_layout()
    return fig
