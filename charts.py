"""One function per chart. Each returns a Matplotlib figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

PALETTE = ["#3B4CCA", "#E4572E", "#17A398", "#F3A712", "#8E5572", "#5B8E7D", "#7A7A7A"]
sns.set_theme(style="whitegrid", palette=PALETTE, font_scale=1.0)


def label(col):
    return col.replace("_", " ").title()


def _fig(title, xlabel="", ylabel=""):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    return fig, ax


def _top(df, cat, n=6):
    keep = df[cat].value_counts().index[:n]
    return df[cat].where(df[cat].isin(keep), "Other")


def pie(df, cat):
    counts = _top(df, cat).value_counts()
    fig, ax = _fig(f"Share of tracks by {label(cat)}")
    wedges, *_ = ax.pie(counts, autopct="%1.1f%%", colors=PALETTE)
    ax.legend(wedges, counts.index, title=label(cat), bbox_to_anchor=(1, 0.8))
    return fig


def histogram(df, num):
    fig, ax = _fig(f"Distribution of {label(num)}", label(num), "Tracks")
    sns.histplot(df, x=num, bins=30, ax=ax)
    return fig


def line(df, date, num):
    fig, ax = _fig(f"Average {label(num)} by release year", "Release year", label(num))
    df.groupby(df[date].dt.year)[num].mean().plot(ax=ax, marker="o", ms=3)
    return fig


def bar(df, cat, num):
    data = df.groupby(cat)[num].mean().nlargest(10)
    fig, ax = _fig(f"Average {label(num)} by {label(cat)} (top 10)", label(num), label(cat))
    sns.barplot(x=data.values, y=data.index, color=PALETTE[0], ax=ax)
    return fig


def scatter(df, x, y, cat):
    data = df.sample(min(len(df), 3000), random_state=1)
    fig, ax = _fig(f"{label(y)} vs {label(x)} (up to 3,000 tracks)", label(x), label(y))
    sns.scatterplot(x=data[x], y=data[y], hue=_top(data, cat), s=12, alpha=0.6, ax=ax)
    ax.legend(title=label(cat), bbox_to_anchor=(1, 1))
    return fig


def _by_category(kind, df, cat, num, name):
    fig, ax = _fig(f"{name} of {label(num)} by {label(cat)}", label(cat), label(num))
    kind(x=_top(df, cat), y=df[num], color=PALETTE[2], ax=ax)
    ax.tick_params(axis="x", rotation=30)
    return fig


def box(df, cat, num):
    return _by_category(sns.boxplot, df, cat, num, "Spread")


def violin(df, cat, num):
    return _by_category(sns.violinplot, df, cat, num, "Density")


def heatmap(df, nums):
    fig, ax = plt.subplots(figsize=(10, 7))
    sns.heatmap(df[nums].corr(), annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1,
                annot_kws={"size": 7}, ax=ax, cbar_kws={"label": "Correlation"})
    ax.set(title="Correlation between numerical features", xlabel="Feature", ylabel="Feature")
    return fig


def area(df, date, cat):
    table = df.groupby([df[date].dt.year, _top(df, cat)]).size().unstack(fill_value=0).cumsum()
    fig, ax = _fig("Cumulative tracks over time", "Release year", "Tracks")
    ax.stackplot(table.index, np.transpose(table.values), labels=table.columns, colors=PALETTE)
    ax.legend(title=label(cat), loc="upper left")
    return fig


def count(df, cat):
    order = df[cat].value_counts().index[:12]
    fig, ax = _fig(f"Number of tracks per {label(cat)}", "Tracks", label(cat))
    sns.countplot(df, y=cat, order=order, color=PALETTE[1], ax=ax)
    return fig
