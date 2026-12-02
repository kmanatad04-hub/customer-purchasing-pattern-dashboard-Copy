import streamlit as st
import pandas as pd
import plotly.express as px
from kmodes.kmodes import KModes

st.set_page_config(
    page_title="Customer Purchasing Pattern Dashboard",
    page_icon="🛒",
    layout="wide"
)

# -----------------------------
# PAGE HEADER
# -----------------------------
st.title("🛒 Customer Purchasing Pattern Analysis")
st.subheader("Interactive Decision Support Dashboard")
st.caption("Selected Small Retail Stores | Trento, Agusan del Sur")
st.info(
    "Prototype notice: the currently bundled dataset contains test/self-generated entries "
    "for demonstrating the dashboard. Replace it with responses collected from actual "
    "consenting customers before using results as research findings."
)

# -----------------------------
# DATA LOADING
# -----------------------------
COLUMN_MAPPING = {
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
    "How many different product categories do you usually purchase in one store visit?": "Categories_Per_Visit",
}

COLUMN_LABELS = {
    "Age_Group": "Age group",
    "Occupation": "Occupation",
    "Purchase_Frequency": "Purchase frequency",
    "Product_Category": "Most purchased product category",
    "Spending_Range": "Usual spending range",
    "Shopping_Time": "Usual shopping time",
    "Payment_Method": "Preferred payment method",
    "Buying_Factor": "Primary buying factor",
    "Purchase_Reason": "Common purchase reason",
    "Same_Product_Frequency": "Repeat-purchase frequency",
    "Unavailable_Product_Action": "Action when product is unavailable",
    "Categories_Per_Visit": "Categories purchased per visit",
}

CLUSTER_COLUMNS = list(COLUMN_MAPPING.values())

@st.cache_data
def load_default_data():
    return pd.read_csv("sample_data.csv")

uploaded_file = st.sidebar.file_uploader(
    "Upload customer survey CSV",
    type=["csv"],
    help="Upload a CSV using the same 12 survey questions or the dashboard's standardized column names."
)

try:
    raw_data = pd.read_csv(uploaded_file) if uploaded_file else load_default_data()
except FileNotFoundError:
    st.error("sample_data.csv was not found. Make sure it is uploaded to the same GitHub repository as app.py.")
    st.stop()
except Exception as exc:
    st.error(f"The CSV could not be read: {exc}")
    st.stop()

raw_data = raw_data.rename(columns=COLUMN_MAPPING)
missing_columns = [column for column in CLUSTER_COLUMNS if column not in raw_data.columns]
if missing_columns:
    st.error(
        "The uploaded CSV is missing required survey columns: "
        + ", ".join(missing_columns)
    )
    st.stop()

data = raw_data[CLUSTER_COLUMNS].copy()
for column in CLUSTER_COLUMNS:
    data[column] = data[column].astype("string").str.strip()
    data[column] = data[column].replace("", pd.NA)

data = data.dropna(how="all").fillna("Not specified")
if data.empty:
    st.warning("The selected CSV has no usable survey records.")
    st.stop()

# -----------------------------
# SIDEBAR FILTERS
# -----------------------------
st.sidebar.header("Dashboard Filters")
age_options = sorted(data["Age_Group"].dropna().unique().tolist())
category_options = sorted(data["Product_Category"].dropna().unique().tolist())
frequency_options = sorted(data["Purchase_Frequency"].dropna().unique().tolist())

selected_ages = st.sidebar.multiselect("Age group", age_options, default=age_options)
selected_categories = st.sidebar.multiselect(
    "Product category", category_options, default=category_options
)
selected_frequencies = st.sidebar.multiselect(
    "Purchase frequency", frequency_options, default=frequency_options
)

