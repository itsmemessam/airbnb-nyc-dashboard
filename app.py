"""Streamlit dashboard. Run: streamlit run app.py"""
import matplotlib.pyplot as plt
import streamlit as st

import charts
import filters

st.set_page_config(page_title="NYC Airbnb Dashboard", layout="wide")


@st.cache_data
def get_data():
    return filters.load_data()


def show(column, fig):
    with column:
        st.pyplot(fig)
    plt.close(fig)


df = get_data()
dates, nums, cats = filters.column_types(df)
name = charts.label

st.title("NYC Airbnb Listings Dashboard")
st.write("Explore prices, room types, boroughs and review activity of Airbnb listings "
         "in New York City. Use the sidebar to filter every chart at once.")

# ---------- filters (a new "run" number gives fresh widgets, which resets them) ----------
st.session_state.setdefault("run", 0)
run = st.session_state.run


def reset():
    st.session_state.run += 1


sb = st.sidebar
sb.header("Filters")
sb.button("Reset all filters", on_click=reset)

text = sb.text_input("Search text (listing, host, area)", key=f"text{run}")

date_col, date_range = (dates[0] if dates else None), None
if date_col:
    low, high = df[date_col].min().date(), df[date_col].max().date()
    picked = sb.date_input(f"{name(date_col)} range", (low, high), low, high, key=f"date{run}")
    if len(picked) == 2 and tuple(picked) != (low, high):
        date_range = picked

selections = {}
category_col = sb.selectbox("Category column", cats, key=f"catcol{run}")
selections[category_col] = sb.multiselect(
    f"Choose {name(category_col)}", sorted(df[category_col].unique()), key=f"cat{run}_{category_col}")

others = [c for c in cats if c != category_col]
if others:
    multi_col = others[0]
    selections[multi_col] = sb.multiselect(
        f"Multi-select: {name(multi_col)}", sorted(df[multi_col].unique()), key=f"multi{run}_{multi_col}")

range_col = sb.selectbox("Range column", nums, format_func=name, key=f"numcol{run}")
lo, hi = float(df[range_col].min()), float(df[range_col].max())
num_range = sb.slider(f"{name(range_col)} range", lo, hi, (lo, hi), key=f"num{run}_{range_col}")

sb.header("Chart settings")
main_num = sb.selectbox("Main number", nums, format_func=name, key=f"main{run}")
second_num = sb.selectbox("Compare with", nums, index=min(1, len(nums) - 1),
                          format_func=name, key=f"second{run}")
group = sb.selectbox("Group by", cats, format_func=name, key=f"group{run}")

data = filters.apply_filters(df, date_col, date_range, selections, range_col, num_range, text)

if data.empty:
    st.warning("No records match these filters. Widen a filter or press Reset all filters.")
    st.stop()

# ---------- KPI cards ----------
kpi = st.columns(4)
kpi[0].metric("Total records", f"{len(data):,}")
kpi[1].metric(f"Average {name(main_num)}", f"{data[main_num].mean():,.1f}")
kpi[2].metric(f"Highest {name(main_num)}", f"{data[main_num].max():,.0f}")
kpi[3].metric(f"Lowest {name(main_num)}", f"{data[main_num].min():,.0f}")

# ---------- charts ----------
st.header("Categories")
a, b = st.columns(2)
show(a, charts.pie_chart(data, group))
show(b, charts.count_plot(data, group))
a, b = st.columns(2)
show(a, charts.bar_chart(data, group, main_num))

st.header("Distributions")
a, b = st.columns(2)
show(a, charts.histogram(data, main_num))
show(b, charts.box_plot(data, group, main_num))
a, b = st.columns(2)
show(a, charts.violin_plot(data, group, main_num))

st.header("Trends over time")
if date_col and data[date_col].notna().any():
    a, b = st.columns(2)
    show(a, charts.line_chart(data, date_col, main_num))
    show(b, charts.area_chart(data, date_col))
else:
    st.info("No dates available for the current selection.")

st.header("Relationships")
a, b = st.columns(2)
show(a, charts.scatter_plot(data, main_num, second_num, group))
show(b, charts.heatmap(data, nums))

with st.expander("View filtered data"):
    st.dataframe(data.head(500))
