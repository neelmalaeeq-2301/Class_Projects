from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

st.title("Food Delivery Orders Analysis")

sns.set_style("whitegrid")

# ---------------------------------------------------------
# STEP 1: Inspect Messy Data
# ---------------------------------------------------------
df = pd.read_csv(Path(__file__).parent / "food_delivery_orders.csv")

st.write("Shape (rows, columns):", df.shape)
st.write("First 5 rows:", df.head())
st.write("Missing values per column:", df.isna().sum())
st.write("Duplicate rows count:", df.duplicated().sum())

# ---------------------------------------------------------
# STEP 2: Clean Data (Text cleanup, drop_duplicates, fillna, dropna)
# ---------------------------------------------------------
# Fix extra spaces and inconsistent casing in text columns
df["City"] = df["City"].str.strip().str.title()
df["Time_Slot"] = df["Time_Slot"].str.strip().str.title()
df["Status"] = df["Status"].str.strip().str.title()

# Remove exact duplicate rows
df = df.drop_duplicates()

# Fill missing Delivery_Min with median (safer than mean when outliers exist)
df["Delivery_Min"] = df["Delivery_Min"].fillna(df["Delivery_Min"].median())

# Drop rows where Order_Amount is missing (we don't want to guess money values)
df = df.dropna(subset=["Order_Amount"])

# Remove extreme outliers (normal delivery <= 120 mins, normal order <= 10000 PKR)
clean_df = df[(df["Delivery_Min"] <= 120) & (df["Order_Amount"] <= 10000)].copy()

st.write("Clean rows remaining:", len(clean_df))

# ---------------------------------------------------------
# STEP 3: Conditions & GroupBy Insights (User & Company)
# ---------------------------------------------------------
# Condition 1: Slow deliveries (> 50 mins) that were still Delivered (Company delay check)
slow_delivered = clean_df[
    (clean_df["Delivery_Min"] > 50) & (clean_df["Status"] == "Delivered")
]
st.write("Slow delivered orders (> 50 mins):", len(slow_delivered))

# Condition 2: Fast & budget-friendly orders for users (<= 35 mins and < 1600 PKR)
fast_budget_orders = clean_df[
    (clean_df["Delivery_Min"] <= 35) & (clean_df["Order_Amount"] < 1600)
]
st.write("Fast & budget-friendly orders count:", len(fast_budget_orders))

# GroupBy summary: Average delivery time & order amount by City and Time_Slot
summary = (
    clean_df.groupby(["City", "Time_Slot"])[
        ["Delivery_Min", "Order_Amount"]
    ]
    .mean()
    .round(1)
)
st.write("Average by City & Time_Slot:", summary)

# ---------------------------------------------------------
# STEP 4: Graphs Using 'hue=' (Categorizing by a 3rd Column)
# ---------------------------------------------------------
# Graph A: Countplot with hue='Status' -> Orders per Time_Slot split by Delivered vs Cancelled
plt.figure(figsize=(8, 4))
sns.countplot(
    data=clean_df, x="Time_Slot", hue="Status", palette="Set2"
)
plt.title("Orders per Time Slot (Categorized by Status)")
plt.xlabel("Time Slot")
plt.ylabel("Order Count")
plt.legend(title="Status")
st.pyplot(plt.gcf())
plt.close()

# Graph B: Barplot with hue='Time_Slot' -> Average Delivery Time per City split by Time_Slot
plt.figure(figsize=(8, 4))
sns.barplot(
    data=clean_df,
    x="City",
    y="Delivery_Min",
    hue="Time_Slot",
    palette="Set1",
    errorbar=None
)
plt.axhline(y=45, linestyle="--", color="red")  # Reference line at 45 mins
plt.title("Average Delivery Time by City (Categorized by Time Slot)", fontfamily="serif")
plt.xlabel("City")
plt.ylabel("Average Delivery Time (Minutes)", fontfamily="monospace")
plt.legend(title="Time Slot")
st.pyplot(plt.gcf())
plt.close()

