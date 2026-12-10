import io
import sqlite3
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Student Performance App", layout="wide")

DB_NAME = "student_perfomance.db"
CSV_FILE = "StudentPerformanceFactors - StudentPerformanceFactors.csv"


def get_connection():
    return sqlite3.connect(DB_NAME)


def init_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            Age INTEGER DEFAULT 18,
            Hours_Studied INTEGER,
            Attendance INTEGER,
            Parental_Involvement TEXT,
            Access_to_Resources TEXT,
            Extracurricular_Activities TEXT,
            Sleep_Hours INTEGER,
            Previous_Scores INTEGER,
            Motivation_Level TEXT,
            Internet_Access TEXT,
            Tutoring_Sessions INTEGER,
            Family_Income TEXT,
            Teacher_Quality TEXT,
            School_Type TEXT,
            Peer_Influence TEXT,
            Physical_Activity INTEGER,
            Learning_Disabilities TEXT,
            Parental_Education_Level TEXT,
            Distance_from_Home TEXT,
            Gender TEXT,
            Exam_Score INTEGER
        )
    """)
    conn.commit()

    # Insert CSV data into SQLite only if the table is empty
    cursor.execute("SELECT COUNT(*) FROM student")
    row_count = cursor.fetchone()[0]

    if row_count == 0:
        csv_df = pd.read_csv(CSV_FILE)
        for col in ["Teacher_Quality", "Parental_Education_Level", "Distance_from_Home"]:
            csv_df[col] = csv_df[col].fillna(csv_df[col].mode()[0])
        csv_df["Age"] = 18

        for index, row in csv_df.iterrows():
            cursor.execute(
                """
                INSERT INTO student (
                    Age, Hours_Studied, Attendance, Parental_Involvement,
                    Access_to_Resources, Extracurricular_Activities, Sleep_Hours,
                    Previous_Scores, Motivation_Level, Internet_Access,
                    Tutoring_Sessions, Family_Income, Teacher_Quality,
                    School_Type, Peer_Influence, Physical_Activity,
                    Learning_Disabilities, Parental_Education_Level,
                    Distance_from_Home, Gender, Exam_Score
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    int(row["Age"]),
                    int(row["Hours_Studied"]),
                    int(row["Attendance"]),
                    row["Parental_Involvement"],
                    row["Access_to_Resources"],
                    row["Extracurricular_Activities"],
                    int(row["Sleep_Hours"]),
                    int(row["Previous_Scores"]),
                    row["Motivation_Level"],
                    row["Internet_Access"],
                    int(row["Tutoring_Sessions"]),
                    row["Family_Income"],
                    row["Teacher_Quality"],
                    row["School_Type"],
                    row["Peer_Influence"],
                    int(row["Physical_Activity"]),
                    row["Learning_Disabilities"],
                    row["Parental_Education_Level"],
                    row["Distance_from_Home"],
                    row["Gender"],
                    int(row["Exam_Score"]),
                ),
            )
        conn.commit()

    conn.close()


def load_data():
    conn = get_connection()
    data = pd.read_sql_query("SELECT * FROM student", conn)
    conn.close()
    return data


def get_performance(score):
    if score >= 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    else:
        return "Needs Improvement"


# Initialize SQLite database and load live data
init_database()
df = load_data()

# Create new columns: Study_Efficiency and Performance_Category
df["Study_Efficiency"] = df["Exam_Score"] / df["Hours_Studied"]
df["Performance_Category"] = df["Exam_Score"].apply(get_performance)

st.title("Student Performance Analysis & Management System")

# Sidebar filters (for Dashboard)
st.sidebar.header("Filter Students (Dashboard)")

gender_options = df["Gender"].dropna().unique().tolist()
selected_gender = st.sidebar.multiselect("Gender", gender_options, default=gender_options)

parental_options = df["Parental_Involvement"].dropna().unique().tolist()
selected_parental = st.sidebar.multiselect("Parental Involvement", parental_options, default=parental_options)

resource_options = df["Access_to_Resources"].dropna().unique().tolist()
selected_resources = st.sidebar.multiselect("Access to Resources", resource_options, default=resource_options)

motivation_options = df["Motivation_Level"].dropna().unique().tolist()
selected_motivation = st.sidebar.multiselect("Motivation Level", motivation_options, default=motivation_options)

filtered_df = df[
    (df["Gender"].isin(selected_gender))
    & (df["Parental_Involvement"].isin(selected_parental))
    & (df["Access_to_Resources"].isin(selected_resources))
    & (df["Motivation_Level"].isin(selected_motivation))
]

tab1, tab2, tab3 = st.tabs([
    "1. Data Analysis & NumPy",
    "2. Interactive Dashboard",
    "3. Manage Students (SQLite)",
])

