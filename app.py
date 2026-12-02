
import streamlit as st
import pandas as pd
import plotly.express as px
from kmodes.kmodes import KModes

st.set_page_config(
    page_title="Customer Purchasing Pattern Dashboard",
    page_icon="🛒",
    layout="wide"
)

# =====================================================
# PAGE HEADER
# =====================================================

st.title("🛒 Customer Purchasing Pattern Analysis")
st.subheader("Interactive Decision Support Dashboard")
st.caption("Selected Small Retail Stores | Trento, Agusan del Sur")

st.info(
    "Dataset notice: Results are based on the currently loaded survey "
    "dataset. Ensure that actual research findings are based on genuine "
    "customer responses collected with appropriate permission."
)

# =====================================================
# COLUMN MAPPING
# =====================================================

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

# =====================================================
# DATA LOADING
# =====================================================

@st.cache_data
def load_default_data():
    return pd.read_csv("sample_data.csv")


uploaded_file = st.sidebar.file_uploader(
    "Upload Customer Survey CSV",
    type=["csv"],
    help="Upload a CSV containing the 12 survey questions or standardized column names."
)

try:
    raw_data = (
        pd.read_csv(uploaded_file)
        if uploaded_file
        else load_default_data()
    )

except FileNotFoundError:
    st.error(
        "sample_data.csv was not found. Make sure it is uploaded "
        "to the same GitHub repository as app.py."
    )
    st.stop()

except Exception as exc:
    st.error(f"The CSV could not be read: {exc}")
    st.stop()


raw_data = raw_data.rename(columns=COLUMN_MAPPING)

missing_columns = [
    column for column in CLUSTER_COLUMNS
    if column not in raw_data.columns
]

if missing_columns:
    st.error(
        "The uploaded CSV is missing required survey columns: "
        + ", ".join(missing_columns)
    )
    st.stop()


# Keep only the 12 survey variables.
# Timestamp and other non-survey columns are excluded.

data = raw_data[CLUSTER_COLUMNS].copy()

# =====================================================
# DATA CLEANING AND MISSING VALUE ANALYSIS
# =====================================================

for column in CLUSTER_COLUMNS:
    data[column] = data[column].astype("string").str.strip()
    data[column] = data[column].replace("", pd.NA)

# Remove completely empty records before counting missing values.
data = data.dropna(how="all").copy()

if data.empty:
    st.warning("The selected CSV has no usable survey records.")
    st.stop()

# Record missing values before replacing them.
missing_summary = (
    data.isna()
    .sum()
    .reset_index()
)

missing_summary.columns = [
    "Survey Variable",
    "Missing Values"
]

total_missing = int(missing_summary["Missing Values"].sum())

# Handle missing values.
data = data.fillna("Not specified")

# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.divider()
st.sidebar.header("Dashboard Filters")

age_options = sorted(data["Age_Group"].unique().tolist())
category_options = sorted(data["Product_Category"].unique().tolist())
frequency_options = sorted(data["Purchase_Frequency"].unique().tolist())

selected_ages = st.sidebar.multiselect(
    "Age Group",
    age_options,
    default=age_options
)

selected_categories = st.sidebar.multiselect(
    "Product Category",
    category_options,
    default=category_options
)

selected_frequencies = st.sidebar.multiselect(
    "Purchase Frequency",
    frequency_options,
    default=frequency_options
)

filtered = data[
    data["Age_Group"].isin(selected_ages)
    & data["Product_Category"].isin(selected_categories)
    & data["Purchase_Frequency"].isin(selected_frequencies)
].copy()

if filtered.empty:
    st.warning(
        "No records match the selected filters. "
        "Adjust the filters in the sidebar."
    )
    st.stop()

# =====================================================
# REUSABLE CHART FUNCTION
# =====================================================

