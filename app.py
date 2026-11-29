
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(
    page_title="Food Delivery Analytics",
    page_icon="🍔",
    layout="wide"
)

@st.cache_data
def load_data():
    df = pd.read_csv("food_delivery_dataset.csv")
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    df["Order_Amount"] = pd.to_numeric(df["Order_Amount"], errors="coerce")
    df["Delivery_Time"] = pd.to_numeric(df["Delivery_Time"], errors="coerce")
    df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
    df["Order_Hour"] = pd.to_datetime(
        df["Order_Time"], format="%H:%M:%S", errors="coerce"
    ).dt.hour
    return df

df = load_data()

st.title("🍔 Food Delivery & Restaurant Analytics")
st.markdown("### Business Performance Dashboard")
st.caption("Interactive analysis of food orders, restaurants, revenue and delivery performance.")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

cities = st.sidebar.multiselect(
    "Select City",
    sorted(df["City"].dropna().unique()),
    default=sorted(df["City"].dropna().unique())
)

restaurants = st.sidebar.multiselect(
    "Select Restaurant",
    sorted(df["Restaurant_Name"].dropna().unique()),
    default=sorted(df["Restaurant_Name"].dropna().unique())
)

categories = st.sidebar.multiselect(
    "Select Food Category",
    sorted(df["Food_Category"].dropna().unique()),
    default=sorted(df["Food_Category"].dropna().unique())
)

filtered = df[
    df["City"].isin(cities)
    & df["Restaurant_Name"].isin(restaurants)
    & df["Food_Category"].isin(categories)
].copy()

if filtered.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# KPI metrics
total_orders = len(filtered)
total_revenue = filtered["Order_Amount"].sum()
avg_delivery = filtered["Delivery_Time"].mean()
avg_rating = filtered["Rating"].mean()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Orders", f"{total_orders:,}")
c2.metric("Total Revenue", f"₹{total_revenue:,.0f}")
c3.metric("Avg Delivery Time", f"{avg_delivery:.1f} min")
c4.metric("Average Rating", f"{avg_rating:.2f} / 5")

st.divider()

# Revenue by city
st.subheader("📍 Revenue by City")
city_revenue = filtered.groupby("City")["Order_Amount"].sum().sort_values(ascending=False)
st.bar_chart(city_revenue)

# Restaurant orders
st.subheader("🏪 Restaurant-wise Orders")
restaurant_orders = filtered["Restaurant_Name"].value_counts()
st.bar_chart(restaurant_orders)

# Food category
st.subheader("🍕 Food Category Distribution")
category_orders = filtered["Food_Category"].value_counts()
fig, ax = plt.subplots()
ax.pie(
    category_orders.values,
    labels=category_orders.index,
    autopct="%1.1f%%",
    startangle=90
)
ax.axis("equal")
st.pyplot(fig)
plt.close(fig)

# Daily order trend
st.subheader("📅 Daily Order Trends")
daily_orders = filtered.groupby("Order_Date").size()
st.line_chart(daily_orders)

# Delivery time analysis
st.subheader("🚚 Delivery Time Distribution")
fig, ax = plt.subplots()
sns.histplot(
    filtered["Delivery_Time"].dropna(),
    bins=15,
    kde=True,
    ax=ax
)
ax.set_xlabel("Delivery Time (Minutes)")
ax.set_ylabel("Number of Orders")
st.pyplot(fig)
plt.close(fig)

# Hourly orders
st.subheader("⏰ Orders by Hour")
hourly_orders = filtered.groupby("Order_Hour").size()
st.bar_chart(hourly_orders)

# Delivery time vs rating
st.subheader("⭐ Delivery Time vs Customer Rating")
rating_delivery = filtered.groupby("Rating")["Delivery_Time"].mean()
st.bar_chart(rating_delivery)

# Data table
st.subheader("📋 Filtered Order Data")
st.dataframe(filtered, use_container_width=True)

st.success("Dashboard loaded successfully!")
