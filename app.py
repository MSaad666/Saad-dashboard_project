import glob

import matplotlib.pyplot as plt
import streamlit as st

import charts
import filters

st.set_page_config(page_title="Spotify Songs Dashboard", layout="wide")


@st.cache_data
def get_data():
    return filters.clean_data(filters.load_data(sorted(glob.glob("data/*.csv"))[0]))


def pick(options, preferred):
    return options.index(preferred) if preferred in options else 0


df = get_data()
nums, cats, dates = filters.column_types(df)

st.title("Spotify Songs Dashboard")
st.write("What makes tracks differ across genres and release years? Filter on the left; every chart updates.")

# Changing the key suffix recreates the widgets with their defaults
st.session_state.setdefault("v", 0)
v = st.session_state.v
with st.sidebar:
    st.header("Filters")
    if st.button("Reset filters", width="stretch"):
        st.session_state.v += 1
        st.rerun()
    date_col, date_range = None, None
    if dates:
        date_col = dates[0]
        low, high = df[date_col].min().date(), df[date_col].max().date()
        date_range = st.date_input("Release date range", (low, high), low, high, key=f"d{v}")
    main_cat = cats[pick(cats, "playlist_genre")]
    chosen = st.multiselect(charts.label(main_cat), sorted(df[main_cat].unique()), key=f"c{v}")
    others = [c for c in cats if c != main_cat]
    other = st.selectbox("Second filter column", others, pick(others, "playlist_subgenre"), key=f"o{v}")
    other_values = st.multiselect("Values", sorted(df[other].unique()), key=f"m{v}{other}")
    range_col = st.selectbox("Numeric column", nums, pick(nums, "track_popularity"), key=f"n{v}")
    lo, hi = float(df[range_col].min()), float(df[range_col].max())
    span = st.slider("Value range", lo, hi, (lo, hi), key=f"r{v}{range_col}")
    search = st.text_input("Search by keyword", key=f"s{v}")

view = filters.apply_filters(df, date_col, date_range,
                             [(main_cat, chosen), (other, other_values)],
                             {range_col: span}, search)
if view.empty:
    st.warning("No tracks match. Widen a filter or press Reset filters.")
    st.stop()

kpi_nums = [c for c in ["track_popularity", "danceability", "duration_min"] if c in nums] or nums[:3]
boxes = st.columns(len(kpi_nums) + 3)
boxes[0].metric("Tracks", f"{len(view):,}")
for box, col in zip(boxes[1:], kpi_nums):
    box.metric(f"Average {charts.label(col)}", f"{view[col].mean():.2f}")
boxes[-2].metric(f"Highest {charts.label(kpi_nums[0])}", f"{view[kpi_nums[0]].max():g}")
boxes[-1].metric(f"Lowest {charts.label(kpi_nums[0])}", f"{view[kpi_nums[0]].min():g}")

a, b, c = st.columns(3)
x = a.selectbox("Main measure", nums, pick(nums, "track_popularity"))
y = b.selectbox("Compare with", nums, pick(nums, "energy"))
cat = c.selectbox("Group by", cats, pick(cats, "playlist_genre"))


def show(slot, fig):
    slot.pyplot(fig, width="stretch")
    plt.close(fig)


def pair(first, second):
    left, right = st.columns(2)
    show(left, first)
    show(right, second)


st.header("Composition")
pair(charts.pie(view, cat), charts.count(view, cat))
st.header("Distribution")
pair(charts.histogram(view, x), charts.box(view, cat, x))
pair(charts.violin(view, cat, y), charts.bar(view, cat, x))
if dates:
    st.header("Over time")
    pair(charts.line(view, date_col, x), charts.area(view, date_col, cat))
st.header("Relationships")
show(st, charts.scatter(view, y, x, cat))
show(st, charts.heatmap(view, nums))
with st.expander("View filtered data"):
    st.dataframe(view.head(500))
