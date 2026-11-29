
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from database import create_database, save_analysis, get_analysis_history


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="EDA Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
create_database()


# ==========================================
# 2. LOAD CUSTOM CSS
# ==========================================

def load_css():
    try:
        with open("assets/style.css", encoding="utf-8") as file:
            st.markdown(
                f"<style>{file.read()}</style>",
                unsafe_allow_html=True
            )
    except FileNotFoundError:
        st.warning("CSS file not found. Using default styling.")


load_css()


# ==========================================
# 3. SESSION STATE
# ==========================================

if "dataset" not in st.session_state:
    st.session_state.dataset = None

if "filename" not in st.session_state:
    st.session_state.filename = None


# ==========================================
# 4. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("📊 EDA Analytics")
st.sidebar.caption("Exploratory Data Analysis")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Data Preview",
        "Statistical Analysis",
        "Visualizations",
        "Data Quality",
        "Analysis History"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Upload your dataset to explore, "
    "analyze and visualize your data."
)


# ==========================================
# 5. MAIN HEADER
# ==========================================

st.title("Exploratory Data Analysis")
st.write(
    "Analyze your datasets with interactive charts, "
    "statistics and data quality reports."
)

st.divider()


# ==========================================
# 6. DATASET UPLOAD
# ==========================================

st.subheader("📁 Upload Your Dataset")

uploaded_file = st.file_uploader(
    "Choose a CSV or Excel file",
    type=["csv", "xlsx", "xls"]
)

if uploaded_file is not None:

    try:
        if uploaded_file.name.lower().endswith(".csv"):
            uploaded_df = pd.read_csv(uploaded_file)

        else:
            uploaded_df = pd.read_excel(uploaded_file)

        st.session_state.dataset = uploaded_df
        st.session_state.filename = uploaded_file.name

        st.success("Dataset uploaded successfully!")

    except Exception as error:
        st.error(f"Unable to read dataset: {error}")


# Retrieve dataset from session
df = st.session_state.dataset


# ==========================================
# 7. DATASET ANALYSIS
# ==========================================

