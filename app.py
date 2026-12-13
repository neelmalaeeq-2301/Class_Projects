import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="DispatchPulse | Operations & Delivery Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# CUSTOM BRANDING & SOFT HIGH-CONTRAST THEME (NO EMOJIS)
# Palette:
#   Background Primary : #F7F5F0 (Warm Alabaster)
#   Surface / Cards    : #FFFFFF (Crisp White)
#   Sidebar Surface    : #EFECE6 (Soft Sand)
#   Primary Brand      : #1B3B36 (Deep Forest Slate)
#   Secondary Accent   : #C86D51 (Muted Terracotta)
#   Text Primary       : #1C2524 (Charcoal Ink)
#   Text Muted         : #5A6664 (Slate Grey)
# ---------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        color: #1C2524;
        background-color: #F7F5F0;
    }

    .stApp {
        background-color: #F7F5F0;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #EFECE6;
        border-right: 1px solid #DFD9CE;
    }

    section[data-testid="stSidebar"] * {
        color: #1C2524 !important;
    }

    /* Brand Header Banner */
    .brand-header {
        background-color: #1B3B36;
        padding: 2.2rem 2.5rem;
        border-radius: 14px;
        margin-bottom: 1.8rem;
        border-left: 6px solid #C86D51;
        box-shadow: 0 4px 18px rgba(27, 59, 54, 0.08);
    }

    .brand-kicker {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #E3A08B;
        margin-bottom: 0.4rem;
    }

    .brand-title {
        font-family: 'Fraunces', serif;
        font-size: 2.15rem;
        font-weight: 700;
        color: #FFFFFF;
        margin: 0;
        line-height: 1.2;
    }

    .brand-subtitle {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.98rem;
        color: #D7E2DF;
        margin-top: 0.55rem;
        margin-bottom: 0;
    }

    /* Section Headers */
    .section-heading {
        font-family: 'Fraunces', serif;
        font-size: 1.35rem;
        font-weight: 600;
        color: #1B3B36;
        border-bottom: 2px solid #E2DDD3;
        padding-bottom: 0.45rem;
        margin-top: 1.6rem;
        margin-bottom: 1rem;
    }

    /* KPI Metric Cards */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2DDD3;
        border-top: 4px solid #1B3B36;
        padding: 1.15rem 1.3rem;
        border-radius: 12px;
        box-shadow: 0 2px 10px rgba(28, 37, 36, 0.04);
    }

    div[data-testid="stMetric"] label {
        color: #5A6664 !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #1B3B36 !important;
        font-family: 'Fraunces', serif;
        font-size: 1.85rem !important;
        font-weight: 700 !important;
    }

    /* Insight Callout Box */
    .insight-card {
        background-color: #FFFFFF;
        border: 1px solid #E2DDD3;
        border-left: 4px solid #C86D51;
        border-radius: 10px;
        padding: 1.1rem 1.3rem;
        margin-bottom: 1rem;
    }

    .insight-title {
        font-weight: 700;
        font-size: 0.95rem;
        color: #1B3B36;
        margin-bottom: 0.25rem;
    }

    .insight-body {
        font-size: 0.9rem;
        color: #465250;
        margin: 0;
    }

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: transparent;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #EFECE6;
        border-radius: 8px 8px 0 0;
        padding: 0.6rem 1.2rem;
        color: #1C2524;
        font-weight: 600;
        border: 1px solid #DFD9CE;
    }

    .stTabs [aria-selected="true"] {
        background-color: #1B3B36 !important;
        color: #FFFFFF !important;
        border-color: #1B3B36 !important;
    }

    /* Dataframe container */
    div[data-testid="stDataFrame"] {
        background-color: #FFFFFF;
        border: 1px solid #E2DDD3;
        border-radius: 10px;
        padding: 0.4rem;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# BRAND MATPLOTLIB THEME CONFIGURATION
# ---------------------------------------------------------
BRAND_PALETTE = ["#1B3B36", "#C86D51", "#5C8374", "#D9A05B", "#3D5A80"]
plt.rcParams.update({
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FAF9F6",
    "axes.edgecolor": "#D5CFC3",
    "axes.labelcolor": "#1C2524",
    "text.color": "#1C2524",
    "xtick.color": "#465250",
    "ytick.color": "#465250",
    "grid.color": "#E6E1D6",
    "grid.linestyle": "--",
    "grid.linewidth": 0.7,
    "font.family": "sans-serif"
})

# ---------------------------------------------------------
# DATA LOADING & CLEANING PIPELINE
# ---------------------------------------------------------
@st.cache_data
def load_and_clean_data(file_source):
    raw_df = pd.read_csv(file_source)

    # Audit metrics before cleaning
    audit = {
        "raw_shape": raw_df.shape,
        "missing_before": raw_df.isna().sum().to_dict(),
        "duplicates_before": int(raw_df.duplicated().sum()),
        "raw_head": raw_df.head(5)
    }

    df = raw_df.copy()

    # Step 2: Text cleanup
    df["City"] = df["City"].astype(str).str.strip().str.title()
    df["Time_Slot"] = df["Time_Slot"].astype(str).str.strip().str.title()
    df["Status"] = df["Status"].astype(str).str.strip().str.title()

    # Remove exact duplicate rows
    df = df.drop_duplicates()

    # Fill missing Delivery_Min with median
    df["Delivery_Min"] = df["Delivery_Min"].fillna(df["Delivery_Min"].median())

    # Drop rows where Order_Amount is missing
    df = df.dropna(subset=["Order_Amount"])

    # Remove extreme outliers (Delivery_Min <= 120 mins, Order_Amount <= 10000 PKR)
    clean_df = df[(df["Delivery_Min"] <= 120) & (df["Order_Amount"] <= 10000)].copy()

    audit["clean_count"] = len(clean_df)
    audit["removed_count"] = audit["raw_shape"][0] - len(clean_df)

    return clean_df, audit

# ---------------------------------------------------------
# SIDEBAR CONTROLS
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("### DISPATCHPULSE")
    st.caption("Logistics Intelligence & Order Audit Suite")
    st.markdown("---")

    uploaded_file = st.file_uploader("Upload Order Dataset (CSV)", type=["csv"])
    default_path = "/content/food_delivery_orders.csv"

    data_source = None
    if uploaded_file is not None:
        data_source = uploaded_file
    elif os.path.exists(default_path):
        data_source = default_path

    if data_source is None:
        st.error("Dataset not found at /content/food_delivery_orders.csv. Please upload a CSV file above.")
        st.stop()

    clean_df, audit = load_and_clean_data(data_source)

    st.markdown("### Filter Scope")
    cities = sorted(clean_df["City"].unique().tolist())
    selected_cities = st.multiselect("Select Cities", options=cities, default=cities)

    slots = sorted(clean_df["Time_Slot"].unique().tolist())
    selected_slots = st.multiselect("Select Time Slots", options=slots, default=slots)

    statuses = sorted(clean_df["Status"].unique().tolist())
    selected_statuses = st.multiselect("Select Order Status", options=statuses, default=statuses)

    st.markdown("---")
    st.markdown("### SLA Thresholds")
    delay_threshold = st.slider("Slow Delivery Threshold (Mins)", min_value=30, max_value=90, value=50, step=5)
    budget_threshold = st.slider("Budget Order Cap (PKR)", min_value=800, max_value=4000, value=1600, step=100)

# Apply sidebar filters
filtered_df = clean_df[
    (clean_df["City"].isin(selected_cities)) &
    (clean_df["Time_Slot"].isin(selected_slots)) &
    (clean_df["Status"].isin(selected_statuses))
].copy()

# ---------------------------------------------------------
# BRAND HEADER BANNER
# ---------------------------------------------------------
st.markdown("""
<div class="brand-header">
    <div class="brand-kicker">DispatchPulse Logistics Intelligence</div>
    <h1 class="brand-title">Food Delivery Operations & SLA Analytics</h1>
    <p class="brand-subtitle">End-to-end data hygiene audit, service-level diagnostics, and regional order performance.</p>
</div>
""", unsafe_allow_html=True)

if filtered_df.empty:
    st.warning("No records match the current sidebar filter selection. Adjust filters to view insights.")
    st.stop()

# ---------------------------------------------------------
# EXECUTIVE KPI ROW
# ---------------------------------------------------------
slow_delivered = filtered_df[
    (filtered_df["Delivery_Min"] > delay_threshold) & (filtered_df["Status"] == "Delivered")
]
fast_budget_orders = filtered_df[
    (filtered_df["Delivery_Min"] <= 35) & (filtered_df["Order_Amount"] < budget_threshold)
]

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Clean Active Orders", f"{len(filtered_df):,}", f"-{audit['removed_count']} outliers/nulls removed")
with col2:
    st.metric("Avg Delivery Time", f"{filtered_df['Delivery_Min'].mean():.1f} min")
with col3:
    st.metric("Avg Order Value", f"PKR {filtered_df['Order_Amount'].mean():,.0f}")
with col4:
    st.metric(f"Slow Delivered (>{delay_threshold}m)", f"{len(slow_delivered):,}")

# ---------------------------------------------------------
# NAVIGATION TABS
# ---------------------------------------------------------
tab_visuals, tab_insights, tab_audit = st.tabs([
    "Visual Performance Analytics",
    "Operational Conditions & GroupBy",
    "Data Hygiene & Raw Inspection"
])

# ---------------------------------------------------------
# TAB 1: VISUAL PERFORMANCE ANALYTICS (HUE CHARTS)
# ---------------------------------------------------------
with tab_visuals:
    st.markdown('<div class="section-heading">Categorical Distribution & SLA Breakdown</div>', unsafe_allow_html=True)

    c_left, c_right = st.columns(2)

    # Graph A: Countplot with hue='Status'
    with c_left:
        st.markdown("**Orders per Time Slot (Categorized by Status)**")
        fig_a, ax_a = plt.subplots(figsize=(7, 4.2))
        sns.countplot(
            data=filtered_df,
            x="Time_Slot",
            hue="Status",
            palette=BRAND_PALETTE[:len(filtered_df["Status"].unique())],
            ax=ax_a
        )
        ax_a.set_title("Order Volume by Time Slot and Completion Status", fontsize=11, fontweight="bold", pad=12)
        ax_a.set_xlabel("Time Slot", fontsize=10, fontweight="bold")
        ax_a.set_ylabel("Order Count", fontsize=10, fontweight="bold")
        ax_a.grid(axis="y", alpha=0.5)
        ax_a.legend(title="Order Status", frameon=True, facecolor="#FFFFFF")
        sns.despine(ax=ax_a)
        st.pyplot(fig_a)
        plt.close(fig_a)

    # Graph B: Barplot with hue='Time_Slot'
    with c_right:
        st.markdown("**Average Delivery Time by City (Categorized by Time Slot)**")
        fig_b, ax_b = plt.subplots(figsize=(7, 4.2))
        sns.barplot(
            data=filtered_df,
            x="City",
            y="Delivery_Min",
            hue="Time_Slot",
            palette=BRAND_PALETTE[:len(filtered_df["Time_Slot"].unique())],
            errorbar=None,
            ax=ax_b
        )
        ax_b.axhline(y=45, linestyle="--", color="#B83A2D", linewidth=1.4, label="45-Min SLA Target")
        ax_b.set_title("Mean Delivery Duration by City and Time Slot", fontsize=11, fontweight="bold", pad=12)
        ax_b.set_xlabel("City", fontsize=10, fontweight="bold")
        ax_b.set_ylabel("Average Delivery Time (Minutes)", fontsize=10, fontweight="bold")
        ax_b.grid(axis="y", alpha=0.5)
        ax_b.legend(title="Time Slot / SLA", frameon=True, facecolor="#FFFFFF")
        sns.despine(ax=ax_b)
        st.pyplot(fig_b)
        plt.close(fig_b)

    st.markdown('<div class="section-heading">Order Value vs. Delivery Latency Correlation</div>', unsafe_allow_html=True)

    # Graph C: Scatterplot with hue='City'
    fig_c, ax_
