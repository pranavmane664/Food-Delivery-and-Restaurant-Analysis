# FOOD DELIVERY AND RESTAURANT ANALYSIS
# Run: py food_delivery_analysis.py

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 1. Load dataset
DATA_FILE = "food_delivery_dataset.csv"
OUTPUT_DIR = "charts"
os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(DATA_FILE)
df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
df["Order_Time"] = pd.to_datetime(df["Order_Time"], format="%H:%M:%S", errors="coerce")
df["Order_Hour"] = df["Order_Time"].dt.hour
df["Revenue"] = df["Order_Amount"] + df["Delivery_Charge"]

print("\n========== FOOD DELIVERY ANALYSIS ==========")
print("Total orders:", len(df))
print("Total revenue (including delivery charges): Rs.", round(df["Revenue"].sum(), 2))
print("Average order value: Rs.", round(df["Order_Amount"].mean(), 2))

# 2. Business questions
print("\n1. Restaurant with highest orders:")
print(df["Restaurant_Name"].value_counts().idxmax(),
      "-", df["Restaurant_Name"].value_counts().max(), "orders")

print("\n2. Most popular food category:")
print(df["Food_Category"].value_counts().idxmax())

print("\n3. Peak ordering hour:")
print(df["Order_Hour"].value_counts().idxmax(), ":00 hour")

print("\n4. City with highest revenue:")
city_revenue = df.groupby("City")["Revenue"].sum().sort_values(ascending=False)
print(city_revenue.index[0], "- Rs.", round(city_revenue.iloc[0], 2))

print("\n5. Average delivery time:")
print(round(df["Delivery_Time"].mean(), 2), "minutes")

print("\n6. Relationship between delivery time and rating:")
corr = df["Delivery_Time"].corr(df["Rating"])
print("Pearson correlation:", round(corr, 3))
if corr < -0.3:
    print("Interpretation: Longer delivery times are associated with lower ratings.")
elif corr > 0.3:
    print("Interpretation: Longer delivery times are associated with higher ratings.")
else:
    print("Interpretation: Weak or no linear relationship in this dataset.")

print("\n7. Restaurant with highest average order value:")
restaurant_aov = df.groupby("Restaurant_Name")["Order_Amount"].mean().sort_values(ascending=False)
print(restaurant_aov.index[0], "- Rs.", round(restaurant_aov.iloc[0], 2))

print("\n8. Orders and revenue over time:")
daily = df.groupby("Order_Date").agg(
    Orders=("Order_ID", "count"),
    Revenue=("Revenue", "sum")
).sort_index()
print(daily.tail(10))

# 3. Visualizations
sns.set_theme(style="whitegrid")

# Plot 1: Daily order trends
plt.figure(figsize=(12, 5))
daily["Orders"].plot(marker="o")
plt.title("Daily Order Trends")
plt.xlabel("Date")
plt.ylabel("Number of Orders")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/01_daily_order_trends.png", dpi=150)
plt.show()

# Plot 2: Restaurant-wise orders
plt.figure(figsize=(11, 5))
restaurant_orders = df["Restaurant_Name"].value_counts()
sns.barplot(x=restaurant_orders.index, y=restaurant_orders.values)
plt.title("Restaurant-wise Orders")
plt.xlabel("Restaurant")
plt.ylabel("Number of Orders")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/02_restaurant_orders.png", dpi=150)
plt.show()

# Plot 3: Food category distribution
plt.figure(figsize=(8, 8))
df["Food_Category"].value_counts().plot(
    kind="pie", autopct="%1.1f%%", startangle=90
)
plt.title("Food Category Distribution")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/03_food_category_pie.png", dpi=150)
plt.show()

# Plot 4: Delivery time histogram
plt.figure(figsize=(9, 5))
sns.histplot(df["Delivery_Time"], bins=15, kde=True)
plt.title("Delivery Time Distribution")
plt.xlabel("Delivery Time (minutes)")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/04_delivery_time_histogram.png", dpi=150)
plt.show()

