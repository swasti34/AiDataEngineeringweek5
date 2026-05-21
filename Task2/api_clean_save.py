import requests
import pandas as pd
import sqlite3

# =========================================
# 1. EXTRACT DATA FROM API
# =========================================

url = "https://jsonplaceholder.typicode.com/posts"

response = requests.get(url)

# Convert API response to JSON
data = response.json()

print("===== FIRST 2 POSTS =====")
print(data[:2])

# =========================================
# 2. LOAD INTO PANDAS DATAFRAME
# =========================================

df = pd.DataFrame(data)

print("\n===== ORIGINAL DATA =====")
print(df.head())

# =========================================
# 3. KEEP ONLY REQUIRED COLUMNS
# =========================================

df = df[["userId", "id", "title", "body"]]

# =========================================
# 4. ADD WORD COUNT COLUMN
# =========================================

df["word_count"] = df["title"].str.split().str.len()

# =========================================
# 5. FILTER POSTS
# Keep only titles with >= 4 words
# =========================================

df = df[df["word_count"] >= 4]

# =========================================
# 6. STANDARDIZE DATA
# =========================================

# Convert title to Title Case
df["title"] = df["title"].str.title()

# Remove extra whitespace from body
df["body"] = df["body"].str.strip()

# =========================================
# 7. SAVE TO CSV
# =========================================

df.to_csv("clean_posts.csv", index=False)

print("\nCSV file saved as clean_posts.csv")

# =========================================
# 8. SAVE TO SQLITE DATABASE
# =========================================

conn = sqlite3.connect("posts.db")

df.to_sql("posts", conn, if_exists="replace", index=False)

conn.close()

print("SQLite database saved as posts.db")

# =========================================
# 9. PRINT SUMMARY
# =========================================

print("\n===== SUMMARY =====")

print(f"Total posts fetched: {len(data)}")
print(f"Posts after filter : {len(df)}")

# Top 3 users by post count
top_users = df["userId"].value_counts().head(3)

print("\nTop 3 users by post count:")
print(top_users)

# =========================================
# 10. SHOW FINAL CLEANED DATA
# =========================================

print("\n===== CLEANED DATA =====")
print(df.head())