# -------------------- MODULE 1: DATA ANALYSIS & NUMPY --------------------
with tab1:
    raw_df = pd.read_csv(CSV_FILE)

    st.subheader("First 10 Student Records")
    st.dataframe(raw_df.head(10), width="stretch")

    st.subheader("Dataset Information")
    buffer = io.StringIO()
    raw_df.info(buf=buffer)
    st.text(buffer.getvalue())

    st.subheader("Missing Values (Before vs After Handling)")
    miss_col1, miss_col2 = st.columns(2)
    with miss_col1:
        st.write("**Before Handling (Raw CSV)**")
        st.dataframe(raw_df.isnull().sum().reset_index(name="Missing Count").rename(columns={"index": "Column"}))
    with miss_col2:
        st.write("**After Handling (Filled with Mode)**")
        st.dataframe(df.isnull().sum().reset_index(name="Missing Count").rename(columns={"index": "Column"}))

    st.subheader("Exam Score Statistics (using NumPy)")
    exam_scores = df["Exam_Score"].to_numpy()
    mean_score = np.mean(exam_scores)
    median_score = np.median(exam_scores)
    std_score = np.std(exam_scores)
    above_80_count = int(np.sum(exam_scores > 80))

    stat1, stat2, stat3, stat4 = st.columns(4)
    stat1.metric("Mean Exam Score", f"{mean_score:.2f}")
    stat2.metric("Median Exam Score", f"{median_score:.2f}")
    stat3.metric("Standard Deviation", f"{std_score:.2f}")
    stat4.metric("Students Scoring > 80", above_80_count)

    st.subheader("New Columns: Study_Efficiency & Performance_Category")
    st.dataframe(
        df[["student_id", "Hours_Studied", "Exam_Score", "Study_Efficiency", "Performance_Category"]].head(10),
        width="stretch",
    )

# -------------------- MODULE 2: INTERACTIVE DASHBOARD --------------------
with tab2:
    if filtered_df.empty:
        st.warning("No student records match the selected filters.")
    else:
        st.subheader("Overall Student Statistics")
        col1, col2, col3 = st.columns(3)

        avg_exam = filtered_df["Exam_Score"].mean()
        avg_attendance = filtered_df["Attendance"].mean()
        avg_hours = filtered_df["Hours_Studied"].mean()

        col1.metric("Average Exam Score", f"{avg_exam:.2f}")
        col2.metric("Average Attendance", f"{avg_attendance:.2f}%")
        col3.metric("Average Study Hours", f"{avg_hours:.2f}")

        st.subheader("Visualizations")
        row1_col1, row1_col2 = st.columns(2)

        with row1_col1:
            st.write("**Average Exam Score by Gender**")
            gender_avg = filtered_df.groupby("Gender")["Exam_Score"].mean()
            fig1, ax1 = plt.subplots()
            ax1.bar(gender_avg.index, gender_avg.values, color=["skyblue", "lightcoral"])
            ax1.set_xlabel("Gender")
            ax1.set_ylabel("Average Exam Score")
            ax1.set_title("Average Exam Score by Gender")
            st.pyplot(fig1)
            plt.close(fig1)

        with row1_col2:
            st.write("**Distribution Across Performance Categories**")
            perf_counts = filtered_df["Performance_Category"].value_counts()
            total = perf_counts.sum()
            legend_labels = [
                f"{cat} ({count / total * 100:.1f}%)"
                for cat, count in perf_counts.items()
            ]
            fig2, ax2 = plt.subplots(figsize=(6, 4), dpi=150)
            ax2.pie(perf_counts.values, startangle=90)
            ax2.legend(
                legend_labels,
                title="Category",
                loc="center left",
                bbox_to_anchor=(1, 0.5),
            )
            ax2.set_title("Performance Category Distribution")
            fig2.tight_layout()
            st.pyplot(fig2)
            plt.close(fig2)

        row2_col1, row2_col2 = st.columns(2)

        with row2_col1:
            st.write("**Distribution of Exam Scores**")
            fig3, ax3 = plt.subplots()
            ax3.hist(filtered_df["Exam_Score"], bins=15, color="mediumseagreen", edgecolor="black")
            ax3.set_xlabel("Exam Score")
            ax3.set_ylabel("Number of Students")
            ax3.set_title("Histogram of Exam Scores")
            st.pyplot(fig3)
            plt.close(fig3)

        with row2_col2:
            st.write("**Hours Studied vs Exam Score**")
            fig4, ax4 = plt.subplots()
            ax4.scatter(filtered_df["Hours_Studied"], filtered_df["Exam_Score"], alpha=0.5, color="purple")
            ax4.set_xlabel("Hours Studied")
            ax4.set_ylabel("Exam Score")
            ax4.set_title("Hours Studied vs Exam Score")
            st.pyplot(fig4)
            plt.close(fig4)

        st.subheader("Average Exam Score by Parental Involvement")
        summary_table = (
            filtered_df.groupby("Parental_Involvement")["Exam_Score"]
            .mean()
            .reset_index()
        )
        summary_table.columns = ["Parental Involvement", "Average Exam Score"]
        summary_table["Average Exam Score"] = summary_table["Average Exam Score"].round(2)
        st.table(summary_table)

        st.subheader("Download Filtered Data")
        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Filtered Records (CSV)",
            data=csv_data,
            file_name="filtered_student_records.csv",
            mime="text/csv",
        )

