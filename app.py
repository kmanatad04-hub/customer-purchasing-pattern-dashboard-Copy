
import streamlit as st
import pandas as pd
import plotly.express as px
from kmodes.kmodes import KModes

st.set_page_config(
    page_title="Customer Purchasing Dashboard",
    page_icon="🛒",
    layout="wide"
)

st.title("Customer Purchasing Pattern Analysis")
st.subheader("Interactive Decision Support Dashboard")
st.caption(
    "Selected Small Retail Stores | Trento, Agusan del Sur"
)

st.info(
    "This prototype currently displays the supplied test dataset. "
    "Use actual customer survey responses for final research analysis."
)

@st.cache_data
def load_default():
    return pd.read_csv("sample_data.csv")

uploaded = st.sidebar.file_uploader(
    "Upload updated customer survey CSV",
    type=["csv"]
)

if uploaded:
    raw = pd.read_csv(uploaded)
else:
    raw = load_default()

mapping = {
    "What is your age group?": "Age_Group",
    "What is your occupation?": "Occupation",
    "How often do you purchase products from small retail stores?": "Purchase_Frequency",
    "Which product category do you purchase most frequently?": "Product_Category",
    "How much do you usually spend per visit?": "Spending_Range",
    "What time do you usually shop?": "Shopping_Time",
    "What payment method do you use most frequently?": "Payment_Method",
    "What is the primary factor you consider when buying a product?": "Buying_Factor",
    "What is your most common reason for purchasing products?": "Purchase_Reason",
    "How often do you purchase the same products during your store visits?": "Same_Product_Frequency",
    "What do you usually do when your preferred product is unavailable?": "Unavailable_Product_Action",
    "How many different product categories do you usually purchase in one store visit?": "Categories_Per_Visit"
}

raw = raw.rename(columns=mapping)

cols = list(mapping.values())
missing = [c for c in cols if c not in raw.columns]

if missing:
    st.error("CSV is missing these columns: " + ", ".join(missing))
    st.stop()

df = raw[cols].copy()

for col in cols:
    df[col] = df[col].astype("string").str.strip()
    df[col] = df[col].replace("", pd.NA)

df = df.dropna(how="all").fillna("Not specified")

# SIDEBAR FILTERS
st.sidebar.header("Dashboard Filters")

age_options = sorted(df["Age_Group"].unique().tolist())
category_options = sorted(df["Product_Category"].unique().tolist())
frequency_options = sorted(df["Purchase_Frequency"].unique().tolist())

ages = st.sidebar.multiselect(
    "Age Group", age_options, default=age_options
)
categories = st.sidebar.multiselect(
    "Product Category", category_options,
    default=category_options
)
frequencies = st.sidebar.multiselect(
    "Purchase Frequency", frequency_options,
    default=frequency_options
)

