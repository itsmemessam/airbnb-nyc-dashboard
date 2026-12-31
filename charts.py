"""Chart functions. Each takes the filtered data and returns a Matplotlib figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

COLOR = "#0F766E"
PALETTE = ["#0F766E", "#F59E0B", "#3B82F6", "#E11D48", "#8B5CF6", "#64748B"]
sns.set_theme(style="whitegrid", palette=PALETTE, font_scale=1.05)


def label(col):
    return col.replace("_", " ").title()


def _new(title, xlabel="", ylabel=""):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.set_title(title, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    return fig, ax


def _done(fig):
    fig.tight_layout()
    return fig


def _top(df, cat, n=6):
    order = df[cat].value_counts().head(n).index.tolist()
    return df[df[cat].isin(order)], order


def pie_chart(df, cat):
    counts = df[cat].value_counts()
    if len(counts) > 6:
        other = counts.iloc[5:].sum()
        counts = counts.head(5)
        counts["Other"] = other
    fig, ax = _new(f"Share of {label(cat)}")
    wedges, _ = ax.pie(counts, colors=PALETTE, startangle=90)
    names = [f"{k} ({v / counts.sum():.1%})" for k, v in counts.items()]
    ax.legend(wedges, names, title=label(cat), loc="center left", bbox_to_anchor=(0.95, 0.5))
    return _done(fig)


def histogram(df, num):
    fig, ax = _new(f"Distribution of {label(num)}", label(num), "Number of records")
    ax.hist(df[num], bins=30, color=COLOR, edgecolor="white")
    return _done(fig)


def _monthly(df, date):
    return df.dropna(subset=[date]).groupby(df[date].dt.to_period("M").dt.to_timestamp())


def line_chart(df, date, num):
    data = _monthly(df, date)[num].mean()
    fig, ax = _new(f"Average {label(num)} by {label(date)} month", label(date), f"Average {label(num)}")
    ax.plot(data.index, data.values, color=COLOR, marker="o", markersize=3)
    fig.autofmt_xdate()
    return _done(fig)


def area_chart(df, date):
    data = _monthly(df, date).size().cumsum()
    fig, ax = _new(f"Cumulative records by {label(date)}", label(date), "Total records")
    ax.fill_between(data.index, data.values, color=COLOR, alpha=0.4)
    ax.plot(data.index, data.values, color=COLOR)
    fig.autofmt_xdate()
    return _done(fig)


def bar_chart(df, cat, num):
    data = df.groupby(cat)[num].mean().sort_values(ascending=False).head(10)
    fig, ax = _new(f"Average {label(num)} by {label(cat)}", f"Average {label(num)}", label(cat))
    sns.barplot(x=data.values, y=data.index, color=COLOR, ax=ax)
    return _done(fig)


def count_plot(df, cat):
    data, order = _top(df, cat, 10)
    fig, ax = _new(f"Record count by {label(cat)}", "Number of records", label(cat))
    sns.countplot(data=data, y=cat, order=order, color=COLOR, ax=ax)
    return _done(fig)


def scatter_plot(df, x, y, cat):
    data, order = _top(df, cat, 5)
    data = data.sample(min(len(data), 3000), random_state=42)
    fig, ax = _new(f"{label(y)} vs {label(x)}", label(x), label(y))
    sns.scatterplot(data=data, x=x, y=y, hue=cat, hue_order=order, s=14, alpha=0.6, ax=ax)
    ax.legend(title=label(cat), fontsize=8)
    return _done(fig)


def box_plot(df, cat, num):
    data, order = _top(df, cat)
    fig, ax = _new(f"{label(num)} spread by {label(cat)}", label(cat), label(num))
    sns.boxplot(data=data, x=cat, y=num, order=order, color=COLOR, ax=ax)
    ax.tick_params(axis="x", rotation=25)
    return _done(fig)


def violin_plot(df, cat, num):
    data, order = _top(df, cat)
    fig, ax = _new(f"{label(num)} density by {label(cat)}", label(cat), label(num))
    sns.violinplot(data=data, x=cat, y=num, order=order, color=COLOR, cut=0, ax=ax)
    ax.tick_params(axis="x", rotation=25)
    return _done(fig)


def heatmap(df, nums):
    cols = nums[:10]
    fig, ax = plt.subplots(figsize=(10, 6.5))
    sns.heatmap(df[cols].corr(), annot=True, fmt=".2f", cmap="BrBG", vmin=-1, vmax=1,
                xticklabels=[label(c) for c in cols], yticklabels=[label(c) for c in cols],
                cbar_kws={"label": "Correlation"}, ax=ax)
    ax.set_title("Correlation between numeric columns", fontweight="bold")
    ax.set_xlabel("Column")
    ax.set_ylabel("Column")
    return _done(fig)