# Plot 5: Delivery time vs customer rating
plt.figure(figsize=(9, 5))
sns.scatterplot(data=df, x="Delivery_Time", y="Rating", alpha=0.65)
plt.title("Delivery Time vs Customer Ratings")
plt.xlabel("Delivery Time (minutes)")
plt.ylabel("Customer Rating")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/05_delivery_vs_rating.png", dpi=150)
plt.show()

# Plot 6: Restaurant delivery performance
plt.figure(figsize=(12, 6))
sns.boxplot(data=df, x="Restaurant_Name", y="Delivery_Time")
plt.title("Restaurant-wise Delivery Performance")
plt.xlabel("Restaurant")
plt.ylabel("Delivery Time (minutes)")
plt.xticks(rotation=35, ha="right")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/06_restaurant_delivery_boxplot.png", dpi=150)
plt.show()

# Plot 7: Twin Y-axis - daily orders vs revenue
fig, ax1 = plt.subplots(figsize=(12, 5))
ax1.plot(daily.index, daily["Orders"], marker="o", label="Orders")
ax1.set_xlabel("Date")
ax1.set_ylabel("Number of Orders")
ax2 = ax1.twinx()
ax2.plot(daily.index, daily["Revenue"], marker="s", linestyle="--", label="Revenue")
ax2.set_ylabel("Revenue (Rs.)")
plt.title("Daily Orders vs Revenue")
fig.autofmt_xdate()
fig.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/07_orders_vs_revenue_twin_axis.png", dpi=150)
plt.show()

# Plot 8: Correlation heatmap
plt.figure(figsize=(8, 6))
numeric_df = df[["Delivery_Time", "Order_Amount", "Delivery_Charge", "Rating", "Order_Hour"]]
sns.heatmap(numeric_df.corr(), annot=True, cmap="coolwarm", fmt=".2f")
plt.title("Food Delivery Performance Correlation")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/08_correlation_heatmap.png", dpi=150)
plt.show()

# Plot 9: Hourly order pattern
plt.figure(figsize=(10, 5))
hourly_orders = df.groupby("Order_Hour")["Order_ID"].count()
sns.barplot(x=hourly_orders.index, y=hourly_orders.values)
plt.title("Orders by Hour")
plt.xlabel("Hour of Day")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/09_orders_by_hour.png", dpi=150)
plt.show()

# 4. One-page dashboard
fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle("FOOD DELIVERY ANALYTICS DASHBOARD", fontsize=18, fontweight="bold")

sns.barplot(x=restaurant_orders.index, y=restaurant_orders.values, ax=axes[0, 0])
axes[0, 0].set_title("Orders by Restaurant")
axes[0, 0].tick_params(axis="x", rotation=35)

sns.histplot(df["Delivery_Time"], bins=15, kde=True, ax=axes[0, 1])
axes[0, 1].set_title("Delivery Time Distribution")

sns.scatterplot(data=df, x="Delivery_Time", y="Rating", ax=axes[1, 0], alpha=0.6)
axes[1, 0].set_title("Delivery Time vs Rating")

sns.lineplot(x=daily.index, y=daily["Revenue"], ax=axes[1, 1])
axes[1, 1].set_title("Daily Revenue")
axes[1, 1].tick_params(axis="x", rotation=45)

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig("dashboard.png", dpi=180, bbox_inches="tight")
plt.show()

# 5. Save summary tables
restaurant_orders.rename("Total_Orders").to_csv(f"{OUTPUT_DIR}/restaurant_order_summary.csv")
city_revenue.rename("Total_Revenue").to_csv(f"{OUTPUT_DIR}/city_revenue_summary.csv")
restaurant_aov.rename("Average_Order_Value").to_csv(f"{OUTPUT_DIR}/restaurant_average_order_value.csv")

print("\nAnalysis completed successfully!")
print("Charts saved in the 'charts' folder.")
print("Dashboard saved as dashboard.png")
