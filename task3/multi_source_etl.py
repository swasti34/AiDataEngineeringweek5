import requests
import pandas as pd
import sqlite3

# =========================================
# 1. FETCH USERS DATA
# =========================================

users_url = "https://jsonplaceholder.typicode.com/users"

users_response = requests.get(users_url)

users_data = users_response.json()

# =========================================
# 2. FETCH POSTS DATA
# =========================================

posts_url = "https://jsonplaceholder.typicode.com/posts"

posts_response = requests.get(posts_url)

posts_data = posts_response.json()

# =========================================
# 3. CREATE DATAFRAMES
# =========================================

df_users = pd.DataFrame(users_data)

df_posts = pd.DataFrame(posts_data)

print("===== USERS DATA =====")
print(df_users.head())

print("\n===== POSTS DATA =====")
print(df_posts.head())

# =========================================
# 4. KEEP REQUIRED USER COLUMNS
# Need: id, name, email, city
# =========================================

# Normalize nested address column
address_df = pd.json_normalize(df_users["address"])

# Add city column to users dataframe
df_users["city"] = address_df["city"]

# Keep only required columns
df_users = df_users[["id", "name", "email", "city"]]

# =========================================
# 5. KEEP REQUIRED POST COLUMNS
# =========================================

df_posts = df_posts[["userId", "title"]]

# Rename userId → id for merging
df_posts = df_posts.rename(columns={"userId": "id"})

# =========================================
# 6. COUNT POSTS PER USER
# =========================================

post_counts = df_posts.groupby("id").size().reset_index(name="post_count")

# Merge post counts into users dataframe
df_users = pd.merge(df_users, post_counts, on="id")

# =========================================
# 7. MERGE USERS + POSTS
# =========================================

merged_df = pd.merge(df_users, df_posts, on="id")

# =========================================
# 8. CLEAN DATA
# =========================================

# Lowercase email
merged_df["email"] = merged_df["email"].str.lower()

# Remove extra spaces
merged_df["name"] = merged_df["name"].str.strip()
merged_df["city"] = merged_df["city"].str.strip()

# Drop null values
merged_df = merged_df.dropna()

# =========================================
# 9. SAVE TO CSV
# =========================================

merged_df.to_csv("merged_data.csv", index=False)

print("\nCSV saved as merged_data.csv")

# =========================================
# 10. SAVE TO SQLITE DATABASE
# =========================================

conn = sqlite3.connect("merged.db")

merged_df.to_sql("merged_users_posts", conn, if_exists="replace", index=False)

conn.close()

print("SQLite database saved as merged.db")

# =========================================
# 11. PRINT TOP 3 MOST ACTIVE USERS
# =========================================

top_users = (
    merged_df[["name", "post_count"]]
    .drop_duplicates()
    .sort_values(by="post_count", ascending=False)
    .head(3)
)

print("\n===== TOP 3 MOST ACTIVE USERS =====")
print(top_users)

# =========================================
# 12. SHOW FINAL MERGED DATA
# =========================================

print("\n===== MERGED DATA =====")
print(merged_df.head())