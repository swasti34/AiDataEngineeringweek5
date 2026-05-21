import pandas as pd

# Step 1: Load clean_students.csv
df = pd.read_csv("clean_students.csv")


# Step 2: Add grade column
def assign_grade(score):
    if score >= 90:
        return 'A'
    elif score >= 75:
        return 'B'
    elif score >= 60:
        return 'C'
    elif score >= 50:
        return 'D'
    else:
        return 'F'

df['grade'] = df['score'].apply(assign_grade)


# Step 3: Add passed column
df['passed'] = df['score'].apply(lambda x: x >= 50)


# Step 4: Add score_category column
def score_category(score):
    if score >= 80:
        return 'High'
    elif score >= 50:
        return 'Medium'
    else:
        return 'Low'

df['score_category'] = df['score'].apply(score_category)


# Step 5: Add rank column
df['rank'] = df['score'].rank(ascending=False, method='min')


# Step 6: Group by grade
summary = df.groupby('grade')['score'].agg(
    count='count',
    mean='mean',
    min='min',
    max='max'
)

print("\nGrade Summary:")
print(summary)


# Step 7: Sort by rank and reset index
df = df.sort_values(by='rank').reset_index(drop=True)


# Step 8: Save enriched data
df.to_csv("enriched_students.csv", index=False)

print("\nTop 5 Ranked Students:")
print(df.head(5))