filtered = df[
    df["Age_Group"].isin(ages)
    & df["Product_Category"].isin(categories)
    & df["Purchase_Frequency"].isin(frequencies)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# OVERVIEW
st.header("1. Customer Overview")

a, b, c, d = st.columns(4)
a.metric("Records Displayed", len(filtered))
b.metric("Age Groups", filtered["Age_Group"].nunique())
c.metric("Product Categories", filtered["Product_Category"].nunique())
d.metric("Payment Methods", filtered["Payment_Method"].nunique())

st.divider()

# CUSTOMER PROFILE
st.header("2. Customer Profile")

left, right = st.columns(2)

with left:
    fig = px.pie(
        filtered, names="Age_Group",
        title="Customer Age Distribution",
        hole=0.4
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    counts = filtered["Occupation"].value_counts().rename_axis(
        "Occupation"
    ).reset_index(name="Count")
    fig = px.bar(
        counts, x="Occupation", y="Count",
        title="Customer Occupation"
    )
    st.plotly_chart(fig, use_container_width=True)

# PURCHASING BEHAVIOR
st.header("3. Purchasing Behavior")

left, right = st.columns(2)

with left:
    counts = filtered["Product_Category"].value_counts().rename_axis(
        "Product Category"
    ).reset_index(name="Count")
    fig = px.bar(
        counts, x="Product Category", y="Count",
        title="Frequently Purchased Product Categories"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.pie(
        filtered, names="Spending_Range",
        title="Usual Spending Range"
    )
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)

with left:
    counts = filtered["Purchase_Frequency"].value_counts().rename_axis(
        "Purchase Frequency"
    ).reset_index(name="Count")
    fig = px.bar(
        counts, x="Purchase Frequency", y="Count",
        title="Purchase Frequency"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    counts = filtered["Payment_Method"].value_counts().rename_axis(
        "Payment Method"
    ).reset_index(name="Count")
    fig = px.pie(
        counts, names="Payment Method", values="Count",
        title="Preferred Payment Method"
    )
    st.plotly_chart(fig, use_container_width=True)

# PREFERENCES
st.header("4. Customer Preferences")

left, right = st.columns(2)

with left:
    counts = filtered["Buying_Factor"].value_counts().rename_axis(
        "Buying Factor"
    ).reset_index(name="Count")
    fig = px.bar(
        counts, x="Buying Factor", y="Count",
        title="Primary Buying Factors"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    counts = filtered["Unavailable_Product_Action"].value_counts().rename_axis(
        "Action"
    ).reset_index(name="Count")
    fig = px.bar(
        counts, x="Action", y="Count",
        title="Action When Preferred Product Is Unavailable"
    )
    st.plotly_chart(fig, use_container_width=True)

# K-MODES CLUSTERING
st.header("5. Customer Clustering Analysis")

st.write(
    "K-Modes groups records according to similarities "
    "in categorical purchasing characteristics."
)

cluster_cols = [
    "Age_Group", "Occupation", "Purchase_Frequency",
    "Product_Category", "Spending_Range", "Shopping_Time",
    "Payment_Method", "Buying_Factor", "Purchase_Reason",
    "Same_Product_Frequency", "Unavailable_Product_Action",
    "Categories_Per_Visit"
]

cluster_data = filtered[cluster_cols].dropna().astype(str)

if len(cluster_data) >= 3:
    max_k = min(5, len(cluster_data) - 1)
    k = st.slider("Number of clusters", 2, max_k, min(3, max_k))

    model = KModes(
        n_clusters=k,
        init="Huang",
        n_init=5,
        random_state=42
    )

    labels = model.fit_predict(cluster_data)

    result = cluster_data.copy()
    result["Cluster"] = [f"Cluster {x+1}" for x in labels]

    left, right = st.columns(2)

    with left:
        fig = px.pie(
            result, names="Cluster",
            title="Cluster Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        counts = result["Cluster"].value_counts().rename_axis(
            "Cluster"
        ).reset_index(name="Records")
        fig = px.bar(
            counts, x="Cluster", y="Records",
            title="Records per Cluster"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Cluster Profiles")

    for cluster in sorted(result["Cluster"].unique()):
        subset = result[result["Cluster"] == cluster]
        st.markdown(f"**{cluster} — {len(subset)} records**")
        profile = subset[cluster_cols].mode().iloc[0]
        st.write(profile.to_dict())

    st.caption(f"K-Modes cost: {model.cost_:.2f}")
else:
    st.warning("At least 3 complete records are required for clustering.")

# SUMMARY INSIGHTS
st.header("6. Purchasing Insights")

for col, label in [
    ("Product_Category", "Most common product category"),
    ("Purchase_Frequency", "Most common purchase frequency"),
    ("Spending_Range", "Most common spending range"),
    ("Payment_Method", "Most common payment method")
]:
    st.write(f"**{label}:** {filtered[col].mode().iloc[0]}")

st.caption(
    "These summaries describe the currently loaded dataset. "
    "They do not establish actual market-wide demand or future sales."
)

# DATA TABLE
st.header("7. Dataset Records")
st.dataframe(filtered, use_container_width=True)

st.download_button(
    "Download filtered CSV",
    filtered.to_csv(index=False).encode("utf-8"),
    "filtered_customer_purchasing_data.csv",
    "text/csv"
)
