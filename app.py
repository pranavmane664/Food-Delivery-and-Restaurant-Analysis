
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

# =====================================================
# PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="Food Delivery & Restaurant Analytics",
    page_icon="🍔",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "food_delivery_dataset.csv"

# =====================================================
# PROFESSIONAL DARK NAVY + TEAL THEME
# =====================================================
st.markdown("""
<style>
.stApp {
    background-color: #101827;
    color: #F1F5F9;
}

[data-testid="stHeader"] {
    background-color: #101827;
}

[data-testid="stSidebar"] {
    background-color: #17243A;
}

[data-testid="stSidebar"] * {
    color: #F1F5F9 !important;
}

h1, h2, h3, h4 {
    color: #38D6C5 !important;
}

p, label, li, .stMarkdown {
    color: #E2E8F0;
}

[data-testid="stMetric"] {
    background-color: #1D2D46;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #31506D;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}

[data-testid="stMetricValue"] {
    color: #38D6C5 !important;
}

.stButton > button,
.stDownloadButton > button {
    background-color: #159B9A;
    color: white !important;
    border: none;
    border-radius: 8px;
    font-weight: bold;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background-color: #117C7B;
    color: white !important;
}

[data-testid="stFileUploader"] {
    background-color: #1D2D46;
    border-radius: 10px;
    padding: 12px;
}

[data-testid="stDataFrame"] {
    background-color: #1D2D46;
}

.stAlert {
    background-color: #1D2D46;
}

input, textarea {
    color: #FFFFFF !important;
}

hr {
    border-color: #31506D;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# LOAD AND CLEAN DATA
# =====================================================
@st.cache_data
def load_data(file_path, uploaded_file=None):

    if uploaded_file is not None:
        data = pd.read_csv(uploaded_file)
    else:
        data = pd.read_csv(file_path)

    # Clean column names
    data.columns = [
        str(col).replace("\ufeff", "").strip()
        for col in data.columns
    ]

    # Convert numeric columns safely
    numeric_columns = [
        "Order_Amount",
        "Delivery_Time",
        "Rating"
    ]

    for col in numeric_columns:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col], errors="coerce"
            )

    # Convert date
    if "Order_Date" in data.columns:
        data["Order_Date"] = pd.to_datetime(
            data["Order_Date"], errors="coerce"
        )

    # Clean text columns
    text_columns = [
        "City",
        "Restaurant_Name",
        "Food_Category",
        "Order_Time"
    ]

    for col in text_columns:
        if col in data.columns:
            data[col] = (
                data[col]
                .astype("string")
                .str.strip()
            )

    return data


# =====================================================
# HELPER FUNCTIONS
# =====================================================
def money(value):
    return f"₹{value:,.2f}"


def get_hour(value):
    """Extract hour from values such as 14:30 or 2:30 PM."""
    if pd.isna(value):
        return np.nan

    text = str(value).strip()

    try:
        parsed = pd.to_datetime(text, format="%H:%M")
        return parsed.hour
    except (ValueError, TypeError):
        pass

    try:
        parsed = pd.to_datetime(text, format="%I:%M %p")
        return parsed.hour
    except (ValueError, TypeError):
        pass

    try:
        parsed = pd.to_datetime(text)
        return parsed.hour
    except (ValueError, TypeError):
        return np.nan


def show_chart(fig):
    fig.update_layout(
        paper_bgcolor="#1D2D46",
        plot_bgcolor="#1D2D46",
        font=dict(color="#F1F5F9"),
        title_font=dict(color="#38D6C5"),
        legend_title_font=dict(color="#F1F5F9"),
        margin=dict(l=20, r=20, t=55, b=20)
    )

    fig.update_xaxes(
        gridcolor="#31506D",
        zerolinecolor="#31506D"
    )

    fig.update_yaxes(
        gridcolor="#31506D",
        zerolinecolor="#31506D"
    )

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# HEADER
# =====================================================
st.title("🍔 Food Delivery & Restaurant Analysis")

st.markdown(
    "### Professional Business Intelligence Dashboard"
)

st.caption(
    "Explore orders, revenue, restaurants, food categories "
    "and delivery performance."
)

st.markdown("---")


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================
st.sidebar.title("🍽️ Food Analytics")

page = st.sidebar.radio(
    "Navigate Dashboard",
    [
        "Overview",
        "Revenue Analysis",
        "Restaurant Analysis",
        "Delivery Analysis",
        "Dataset Information"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Python | Pandas | Plotly | Streamlit"
)


# =====================================================
# DATASET UPLOAD
# =====================================================
uploaded_file = st.sidebar.file_uploader(
    "Upload Food Delivery CSV",
    type=["csv"]
)

try:
    if uploaded_file is not None:
        df = load_data(DATA_FILE, uploaded_file)
    elif DATA_FILE.exists():
        df = load_data(DATA_FILE)
    else:
        st.error(
            "Dataset not found. Please place "
            "food_delivery_dataset.csv in the project folder "
            "or upload it using the sidebar."
        )
        st.stop()

except Exception as error:
    st.error(f"Unable to load dataset: {error}")
    st.stop()


# =====================================================
# REQUIRED COLUMN CHECK
# =====================================================
required_columns = [
    "Order_Date",
    "Order_Amount",
    "Delivery_Time",
    "Rating",
    "City",
    "Restaurant_Name",
    "Food_Category"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    st.error(
        f"Required columns are missing: {missing_columns}"
    )
    st.write("Available columns:", df.columns.tolist())
    st.stop()

if df.empty:
    st.error("Dataset is empty.")
    st.stop()


# =====================================================
# SIDEBAR FILTERS
# =====================================================
st.sidebar.markdown("---")
st.sidebar.subheader("🔎 Dashboard Filters")

filtered_df = df.copy()

city_options = sorted(
    df["City"].dropna().astype(str).unique().tolist()
)

selected_cities = st.sidebar.multiselect(
    "Select City",
    city_options,
    default=city_options
)

restaurant_options = sorted(
    df["Restaurant_Name"]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)

selected_restaurants = st.sidebar.multiselect(
    "Select Restaurant",
    restaurant_options,
    default=restaurant_options
)

category_options = sorted(
    df["Food_Category"]
    .dropna()
    .astype(str)
    .unique()
    .tolist()
)

selected_categories = st.sidebar.multiselect(
    "Select Food Category",
    category_options,
    default=category_options
)

filtered_df = filtered_df[
    filtered_df["City"].astype(str).isin(selected_cities)
]

filtered_df = filtered_df[
    filtered_df["Restaurant_Name"]
    .astype(str)
    .isin(selected_restaurants)
]

filtered_df = filtered_df[
    filtered_df["Food_Category"]
    .astype(str)
    .isin(selected_categories)
]

if filtered_df.empty:
    st.warning(
        "No records match the selected filters. "
        "Please change your filter selection."
    )
    st.stop()


# =====================================================
# COMMON CALCULATIONS
# =====================================================
total_orders = len(filtered_df)

total_revenue = filtered_df["Order_Amount"].sum()

average_order_value = (
    filtered_df["Order_Amount"].mean()
    if filtered_df["Order_Amount"].notna().any()
    else 0
)

average_rating = (
    filtered_df["Rating"].mean()
    if filtered_df["Rating"].notna().any()
    else 0
)

average_delivery = (
    filtered_df["Delivery_Time"].mean()
    if filtered_df["Delivery_Time"].notna().any()
    else 0
)


# =====================================================
# OVERVIEW PAGE
# =====================================================
if page == "Overview":

    st.header("📊 Business Overview")

    st.caption(
        f"Showing analytics for {total_orders:,} filtered orders."
    )

    # KPI CARDS
    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

    c2.metric(
        "Total Revenue",
        money(total_revenue)
    )

    c3.metric(
        "Average Rating",
        f"{average_rating:.2f} / 5"
    )

    c4.metric(
        "Avg Delivery Time",
        f"{average_delivery:.1f} min"
    )

    st.markdown("---")

    # SECOND ROW
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("🏙️ Revenue by City")

        city_revenue = (
            filtered_df.groupby("City", as_index=False)
            ["Order_Amount"]
            .sum()
            .sort_values("Order_Amount", ascending=False)
        )

        fig = px.bar(
            city_revenue,
            x="City",
            y="Order_Amount",
            color="Order_Amount",
            title="City-wise Revenue",
            labels={
                "Order_Amount": "Revenue (₹)",
                "City": "City"
            }
        )

        show_chart(fig)

    with c2:
        st.subheader("🍕 Food Category Distribution")

        category_data = (
            filtered_df["Food_Category"]
            .value_counts()
            .reset_index()
        )

        category_data.columns = [
            "Food Category",
            "Orders"
        ]

        fig = px.pie(
            category_data,
            names="Food Category",
            values="Orders",
            hole=0.45,
            title="Orders by Food Category"
        )

        show_chart(fig)

    st.markdown("---")

    # DAILY REVENUE
    st.subheader("📅 Daily Revenue Trend")

    daily_data = filtered_df.dropna(
        subset=["Order_Date"]
    )

    if not daily_data.empty:
        daily_revenue = (
            daily_data.groupby("Order_Date", as_index=False)
            ["Order_Amount"]
            .sum()
            .sort_values("Order_Date")
        )

        fig = px.line(
            daily_revenue,
            x="Order_Date",
            y="Order_Amount",
            markers=True,
            title="Daily Revenue",
            labels={
                "Order_Date": "Order Date",
                "Order_Amount": "Revenue (₹)"
            }
        )

        show_chart(fig)
    else:
        st.info("No valid order dates are available.")

    st.markdown("---")

    # TOP RESTAURANTS
    st.subheader("🏆 Top 10 Restaurants")

    top_restaurants = (
        filtered_df.groupby("Restaurant_Name")
        .size()
        .reset_index(name="Total Orders")
        .sort_values("Total Orders", ascending=False)
        .head(10)
    )

    fig = px.bar(
        top_restaurants.sort_values("Total Orders"),
        x="Total Orders",
        y="Restaurant_Name",
        orientation="h",
        title="Top Restaurants by Orders"
    )

    show_chart(fig)


# =====================================================
# REVENUE ANALYSIS PAGE
# =====================================================
elif page == "Revenue Analysis":

    st.header("💰 Revenue Analysis")

    r1, r2, r3 = st.columns(3)

    r1.metric("Total Revenue", money(total_revenue))
    r2.metric("Average Order Value", money(average_order_value))
    r3.metric("Total Orders", f"{total_orders:,}")

    st.markdown("---")

    st.subheader("Revenue by City")

    city_revenue = (
        filtered_df.groupby("City", as_index=False)
        ["Order_Amount"]
        .sum()
        .sort_values("Order_Amount", ascending=False)
    )

    fig = px.bar(
        city_revenue,
        x="City",
        y="Order_Amount",
        color="City",
        title="City-wise Revenue Comparison"
    )

    show_chart(fig)

    st.markdown("---")

    st.subheader("Revenue by Restaurant")

    restaurant_revenue = (
        filtered_df.groupby("Restaurant_Name", as_index=False)
        ["Order_Amount"]
        .sum()
        .sort_values("Order_Amount", ascending=False)
    )

    fig = px.bar(
        restaurant_revenue,
        x="Restaurant_Name",
        y="Order_Amount",
        title="Restaurant-wise Revenue"
    )

    show_chart(fig)

    st.markdown("---")

    st.subheader("Order Amount Distribution")

    fig = px.histogram(
        filtered_df.dropna(subset=["Order_Amount"]),
        x="Order_Amount",
        nbins=30,
        title="Distribution of Order Amounts",
        labels={"Order_Amount": "Order Amount (₹)"}
    )

    show_chart(fig)

    st.markdown("---")

    st.subheader("Food Category Revenue")

    category_revenue = (
        filtered_df.groupby("Food_Category", as_index=False)
        ["Order_Amount"]
        .sum()
        .sort_values("Order_Amount", ascending=False)
    )

    fig = px.pie(
        category_revenue,
        names="Food_Category",
        values="Order_Amount",
        hole=0.4,
        title="Revenue Share by Food Category"
    )

    show_chart(fig)

    st.download_button(
        "Download Revenue Report",
        data=city_revenue.to_csv(index=False).encode("utf-8"),
        file_name="city_revenue_report.csv",
        mime="text/csv"
    )


# =====================================================
# RESTAURANT ANALYSIS PAGE
# =====================================================
elif page == "Restaurant Analysis":

    st.header("🏪 Restaurant Performance Analysis")

    restaurant_summary = (
        filtered_df.groupby("Restaurant_Name")
        .agg(
            Total_Orders=("Restaurant_Name", "count"),
            Total_Revenue=("Order_Amount", "sum"),
            Average_Rating=("Rating", "mean"),
            Average_Delivery_Time=("Delivery_Time", "mean")
        )
        .reset_index()
        .sort_values("Total_Orders", ascending=False)
    )

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Top Restaurants by Orders")

        fig = px.bar(
            restaurant_summary.head(10).sort_values(
                "Total_Orders"
            ),
            x="Total_Orders",
            y="Restaurant_Name",
            orientation="h",
            title="Top 10 Restaurants"
        )

        show_chart(fig)

    with c2:
        st.subheader("Restaurant Ratings")

        rating_data = restaurant_summary.dropna(
            subset=["Average_Rating"]
        )

        fig = px.bar(
            rating_data.sort_values(
                "Average_Rating",
                ascending=False
            ).head(10),
            x="Restaurant_Name",
            y="Average_Rating",
            title="Top Rated Restaurants"
        )

        show_chart(fig)

    st.markdown("---")

    st.subheader("Restaurant Performance Table")

    st.dataframe(
        restaurant_summary.round(2),
        use_container_width=True
    )

    st.download_button(
        "Download Restaurant Report",
        data=restaurant_summary.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="restaurant_performance_report.csv",
        mime="text/csv"
    )


# =====================================================
# DELIVERY ANALYSIS PAGE
# =====================================================
elif page == "Delivery Analysis":

    st.header("🛵 Delivery Performance Analysis")

    d1, d2, d3 = st.columns(3)

    d1.metric(
        "Average Delivery Time",
        f"{average_delivery:.1f} min"
    )

    d2.metric(
        "Average Rating",
        f"{average_rating:.2f} / 5"
    )

    d3.metric(
        "Orders Analyzed",
        f"{total_orders:,}"
    )

    st.markdown("---")

    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Delivery Time Distribution")

        delivery_data = filtered_df.dropna(
            subset=["Delivery_Time"]
        )

        if not delivery_data.empty:
            fig = px.histogram(
                delivery_data,
                x="Delivery_Time",
                nbins=25,
                title="Delivery Time Distribution",
                labels={
                    "Delivery_Time": "Delivery Time (Minutes)"
                }
            )

            show_chart(fig)
        else:
            st.info("No valid delivery time data.")

    with c2:
        st.subheader("Delivery Time by Food Category")

        delivery_category = (
            filtered_df.groupby("Food_Category", as_index=False)
            ["Delivery_Time"]
            .mean()
            .dropna()
        )

        if not delivery_category.empty:
            fig = px.bar(
                delivery_category,
                x="Food_Category",
                y="Delivery_Time",
                title="Average Delivery Time by Category"
            )

            show_chart(fig)
        else:
            st.info("No delivery time data for this chart.")

    st.markdown("---")

    st.subheader("Delivery Time vs Customer Rating")

    scatter_data = filtered_df.dropna(
        subset=["Delivery_Time", "Rating"]
    )

    if not scatter_data.empty:
        fig = px.scatter(
            scatter_data,
            x="Delivery_Time",
            y="Rating",
            color="Food_Category",
            hover_data=["Restaurant_Name", "City"],
            title="Delivery Time vs Rating"
        )

        show_chart(fig)
    else:
        st.info("Not enough data for this comparison.")

    # Hourly analysis
    if "Order_Time" in filtered_df.columns:

        st.markdown("---")
        st.subheader("⏰ Orders by Hour")

        hourly_df = filtered_df.copy()

        hourly_df["Hour"] = hourly_df[
            "Order_Time"
        ].apply(get_hour)

        hourly_df = hourly_df.dropna(
            subset=["Hour"]
        )

        if not hourly_df.empty:

            hourly_orders = (
                hourly_df.groupby("Hour")
                .size()
                .reset_index(name="Total Orders")
            )

            fig = px.bar(
                hourly_orders,
                x="Hour",
                y="Total Orders",
                title="Hourly Order Distribution"
            )

            show_chart(fig)

        else:
            st.info(
                "Order_Time values could not be converted "
                "into hours. Check the time format in your CSV."
            )


# =====================================================
# DATASET INFORMATION PAGE
# =====================================================
elif page == "Dataset Information":

    st.header("📁 Dataset Information")

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Rows", f"{len(df):,}")
    c2.metric("Total Columns", len(df.columns))
    c3.metric("Filtered Rows", f"{len(filtered_df):,}")

    st.markdown("---")

    st.subheader("Dataset Preview")

    st.dataframe(
        filtered_df.head(100),
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("Column Information")

    column_info = pd.DataFrame({
        "Column Name": df.columns,
        "Data Type": [
            str(dtype) for dtype in df.dtypes
        ],
        "Missing Values": [
            int(df[col].isnull().sum())
            for col in df.columns
        ]
    })

    st.dataframe(
        column_info,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("Statistical Summary")

    st.dataframe(
        df.describe(include="all").transpose(),
        use_container_width=True
    )

    st.download_button(
        "⬇️ Download Filtered Dataset",
        data=filtered_df.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="filtered_food_delivery_dataset.csv",
        mime="text/csv"
    )


# =====================================================
# FOOTER
# =====================================================
st.markdown("---")

st.markdown(
    "<center style='color:#38D6C5;'>"
    "🍔 Food Delivery & Restaurant Analysis | "
    "Python • Pandas • Plotly • Streamlit"
    "</center>",
    unsafe_allow_html=True
)