# Graph C: Scatterplot with hue='City' -> Order Amount vs Delivery Time (clean view)
plt.figure(figsize=(8, 4))
sns.scatterplot(
    data=clean_df,
    x="Order_Amount",
    y="Delivery_Min",
    hue="City",
    palette="Set1_r",
    s=70,
    alpha=0.8,
)
plt.title("Order Amount vs Delivery Time (Categorized by City)")
plt.grid(True, alpha=0.3)
plt.legend(title="City")
plt.xlabel("Order Amount (PKR)", fontsize=11, color="darkgreen")
plt.ylabel("Delivery Time (Minutes)", fontsize=11, color="darkred")
st.pyplot(plt.gcf())
plt.close()

# ---------------------------------------------------------
# STEP 5: More Graphs
# ---------------------------------------------------------
# Graph D: Histogram -> How delivery times are spread, split by Status
plt.figure(figsize=(8, 4))
sns.histplot(
    data=clean_df,
    x="Delivery_Min",
    hue="Status",
    bins=15,
    multiple="stack",
    palette="Set2",
)
plt.title("Distribution of Delivery Time (by Status)")
plt.xlabel("Delivery Time (Minutes)")
plt.ylabel("Order Count")
st.pyplot(plt.gcf())
plt.close()

# Graph E: Boxplot -> Median, spread and outliers of delivery time per City
plt.figure(figsize=(9, 4))
sns.boxplot(
    data=clean_df, x="City", y="Delivery_Min", hue="Time_Slot", palette="Set3"
)
plt.title("Delivery Time Spread by City and Time Slot")
plt.xlabel("City")
plt.ylabel("Delivery Time (Minutes)")
plt.legend(title="Time Slot", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
st.pyplot(plt.gcf())
plt.close()

# Graph F: Pie chart -> Share of each order Status
status_counts = clean_df["Status"].value_counts()
plt.figure(figsize=(5, 5))
plt.pie(
    status_counts,
    labels=status_counts.index,
    autopct="%1.1f%%",
    startangle=90,
    colors=sns.color_palette("Set2"),
)
plt.title("Order Status Share")
st.pyplot(plt.gcf())
plt.close()

# Graph G: Heatmap -> Average delivery time for every City + Time_Slot pair
pivot = clean_df.pivot_table(
    index="City", columns="Time_Slot", values="Delivery_Min", aggfunc="mean"
)
plt.figure(figsize=(8, 4))
sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlOrRd", linewidths=0.5)
plt.title("Average Delivery Time (Minutes): City vs Time Slot")
plt.xlabel("Time Slot")
plt.ylabel("City")
st.pyplot(plt.gcf())
plt.close()

# Graph H: Barplot -> Total revenue per City (Delivered orders only)
revenue = (
    clean_df[clean_df["Status"] == "Delivered"]
    .groupby("City", as_index=False)["Order_Amount"]
    .sum()
    .sort_values("Order_Amount", ascending=False)
)
plt.figure(figsize=(8, 4))
ax = sns.barplot(
    data=revenue, x="City", y="Order_Amount", hue="City", palette="viridis", legend=False
)
for bars in ax.containers:
    ax.bar_label(bars, fmt="{:,.0f}")
plt.title("Total Revenue by City (Delivered Orders)")
plt.xlabel("City")
plt.ylabel("Revenue (PKR)")
plt.margins(y=0.1)
st.pyplot(plt.gcf())
plt.close()

# Graph I: Barplot -> Cancellation rate (%) per City
cancel_rate = (
    clean_df["Status"].eq("Cancelled")
    .groupby(clean_df["City"])
    .mean()
    .mul(100)
    .sort_values(ascending=False)
    .reset_index(name="Cancel_Rate")
)
plt.figure(figsize=(8, 4))
ax = sns.barplot(
    data=cancel_rate, x="City", y="Cancel_Rate", hue="City", palette="Reds_r", legend=False
)
for bars in ax.containers:
    ax.bar_label(bars, fmt="%.1f%%")
plt.title("Cancellation Rate by City")
plt.xlabel("City")
plt.ylabel("Cancelled Orders (%)")
plt.margins(y=0.1)
st.pyplot(plt.gcf())
plt.close()