if df is not None:

    filename = st.session_state.filename

    total_rows, total_columns = df.shape

    missing_values = int(df.isnull().sum().sum())

    duplicate_rows = int(df.duplicated().sum())

    numeric_columns = df.select_dtypes(
        include=np.number
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()


    # ======================================
    # 8. DASHBOARD
    # ======================================

    if menu == "Dashboard":

        st.header("📊 Dataset Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Rows", f"{total_rows:,}")
        col2.metric("Total Columns", f"{total_columns:,}")
        col3.metric("Missing Values", f"{missing_values:,}")
        col4.metric("Duplicate Rows", f"{duplicate_rows:,}")

        st.divider()

        st.subheader("Dataset Preview")

        st.dataframe(
            df.head(10),
            width="stretch"
        )

        st.subheader("Column Information")

        info_df = pd.DataFrame({
            "Column Name": df.columns,
            "Data Type": df.dtypes.astype(str).values,
            "Missing Values": df.isnull().sum().values,
            "Unique Values": df.nunique().values
        })

        st.dataframe(
            info_df,
            width="stretch"
        )

        st.subheader("Column Categories")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Numerical Columns",
                len(numeric_columns)
            )

        with col2:
            st.metric(
                "Categorical Columns",
                len(categorical_columns)
            )


    # ======================================
    # 9. DATA PREVIEW
    # ======================================

    elif menu == "Data Preview":

        st.header("🔍 Dataset Preview")

        st.write(f"File Name: {filename}")

        st.write(
            f"Dataset Shape: {total_rows} rows × "
            f"{total_columns} columns"
        )

        st.dataframe(
            df,
            width="stretch",
            height=450
        )

        st.subheader("Column Names")

        st.write(list(df.columns))


    # ======================================
    # 10. STATISTICAL ANALYSIS
    # ======================================

    elif menu == "Statistical Analysis":

        st.header("📈 Statistical Analysis")

        st.subheader("Complete Statistical Summary")

        st.dataframe(
            df.describe(include="all").T,
            width="stretch"
        )

        if numeric_columns:

            st.subheader("Numerical Statistics")

            st.dataframe(
                df[numeric_columns].describe().T,
                width="stretch"
            )

        if categorical_columns:

            st.subheader("Categorical Statistics")

            st.dataframe(
                df[categorical_columns].describe().T,
                width="stretch"
            )

        st.subheader("Correlation Analysis")

        if len(numeric_columns) >= 2:

            correlation = df[numeric_columns].corr()

            st.dataframe(
                correlation.round(2),
                width="stretch"
            )

        else:
            st.info(
                "At least two numerical columns "
                "are required for correlation analysis."
            )


    # ======================================
    # 11. DATA VISUALIZATIONS
    # ======================================

    elif menu == "Visualizations":

        st.header("📊 Interactive Visualizations")

        chart_type = st.selectbox(
            "Choose Visualization Type",
            [
                "Histogram",
                "Box Plot",
                "Scatter Plot",
                "Bar Chart",
                "Pie Chart",
                "Correlation Heatmap"
            ]
        )

        if chart_type == "Histogram":

            if numeric_columns:

                column = st.selectbox(
                    "Select Numerical Column",
                    numeric_columns
                )

                fig = px.histogram(
                    df,
                    x=column,
                    title=f"Distribution of {column}",
                    color_discrete_sequence=["#2563eb"]
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:
                st.warning("No numerical columns found.")

        elif chart_type == "Box Plot":

            if numeric_columns:

                column = st.selectbox(
                    "Select Numerical Column",
                    numeric_columns
                )

                fig = px.box(
                    df,
                    y=column,
                    title=f"Box Plot of {column}",
                    points="outliers"
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:
                st.warning("No numerical columns found.")

        elif chart_type == "Scatter Plot":

            if len(numeric_columns) >= 2:

                col1, col2 = st.columns(2)

                with col1:
                    x_column = st.selectbox(
                        "Select X-axis",
                        numeric_columns
                    )

                with col2:
                    y_column = st.selectbox(
                        "Select Y-axis",
                        numeric_columns,
                        index=1
                    )

                fig = px.scatter(
                    df,
                    x=x_column,
                    y=y_column,
                    title=f"{x_column} vs {y_column}",
                    color_discrete_sequence=["#2563eb"]
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:
                st.warning(
                    "At least two numerical columns are required."
                )

        elif chart_type == "Bar Chart":

            if categorical_columns:

                column = st.selectbox(
                    "Select Categorical Column",
                    categorical_columns
                )

                counts = (
                    df[column]
                    .fillna("Missing")
                    .astype(str)
                    .value_counts()
                    .head(20)
                    .reset_index()
                )

                counts.columns = [column, "Count"]

                fig = px.bar(
                    counts,
                    x=column,
                    y="Count",
                    title=f"Category Distribution: {column}",
                    color="Count"
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:
                st.warning("No categorical columns found.")

        elif chart_type == "Pie Chart":

            if categorical_columns:

                column = st.selectbox(
                    "Select Categorical Column",
                    categorical_columns,
                    key="pie_column"
                )

                counts = (
                    df[column]
                    .fillna("Missing")
                    .astype(str)
                    .value_counts()
                    .head(10)
                    .reset_index()
                )

                counts.columns = [column, "Count"]

                fig = px.pie(
                    counts,
                    names=column,
                    values="Count",
                    title=f"Distribution of {column}"
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:
                st.warning("No categorical columns found.")

        elif chart_type == "Correlation Heatmap":

            if len(numeric_columns) >= 2:

                correlation = df[numeric_columns].corr()

                fig = px.imshow(
                    correlation,
                    text_auto=True,
                    color_continuous_scale="RdBu_r",
                    title="Feature Correlation Heatmap",
                    aspect="auto"
                )

                st.plotly_chart(
                    fig,
                    width="stretch"
                )

            else:
                st.warning(
                    "At least two numerical columns are required."
                )


    # ======================================
    # 12. DATA QUALITY ANALYSIS
    # ======================================

    elif menu == "Data Quality":

        st.header("🔍 Data Quality Analysis")

        st.subheader("Missing Value Analysis")

        missing_df = pd.DataFrame({
            "Column": df.columns,
            "Missing Values": df.isnull().sum().values,
            "Missing Percentage": (
                df.isnull().mean().values * 100
            ).round(2)
        })

        st.dataframe(
            missing_df,
            width="stretch"
        )

        st.subheader("Duplicate Records")

        st.metric(
            "Duplicate Rows Found",
            duplicate_rows
        )

        if duplicate_rows > 0:

            if st.button("Remove Duplicate Rows"):

                cleaned_df = df.drop_duplicates().copy()

                st.session_state.dataset = cleaned_df

                st.success("Duplicate rows removed successfully!")

                st.rerun()

        else:
            st.success("No duplicate rows found.")

        st.divider()

        st.subheader("Outlier Detection (IQR Method)")

        if numeric_columns:

            outlier_results = []

            for column in numeric_columns:

                values = df[column].dropna()

                if len(values) == 0:
                    continue

                q1 = values.quantile(0.25)
                q3 = values.quantile(0.75)

                iqr = q3 - q1

                lower_limit = q1 - 1.5 * iqr
                upper_limit = q3 + 1.5 * iqr

                outliers = (
                    (values < lower_limit) |
                    (values > upper_limit)
                ).sum()

                outlier_results.append({
                    "Column": column,
                    "Lower Limit": round(lower_limit, 2),
                    "Upper Limit": round(upper_limit, 2),
                    "Outliers": int(outliers)
                })

            st.dataframe(
                pd.DataFrame(outlier_results),
                width="stretch"
            )

        else:
            st.info("No numerical columns available.")

        st.divider()

        st.subheader("Download Dataset")

        csv_data = df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📥 Download CSV Dataset",
            data=csv_data,
            file_name="analyzed_dataset.csv",
            mime="text/csv"
        )


    # ======================================
    # 13. ANALYSIS HISTORY
    # ======================================

    elif menu == "Analysis History":

        st.header("🗄️ Analysis History")

        history = get_analysis_history()

        if history:

            history_df = pd.DataFrame(
                history,
                columns=[
                    "ID",
                    "Filename",
                    "Rows",
                    "Columns",
                    "Missing Values",
                    "Duplicates",
                    "Analysis Date"
                ]
            )

            st.dataframe(
                history_df,
                width="stretch"
            )

        else:

            st.info(
                "No analysis history found. "
                "Save an analysis to see it here."
            )


    # ======================================
    # 14. SAVE ANALYSIS TO DATABASE
    # ======================================

    st.divider()

    if st.button(
        "💾 Save Analysis to Database",
        type="primary"
    ):

        save_analysis(
            filename,
            total_rows,
            total_columns,
            missing_values,
            duplicate_rows
        )

        st.success(
            "Analysis successfully saved to SQLite database!"
        )

        st.rerun()


# ==========================================
# 15. EMPTY DASHBOARD
# ==========================================

else:

    st.info(
        "Please upload a CSV or Excel dataset "
        "to start your analysis."
    )

    st.subheader("Available Features")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📁 Dataset Upload")
        st.write("Upload CSV and Excel files.")

    with col2:
        st.markdown("### 📊 Data Analysis")
        st.write("Explore statistics and data quality.")

    with col3:
        st.markdown("### 📈 Visualizations")
        st.write("Create interactive charts and graphs.")


# ==========================================
# 16. FOOTER
# ==========================================

st.divider()

st.caption(
    "EDA Analytics Dashboard | "
    "Artificial Intelligence & Machine Learning Project"
)