# -------------------- MODULE 3: SQLITE CRUD & SEARCH --------------------
with tab3:
    st.subheader("Search Student by ID")
    search_id = st.number_input("Enter Student ID", min_value=1, step=1, key="search_id")
    if st.button("Search Student"):
        conn = get_connection()
        search_result = pd.read_sql_query(
            "SELECT * FROM student WHERE student_id = ?", conn, params=(search_id,)
        )
        conn.close()
        if search_result.empty:
            st.warning(f"No student found with ID {search_id}.")
        else:
            st.dataframe(search_result)

    st.divider()

    col_add, col_update, col_delete = st.columns(3)

    # Create: Add a new student record
    with col_add:
        st.subheader("Add New Student")

        with st.form("add_student_form"):
            new_gender = st.selectbox("Gender", ["Male", "Female"])
            new_age = st.number_input("Age", min_value=5, max_value=100, value=18)
            new_hours = st.number_input("Hours Studied", min_value=0, max_value=100, value=20)
            new_attendance = st.number_input("Attendance (%)", min_value=0, max_value=100, value=85)
            new_score = st.number_input("Exam Score", min_value=0, max_value=100, value=75)
            new_parental = st.selectbox("Parental Involvement", ["Low", "Medium", "High"], index=1)
            new_resources = st.selectbox("Access to Resources", ["Low", "Medium", "High"], index=1)
            new_motivation = st.selectbox("Motivation Level", ["Low", "Medium", "High"], index=1)

            add_submitted = st.form_submit_button("Add Student")
            if add_submitted:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT INTO student (
                        Gender, Age, Hours_Studied, Attendance, Exam_Score,
                        Parental_Involvement, Access_to_Resources, Motivation_Level
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        new_gender,
                        new_age,
                        new_hours,
                        new_attendance,
                        new_score,
                        new_parental,
                        new_resources,
                        new_motivation,
                    ),
                )
                conn.commit()
                new_id = cursor.lastrowid
                conn.close()
                st.session_state["added_id"] = new_id
                st.rerun()

        if "added_id" in st.session_state:
            st.success(f"Student added! Student ID: {st.session_state['added_id']}")
            del st.session_state["added_id"]

    # Update: Modify student details using student_id
    with col_update:
        st.subheader("Update Student")
        with st.form("update_student_form"):
            upd_id = st.number_input("Student ID to Update", min_value=1, step=1)
            upd_gender = st.selectbox("New Gender", ["Male", "Female"])
            upd_age = st.number_input("New Age", min_value=5, max_value=100, value=18)
            upd_hours = st.number_input("New Hours Studied", min_value=0, max_value=100, value=20)
            upd_attendance = st.number_input("New Attendance (%)", min_value=0, max_value=100, value=85)
            upd_score = st.number_input("New Exam Score", min_value=0, max_value=100, value=75)

            upd_submitted = st.form_submit_button("Update Student")
            if upd_submitted:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT 1 FROM student WHERE student_id = ?", (upd_id,))
                if cursor.fetchone() is None:
                    conn.close()
                    st.error(f"Student ID {upd_id} not found.")
                else:
                    cursor.execute(
                        """
                        UPDATE student
                        SET Gender = ?, Age = ?, Hours_Studied = ?, Attendance = ?, Exam_Score = ?
                        WHERE student_id = ?
                        """,
                        (upd_gender, upd_age, upd_hours, upd_attendance, upd_score, upd_id),
                    )
                    conn.commit()
                    conn.close()
                    st.success(f"Student ID {upd_id} updated successfully!")
                    st.rerun()

    # Delete: Delete a student record using student_id
    with col_delete:
        st.subheader("Delete Student")
        with st.form("delete_student_form"):
            del_id = st.number_input("Student ID to Delete", min_value=1, step=1)
            del_submitted = st.form_submit_button("Delete Student")
            if del_submitted:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT 1 FROM student WHERE student_id = ?", (del_id,))
                if cursor.fetchone() is None:
                    conn.close()
                    st.error(f"Student ID {del_id} not found.")
                else:
                    cursor.execute("DELETE FROM student WHERE student_id = ?", (del_id,))
                    conn.commit()
                    conn.close()
                    st.success(f"Student ID {del_id} deleted successfully!")
                    st.rerun()

    st.divider()

    # Read: Display student records retrieved from SQLite
    st.subheader("Student Records (from SQLite Database)")
    st.write(f"Total records in database: {len(df)}")
    st.dataframe(df.sort_values("student_id", ascending=False), width="stretch")