def show_bar_chart(frame, column, title, x_title=None):

    counts = (
        frame[column]
        .value_counts()
        .rename_axis("Response")
        .reset_index(name="Number of Responses")
    )

    fig = px.bar(
        counts,
        x="Response",
        y="Number of Responses",
        title=title,
        text="Number of Responses"
    )

    fig.update_layout(
        xaxis_title=x_title or COLUMN_LABELS.get(column, column),
        yaxis_title="Number of Responses",
        xaxis_tickangle=-25,
        margin=dict(l=15, r=15, t=55, b=90)
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    st.plotly_chart(fig, use_container_width=True)


# =====================================================
# 1. CUSTOMER OVERVIEW
# =====================================================

st.header("1. Customer Overview")

metric1, metric2, metric3, metric4 = st.columns(4)

metric1.metric(
    "Records Displayed",
    f"{len(filtered):,}"
)

metric2.metric(
    "Age Groups",
    filtered["Age_Group"].nunique()
)

metric3.metric(
    "Product Categories",
    filtered["Product_Category"].nunique()
)

metric4.metric(
    "Payment Methods",
    filtered["Payment_Method"].nunique()
)

st.divider()

# =====================================================
# 2. CUSTOMER PROFILE
# =====================================================

st.header("2. Customer Profile")

left, right = st.columns(2)

with left:

    age_counts = (
        filtered["Age_Group"]
        .value_counts()
        .rename_axis("Age Group")
        .reset_index(name="Responses")
    )

    fig = px.pie(
        age_counts,
        names="Age Group",
        values="Responses",
        title="Customer Age Distribution",
        hole=0.45
    )

    st.plotly_chart(fig, use_container_width=True)

with right:

    show_bar_chart(
        filtered,
        "Occupation",
        "Respondents by Occupation"
    )

# =====================================================
# 3. PURCHASING BEHAVIOR
# =====================================================

st.header("3. Purchasing Behavior")

left, right = st.columns(2)

with left:

    show_bar_chart(
        filtered,
        "Product_Category",
        "Frequently Purchased Product Categories"
    )

with right:

    spending_counts = (
        filtered["Spending_Range"]
        .value_counts()
        .rename_axis("Spending Range")
        .reset_index(name="Responses")
    )

    fig = px.pie(
        spending_counts,
        names="Spending Range",
        values="Responses",
        title="Usual Spending Range",
        hole=0.4
    )

    st.plotly_chart(fig, use_container_width=True)


left, right = st.columns(2)

with left:

    show_bar_chart(
        filtered,
        "Purchase_Frequency",
        "How Often Customers Shop"
    )

with right:

    payment_counts = (
        filtered["Payment_Method"]
        .value_counts()
        .rename_axis("Payment Method")
        .reset_index(name="Responses")
    )

    fig = px.pie(
        payment_counts,
        names="Payment Method",
        values="Responses",
        title="Preferred Payment Method",
        hole=0.4
    )

    st.plotly_chart(fig, use_container_width=True)

# =====================================================
# 4. CUSTOMER PREFERENCES
# =====================================================

st.header("4. Customer Preferences")

left, right = st.columns(2)

with left:

    show_bar_chart(
        filtered,
        "Buying_Factor",
        "Primary Factors Considered When Buying"
    )

with right:

    show_bar_chart(
        filtered,
        "Unavailable_Product_Action",
        "Customer Action When a Preferred Product Is Unavailable"
    )

# =====================================================
# 5. EXPLORATORY DATA ANALYSIS (EDA)
# =====================================================

st.header("5. Exploratory Data Analysis (EDA)")

st.write(
    "This section explores the customer survey dataset through "
    "data summaries, frequency distributions, individual variable "
    "analysis, and comparisons between purchasing characteristics."
)

# -----------------------------------------------------
# 5.1 DATASET SUMMARY
# -----------------------------------------------------

st.subheader("5.1 Dataset Summary")

eda1, eda2, eda3, eda4 = st.columns(4)

eda1.metric(
    "Total Records",
    f"{len(filtered):,}"
)

eda2.metric(
    "Survey Variables",
    len(CLUSTER_COLUMNS)
)

eda3.metric(
    "Product Categories",
    filtered["Product_Category"].nunique()
)

eda4.metric(
    "Missing Values Detected",
    total_missing
)

with st.expander("View Missing Value Analysis"):

    st.dataframe(
        missing_summary,
        use_container_width=True,
        hide_index=True
    )

st.caption(
    "Missing values were identified before preprocessing. "
    "Unspecified responses are handled during data cleaning."
)

# -----------------------------------------------------
# 5.2 UNIVARIATE ANALYSIS
# -----------------------------------------------------

st.subheader("5.2 Univariate Analysis")

st.write(
    "Univariate analysis examines one survey variable at a time "
    "to identify the frequency and distribution of customer responses."
)

selected_variable = st.selectbox(
    "Choose a survey variable to analyze:",
    options=CLUSTER_COLUMNS,
    format_func=lambda x: COLUMN_LABELS[x],
    key="eda_univariate"
)

frequency_table = (
    filtered[selected_variable]
    .value_counts()
    .rename_axis("Customer Response")
    .reset_index(name="Frequency")
)

frequency_table["Percentage"] = (
    frequency_table["Frequency"] / len(filtered) * 100
).round(2)

left, right = st.columns([1.4, 1])

with left:

    fig = px.bar(
        frequency_table,
        x="Customer Response",
        y="Frequency",
        text="Frequency",
        title=f"Distribution of {COLUMN_LABELS[selected_variable]}"
    )

    fig.update_layout(
        xaxis_title=COLUMN_LABELS[selected_variable],
        yaxis_title="Number of Responses",
        xaxis_tickangle=-30
    )

    st.plotly_chart(fig, use_container_width=True)

with right:

    st.markdown("**Frequency Distribution Table**")

    st.dataframe(
        frequency_table,
        hide_index=True,
        use_container_width=True
    )

most_common = frequency_table.iloc[0]

st.info(
    f"The most frequent response for "
    f"**{COLUMN_LABELS[selected_variable]}** is "
    f"**{most_common['Customer Response']}**, "
    f"with {most_common['Frequency']} responses "
    f"({most_common['Percentage']:.2f}%)."
)

# -----------------------------------------------------
# 5.3 BIVARIATE ANALYSIS
# -----------------------------------------------------

st.subheader("5.3 Bivariate Analysis")

st.write(
    "Bivariate analysis compares two categorical survey variables "
    "to explore possible relationships in customer purchasing behavior."
)

col1, col2 = st.columns(2)

with col1:

    variable_1 = st.selectbox(
        "Select first variable:",
        options=CLUSTER_COLUMNS,
        index=CLUSTER_COLUMNS.index("Product_Category"),
        format_func=lambda x: COLUMN_LABELS[x],
        key="eda_variable_1"
    )

with col2:

    variable_2 = st.selectbox(
        "Select second variable:",
        options=CLUSTER_COLUMNS,
        index=CLUSTER_COLUMNS.index("Purchase_Frequency"),
        format_func=lambda x: COLUMN_LABELS[x],
        key="eda_variable_2"
    )

if variable_1 == variable_2:

    st.warning(
        "Please select two different variables for comparison."
    )

else:

    cross_table = pd.crosstab(
        filtered[variable_1],
        filtered[variable_2]
    )

    st.markdown("**Cross-Tabulation Results**")

    st.dataframe(
        cross_table,
        use_container_width=True
    )

    fig = px.bar(
        filtered,
        x=variable_1,
        color=variable_2,
        barmode="group",
        title=(
            f"{COLUMN_LABELS[variable_1]} "
            f"Compared with {COLUMN_LABELS[variable_2]}"
        )
    )

    fig.update_layout(
        xaxis_title=COLUMN_LABELS[variable_1],
        yaxis_title="Number of Responses",
        xaxis_tickangle=-30
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "The comparison identifies observed response patterns. "
        "It does not establish a cause-and-effect relationship."
    )

# -----------------------------------------------------
# 5.4 INITIAL PURCHASING PATTERN OBSERVATIONS
# -----------------------------------------------------

st.subheader("5.4 Initial Purchasing Pattern Observations")

pattern_columns = [
    "Product_Category",
    "Purchase_Frequency",
    "Spending_Range",
    "Payment_Method",
    "Buying_Factor",
    "Shopping_Time"
]

for column in pattern_columns:

    counts = filtered[column].value_counts()

    common_response = counts.index[0]

    count = int(counts.iloc[0])

    percentage = count / len(filtered) * 100

    st.markdown(
        f"- **{COLUMN_LABELS[column]}:** "
        f"{common_response} "
        f"({count} responses, {percentage:.1f}%)."
    )

st.caption(
    "These observations summarize the currently loaded and filtered "
    "dataset and serve as an initial basis for clustering analysis."
)

st.divider()

# =====================================================
# 6. K-MODES CLUSTERING ANALYSIS
# =====================================================

st.header("6. Customer Clustering Analysis")

st.write(
    "K-Modes clustering groups records with similar categorical "
    "purchasing characteristics. Each cluster profile summarizes "
    "the most frequent response for each survey variable."
)

cluster_data = filtered[CLUSTER_COLUMNS].astype(str).copy()

if len(cluster_data) < 3:

    st.warning(
        "At least 3 records are needed to run clustering."
    )

else:

    maximum_k = min(5, len(cluster_data) - 1)

    default_k = min(3, maximum_k)

    number_of_clusters = st.slider(
        "Choose Number of Customer Clusters",
        min_value=2,
        max_value=maximum_k,
        value=default_k,
        help="Change the number of groups to compare different cluster solutions."
    )

    try:

        model = KModes(
            n_clusters=number_of_clusters,
            init="Huang",
            n_init=5,
            random_state=42,
            verbose=0
        )

        cluster_labels = model.fit_predict(cluster_data)

        clustered = cluster_data.copy()

        clustered["Cluster"] = [
            f"Cluster {label + 1}"
            for label in cluster_labels
        ]

        cluster_counts = (
            clustered["Cluster"]
            .value_counts()
            .rename_axis("Cluster")
            .reset_index(name="Records")
        )

        cluster_counts["Share"] = (
            cluster_counts["Records"] /
            len(clustered) * 100
        ).round(1)

        # CLUSTER DISTRIBUTION

        st.subheader("Cluster Distribution")

        chart_col, table_col = st.columns([1.3, 1])

        with chart_col:

            distribution_fig = px.bar(
                cluster_counts.sort_values("Cluster"),
                x="Cluster",
                y="Records",
                text="Records",
                title="Number of Records in Each Cluster"
            )

            distribution_fig.update_traces(
                textposition="outside"
            )

            distribution_fig.update_layout(
                yaxis_title="Number of Records",
                xaxis_title="Customer Cluster",
                margin=dict(l=10, r=10, t=55, b=20)
            )

            st.plotly_chart(
                distribution_fig,
                use_container_width=True
            )

        with table_col:

            st.markdown("**Cluster Size Summary**")

            display_counts = cluster_counts[
                ["Cluster", "Records", "Share"]
            ].copy()

            display_counts["Share"] = (
                display_counts["Share"].map(
                    lambda value: f"{value:.1f}%"
                )
            )

            st.dataframe(
                display_counts,
                hide_index=True,
                use_container_width=True
            )

        # CLUSTER PROFILES

        st.subheader("Cluster Profiles")

        st.caption(
            "Each profile shows the most common response within "
            "a cluster. It does not mean that every record has "
            "identical answers."
        )

        for cluster_name in sorted(clustered["Cluster"].unique()):

            subset = clustered[
                clustered["Cluster"] == cluster_name
            ].copy()

            profile_rows = []

            for column in CLUSTER_COLUMNS:

                counts = subset[column].value_counts()

                top_response = counts.index[0]

                top_count = int(counts.iloc[0])

                share = top_count / len(subset) * 100

                profile_rows.append({
                    "Survey Characteristic": COLUMN_LABELS[column],
                    "Most Common Response": str(top_response),
                    "Records with this Response": (
                        f"{top_count} of {len(subset)}"
                    ),
                    "Within-Cluster Share": f"{share:.1f}%"
                })

            profile_table = pd.DataFrame(profile_rows)

            top_profile = profile_table[
                profile_table["Survey Characteristic"].isin([
                    "Age group",
                    "Occupation",
                    "Purchase frequency",
                    "Most purchased product category",
                    "Usual spending range"
                ])
            ]

            with st.expander(
                f"{cluster_name} — {len(subset)} Records",
                expanded=True
            ):
                st.markdown("**Segment Snapshot**")

                snapshot_cols = st.columns(3)

                for index, row in enumerate(
                    top_profile.itertuples(index=False)
                ):
                    with snapshot_cols[index % 3]:
                        st.markdown(f"**{row[0]}**")
                        st.write(row[1])
                        st.caption(f"{row[2]} | {row[3]}")

                st.markdown("**Complete Cluster Profile**")
                st.dataframe(
                    profile_table,
                    use_container_width=True,
                    hide_index=True
                )

    except Exception as exc:
        st.error(f"Clustering analysis failed: {exc}")
