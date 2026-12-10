import pandas as pd
import numpy as np

# 1. Load the dataset 
df = pd.read_csv("StudentPerformanceFactors - StudentPerformanceFactors.csv")

print("First 10 Student Records")
print(df.head(10))
print()

# 2. Display the dataset information
print("Dataset Information")
df.info()
print()

# 3. handle missing values 
print("Missing Values Before Handling")
print(df.isnull().sum())
print()

# Fill missing values 
for col in df.columns:
    if df[col].isnull().sum() > 0:
        if df[col].dtype == "object" or df[col].dtype == "str":
            most_common = df[col].mode()[0]
            df[col] = df[col].fillna(most_common)
        else:
            df[col] = df[col].fillna(df[col].median())

print("Missing Values After Handling")
print(df.isnull().sum())
print()


exam_scores = df["Exam_Score"].to_numpy()

mean_score = np.mean(exam_scores)
median_score = np.median(exam_scores)
std_score = np.std(exam_scores)
above_80_count = np.sum(exam_scores > 80)

print("Exam_Score Statistics")
print(f"Mean Exam Score: {mean_score:.2f}")
print(f"Median Exam Score: {median_score:.2f}")
print(f"Standard Deviation of Exam Score: {std_score:.2f}")
print(f"Number of students scoring above 80: {above_80_count}")
print()

# 5. Create new columns

df["Study_Efficiency"] = df["Exam_Score"] / df["Hours_Studied"]


def get_performance_category(score):
    if score >= 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    else:
        return "Needs Improvement"


df["Performance_Category"] = df["Exam_Score"].apply(get_performance_category)

print("First 10 Rows with New Columns")
print(df[["Hours_Studied", "Exam_Score", "Study_Efficiency", "Performance_Category"]].head(10))
print()


print(df["Performance_Category"].value_counts())
