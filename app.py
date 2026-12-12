
import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Insurance Claim Analysis",
    page_icon="📊",
    layout="wide"
)

st.title("Insurance Claim Analysis Dashboard")
st.write(
    "An exploratory analysis of insurance claims based on "
    "patient demographics and health characteristics."
)

# --------------------------------------------------
# LOAD AND CLEAN DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    df = pd.read_csv("insurance_data.csv")

    df["age"] = df["age"].fillna(df["age"].median())
    df["region"] = df["region"].fillna(df["region"].mode()[0])

    # Standardize categorical values for filtering and plotting
    for col in ["gender", "smoker", "diabetic", "region"]:
        df[col] = df[col].astype(str).str.strip().str.lower()

    # Remove unnecessary identification columns if present
    df = df.drop(columns=["index", "PatientID"], errors="ignore")

    return df

df = load_data()

# --------------------------------------------------
# SUMMARY METRICS
# --------------------------------------------------

st.header("Dataset Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Patients", f"{len(df):,}")
col2.metric("Average Claim", f"{df['claim'].mean():,.2f}")
col3.metric("Highest Claim", f"{df['claim'].max():,.2f}")
col4.metric("Lowest Claim", f"{df['claim'].min():,.2f}")

st.divider()

# --------------------------------------------------
# CHART 1: HISTOGRAMS
# --------------------------------------------------

st.header("1. Distribution of Numerical Variables")

hist_columns = [
    ("age", "Age (Years)"),
    ("bmi", "Body Mass Index (BMI)"),
    ("bloodpressure", "Blood Pressure"),
    ("claim", "Insurance Claim Amount")
]

col1, col2 = st.columns(2)

for i, (column, label) in enumerate(hist_columns):
    fig = px.histogram(
        df,
        x=column,
        nbins=20,
        title=label,
        labels={column: label, "count": "Number of Patients"}
    )

    fig.update_traces(marker_line_color="black", marker_line_width=1)

    if i % 2 == 0:
        col1.plotly_chart(fig, use_container_width=True)
    else:
        col2.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# CHART 2: CATEGORICAL DISTRIBUTIONS
# --------------------------------------------------

st.header("2. Distribution of Categorical Variables")

categorical_columns = [
    ("gender", "Gender"),
    ("smoker", "Smoking Status"),
    ("diabetic", "Diabetes Status"),
    ("region", "Region")
]

col1, col2 = st.columns(2)

for i, (column, label) in enumerate(categorical_columns):

    counts = (
        df[column]
        .value_counts()
        .rename_axis(label)
        .reset_index(name="Number of Patients")
    )

    if column == "gender":
        color_map = {"male": "blue", "female": "pink"}
        fig = px.bar(
            counts,
            x=label,
            y="Number of Patients",
            color=label,
            color_discrete_map=color_map,
            title=f"Distribution of {label}"
        )
    else:
        fig = px.bar(
            counts,
            x=label,
            y="Number of Patients",
            title=f"Distribution of {label}"
        )

    if i % 2 == 0:
        col1.plotly_chart(fig, use_container_width=True)
    else:
        col2.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# CHART 3: AGE VS INSURANCE CLAIM
# --------------------------------------------------

st.header("3. Age vs Insurance Claim Amount")

fig3 = px.scatter(
    df,
    x="age",
    y="claim",
    title="Age vs Insurance Claim Amount",
    labels={
        "age": "Age (Years)",
        "claim": "Insurance Claim Amount"
    }
)

st.plotly_chart(fig3, use_container_width=True)

# --------------------------------------------------
# CHART 4: CLAIMS BY SMOKING STATUS
# --------------------------------------------------

st.header("4. Insurance Claims by Smoking Status")

fig4 = px.box(
    df,
    x="smoker",
    y="claim",
    title="Insurance Claims by Smoking Status",
    labels={
        "smoker": "Smoking Status",
        "claim": "Insurance Claim Amount"
    }
)

st.plotly_chart(fig4, use_container_width=True)

# --------------------------------------------------
# CHART 5: AVERAGE CLAIM BY SMOKING STATUS
# --------------------------------------------------

st.header("5. Average Insurance Claim by Smoking Status")

smoking_claims = (
    df.groupby("smoker")["claim"]
    .mean()
    .reset_index()
)

fig5 = px.pie(
    smoking_claims,
    names="smoker",
    values="claim",
    title="Average Insurance Claim by Smoking Status",
    hole=0
)

fig5.update_traces(textinfo="label+percent")

st.plotly_chart(fig5, use_container_width=True)

# --------------------------------------------------
# CHART 6: AVERAGE CLAIM BY DIABETES STATUS
# --------------------------------------------------

st.header("6. Average Insurance Claim by Diabetes Status")

diabetes_claims = (
    df.groupby("diabetic")["claim"]
    .mean()
    .reset_index()
)

fig6 = px.pie(
    diabetes_claims,
    names="diabetic",
    values="claim",
    title="Average Insurance Claim by Diabetes Status"
)

fig6.update_traces(textinfo="label+percent")

st.plotly_chart(fig6, use_container_width=True)

# --------------------------------------------------
# CHART 7: MALE SMOKERS - AGE, BMI AND CLAIM
# --------------------------------------------------

st.header("7. Age vs Insurance Claim Among Male Smokers")

male_smokers = df[
    (df["gender"] == "male") &
    (df["smoker"] == "yes")
]

if not male_smokers.empty:

    fig7 = px.scatter(
        male_smokers,
        x="age",
        y="claim",
        color="bmi",
        size="bmi",
        size_max=20,
        color_continuous_scale="Viridis",
        hover_data=["bmi", "age", "claim"],
        title="Age vs Insurance Claim Amount (Male Smokers)",
        labels={
            "age": "Age (Years)",
            "claim": "Insurance Claim Amount",
            "bmi": "Body Mass Index"
        }
    )

    st.plotly_chart(fig7, use_container_width=True)

else:
    st.warning("No male smokers found in the dataset.")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()
st.caption("Insurance Claim Analysis | Data Analysis Project")
