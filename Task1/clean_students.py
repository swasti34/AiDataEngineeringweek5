import pandas as pd

# -----------------------------
# LOAD CSV
# -----------------------------
df = pd.read_csv("messy_students.csv")

print("===== ORIGINAL DATA =====")
print(df)

# -----------------------------
# SHOW PROBLEMS
# -----------------------------
print("\n===== INFO =====")
print(df.info())

print("\n===== NULL VALUES =====")
print(df.isnull().sum())

# Store original row count
before_rows = len(df)

# -----------------------------
# 1. REMOVE NULLS
# -----------------------------
df = df.dropna(subset=["name", "score"])

# -----------------------------
# 2. REMOVE DUPLICATES
# -----------------------------
df = df.drop_duplicates()

# -----------------------------
# 3. FIX NAME CASING
# -----------------------------
df["name"] = df["name"].str.title()

# -----------------------------
# 4. REMOVE EXTRA SPACES
# -----------------------------
df["name"] = df["name"].str.strip()

# -----------------------------
# 5. FIX SCORE DATA TYPE
# -----------------------------
df["score"] = pd.to_numeric(df["score"], errors="coerce")

# Remove rows where score became NaN
df = df.dropna(subset=["score"])

# -----------------------------
# 6. REMOVE INVALID SCORES
# -----------------------------
df = df[(df["score"] >= 0) & (df["score"] <= 100)]

# -----------------------------
# ADD GRADE COLUMN
# -----------------------------
def add_grade(score):
    if score >= 90:
        return "A"
    elif score >= 75:
        return "B"
    elif score >= 50:
        return "C"
    else:
        return "F"

df["grade"] = df["score"].apply(add_grade)

# -----------------------------
# SAVE CLEANED CSV
# -----------------------------
df.to_csv("clean_students.csv", index=False)

# -----------------------------
# FINAL REPORT
# -----------------------------
after_rows = len(df)

print("\n===== CLEANED DATA =====")
print(df)

print("\n===== CLEANING REPORT =====")
print(f"Rows before cleaning: {before_rows}")
print(f"Rows after cleaning : {after_rows}")
print(f"Rows removed         : {before_rows - after_rows}")

print("\nCleaned file saved as clean_students.csv")