filtered = data[
    data["Age_Group"].isin(selected_ages)
    & data["Product_Category"].isin(selected_categories)
    & data["Purchase_Frequency"].isin(selected_frequencies)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

# -----------------------------
# OVERVIEW
# -----------------------------
st.header("1. Customer Overview")
metric1, metric2, metric3, metric4 = st.columns(4)
metric1.metric("Records displayed", f"{len(filtered):,}")
metric2.metric("Age groups", filtered["Age_Group"].nunique())
metric3.metric("Product categories", filtered["Product_Category"].nunique())
metric4.metric("Payment methods", filtered["Payment_Method"].nunique())

st.divider()

# -----------------------------
# REUSABLE CHART FUNCTION
# -----------------------------
def show_bar_chart(frame, column, title, x_title=None):
    counts = (
        frame[column]
        .value_counts()
        .rename_axis("Response")
        .reset_index(name="Number of responses")
    )
    fig = px.bar(
        counts,
        x="Response",
        y="Number of responses",
        title=title,
        text="Number of responses",
    )
    fig.update_layout(
        xaxis_title=x_title or COLUMN_LABELS.get(column, column),
        yaxis_title="Number of responses",
        xaxis_tickangle=-25,
        margin=dict(l=15, r=15, t=55, b=90),
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# CUSTOMER PROFILE
# -----------------------------
st.header("2. Customer Profile")
left, right = st.columns(2)
with left:
    age_counts = filtered["Age_Group"].value_counts().rename_axis("Age group").reset_index(name="Responses")
    fig = px.pie(
        age_counts,
        names="Age group",
        values="Responses",
        title="Customer Age Distribution",
        hole=0.45,
    )
    st.plotly_chart(fig, use_container_width=True)
with right:
    show_bar_chart(filtered, "Occupation", "Respondents by Occupation")

# -----------------------------
# PURCHASING BEHAVIOR
# -----------------------------
st.header("3. Purchasing Behavior")
left, right = st.columns(2)
with left:
    show_bar_chart(filtered, "Product_Category", "Frequently Purchased Product Categories")
with right:
    spending_counts = filtered["Spending_Range"].value_counts().rename_axis("Spending range").reset_index(name="Responses")
    fig = px.pie(
        spending_counts,
        names="Spending range",
        values="Responses",
        title="Usual Spending Range",
        hole=0.4,
    )
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    show_bar_chart(filtered, "Purchase_Frequency", "How Often Customers Shop")
with right:
    payment_counts = filtered["Payment_Method"].value_counts().rename_axis("Payment method").reset_index(name="Responses")
    fig = px.pie(
        payment_counts,
        names="Payment method",
        values="Responses",
        title="Preferred Payment Method",
        hole=0.4,
    )
    st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# CUSTOMER PREFERENCES
# -----------------------------
st.header("4. Customer Preferences")
left, right = st.columns(2)
with left:
    show_bar_chart(filtered, "Buying_Factor", "Primary Factors Considered When Buying")
with right:
    show_bar_chart(
        filtered,
        "Unavailable_Product_Action",
        "Customer Action When a Preferred Product Is Unavailable",
    )

# -----------------------------
# K-MODES CLUSTERING
# -----------------------------
st.header("5. Customer Clustering Analysis")
st.write(
    "K-Modes groups records with similar categorical purchasing characteristics. "
    "Each cluster profile below summarizes the most frequent response for each survey variable."
)

cluster_data = filtered[CLUSTER_COLUMNS].astype(str).copy()

if len(cluster_data) < 3:
    st.warning("At least 3 records are needed to run clustering.")
else:
    maximum_k = min(5, len(cluster_data) - 1)
    default_k = min(3, maximum_k)
    number_of_clusters = st.slider(
        "Choose number of customer clusters",
        min_value=2,
        max_value=maximum_k,
        value=default_k,
        help="Change the number of groups to compare different cluster solutions.",
    )

    try:
        model = KModes(
            n_clusters=number_of_clusters,
            init="Huang",
            n_init=5,
            random_state=42,
            verbose=0,
        )
        cluster_labels = model.fit_predict(cluster_data)

        clustered = cluster_data.copy()
        clustered["Cluster"] = [f"Cluster {label + 1}" for label in cluster_labels]

        cluster_counts = (
            clustered["Cluster"]
            .value_counts()
            .rename_axis("Cluster")
            .reset_index(name="Records")
        )
        cluster_counts["Share"] = (cluster_counts["Records"] / len(clustered) * 100).round(1)

        st.subheader("Cluster Distribution")
        chart_col, table_col = st.columns([1.3, 1])
        with chart_col:
            distribution_fig = px.bar(
                cluster_counts.sort_values("Cluster"),
                x="Cluster",
                y="Records",
                text="Records",
                title="Number of Records in Each Cluster",
            )
            distribution_fig.update_traces(textposition="outside")
            distribution_fig.update_layout(
                yaxis_title="Number of records",
                xaxis_title="Customer cluster",
                margin=dict(l=10, r=10, t=55, b=20),
            )
            st.plotly_chart(distribution_fig, use_container_width=True)
        with table_col:
            st.markdown("**Cluster size summary**")
            display_counts = cluster_counts[["Cluster", "Records", "Share"]].copy()
            display_counts["Share"] = display_counts["Share"].map(lambda value: f"{value:.1f}%")
            st.dataframe(display_counts, hide_index=True, use_container_width=True)

        st.subheader("Cluster Profiles")
        st.caption(
            "The profile shows the most common response (mode) within each cluster. "
            "It is a summary, not a statement that every record in the cluster has identical answers."
        )

        # Keep the cluster profiles readable and visual rather than displaying raw dictionaries.
        for cluster_name in sorted(clustered["Cluster"].unique()):
            subset = clustered[clustered["Cluster"] == cluster_name].copy()
            profile_rows = []

            for column in CLUSTER_COLUMNS:
                counts = subset[column].value_counts(dropna=False)
                top_response = counts.index[0]
                top_count = int(counts.iloc[0])
                share = top_count / len(subset) * 100
                profile_rows.append({
                    "Survey characteristic": COLUMN_LABELS[column],
                    "Most common response": str(top_response),
                    "Records with this response": f"{top_count} of {len(subset)}",
                    "Within-cluster share": f"{share:.1f}%",
                    "_share": share,
                })

            profile_table = pd.DataFrame(profile_rows)
            top_profile = profile_table[
                profile_table["Survey characteristic"].isin([
                    "Age group",
                    "Occupation",
                    "Purchase frequency",
                    "Most purchased product category",
                    "Usual spending range",
                ])
            ]

            with st.expander(f"{cluster_name} — {len(subset)} records", expanded=True):
                st.markdown("**Segment snapshot**")
                snapshot_cols = st.columns(3)
                for index, row in enumerate(top_profile.itertuples(index=False)):
                    with snapshot_cols[index % 3]:
                        st.metric(
                            label=row[0],
                            value=row[1],
                            delta=row[3],
                        )

                st.markdown("**Detailed cluster profile**")
                st.dataframe(
                    profile_table.drop(columns=["_share"]),
                    hide_index=True,
                    use_container_width=True,
                )

                with st.popover(f"View {cluster_name} records"):
                    st.dataframe(
                        subset[CLUSTER_COLUMNS],
                        hide_index=True,
                        use_container_width=True,
                    )

        st.metric("K-Modes clustering cost", f"{model.cost_:.2f}")
        st.caption(
            "The K-Modes cost represents the total categorical mismatches between records "
            "and their assigned cluster modes. Compare solutions with different cluster counts "
            "and assess whether the resulting groups are understandable and useful."
        )

        # Basic, descriptive segment insights from the cluster modes.
        st.subheader("Cluster-Based Planning Considerations")
        st.warning(
            "These are exploratory planning considerations based on the loaded dataset, "
            "not proven causes, forecasts, or instructions to purchase inventory."
        )
        for cluster_name in sorted(clustered["Cluster"].unique()):
            subset = clustered[clustered["Cluster"] == cluster_name]
            top_category = subset["Product_Category"].mode().iloc[0]
            top_frequency = subset["Purchase_Frequency"].mode().iloc[0]
            top_spending = subset["Spending_Range"].mode().iloc[0]
            top_factor = subset["Buying_Factor"].mode().iloc[0]
            st.markdown(
                f"- **{cluster_name} ({len(subset)} records):** "
                f"Common product category: **{top_category}**; "
                f"shopping frequency: **{top_frequency}**; "
                f"usual spending range: **{top_spending}**; "
                f"main buying factor: **{top_factor}**. "
                "A store manager may review these patterns alongside actual sales and stock records "
                "before making product-planning decisions."
            )

    except Exception as exc:
        st.error(f"Clustering could not be completed: {exc}")
        st.info("Check that the survey columns contain valid categorical responses and try again.")

# -----------------------------
# OVERALL INSIGHTS
# -----------------------------
st.header("6. Overall Purchasing Insights")
insight_columns = [
    ("Product_Category", "Most common product category"),
    ("Purchase_Frequency", "Most common purchase frequency"),
    ("Spending_Range", "Most common spending range"),
    ("Payment_Method", "Most common payment method"),
    ("Buying_Factor", "Most common buying factor"),
]
insight_cols = st.columns(2)
for index, (column, label) in enumerate(insight_columns):
    with insight_cols[index % 2]:
        st.info(f"**{label}**\n\n{filtered[column].mode().iloc[0]}")

st.caption(
    "Insights describe only the currently loaded and filtered dataset. "
    "They do not establish market-wide demand, sales performance, or future sales."
)

# -----------------------------
# DATA TABLE AND DOWNLOAD
# -----------------------------
st.header("7. Survey Dataset")
st.dataframe(filtered, use_container_width=True, hide_index=True)
st.download_button(
    "⬇️ Download filtered survey data (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_customer_purchasing_data.csv",
    mime="text/csv",
)
