import os
import pandas as pd
from difflib import get_close_matches
import math

# 🎯 Auto-find CSVs in current folder
def find_csv(possible_names):
    for file in os.listdir():
        for name in possible_names:
            if file.lower().startswith(name.lower()) and file.lower().endswith(".csv"):
                return os.path.abspath(file)
    return None

# 📂 Locate files
telugu_path = find_csv(["telugu"])
english_path = find_csv(["english"])
hindi_path = find_csv(["hindi"])

missing = []
if not telugu_path:
    missing.append("Telugu")
if not english_path:
    missing.append("English")
if not hindi_path:
    missing.append("Hindi")

if missing:
    print("❌ Telugu dataset not found in project folder!")
    print("❌ English dataset not found in project folder!")
    print("❌ Hindi dataset not found in project folder!")
    print("\n⚠️ Please make sure your files are in the same folder as movie_recommender.py")
    print("Example:\nC:\\projects\\movie-recommender\\telugu.csv\nC:\\projects\\movie-recommender\\english.csv\nC:\\projects\\movie-recommender\\hindi.csv")
    exit()

# 📥 Load datasets
telugu_df = pd.read_csv(telugu_path, low_memory=False)
english_df = pd.read_csv(english_path, low_memory=False)
hindi_df = pd.read_csv(hindi_path, low_memory=False)

# 🧹 Clean data
def clean_df(df):
    df.columns = df.columns.str.strip().str.title()
    df = df.dropna(subset=["Name"])
    df["Name"] = df["Name"].astype(str).str.strip()
    df["Year"] = pd.to_numeric(df["Year"], errors='coerce')
    df = df.dropna(subset=["Year"])
    return df

telugu_df = clean_df(telugu_df)
english_df = clean_df(english_df)
hindi_df = clean_df(hindi_df)

# 🕒 Safe year range
def safe_year_range(df):
    if df.empty or df["Year"].dropna().empty:
        return "Unknown"
    min_y, max_y = df["Year"].min(), df["Year"].max()
    if math.isnan(min_y) or math.isnan(max_y):
        return "Unknown"
    return f"{int(min_y)}–{int(max_y)}"

telugu_years = safe_year_range(telugu_df)
english_years = safe_year_range(english_df)
hindi_years = safe_year_range(hindi_df)

# 🎬 Header
print("\n🎬 Welcome to Movie Recommendation System 🎬\n")

# 🧠 Inputs
movie_name = input("Enter the movie name: ").strip()
language = input(f"Enter the language (English / Telugu / Hindi): ").strip().capitalize()
year_input = input(f"Enter the year (English {english_years} / Telugu {telugu_years} / Hindi {hindi_years}): ").strip()

# 🗂 Select dataset
if language == "Telugu":
    df = telugu_df
elif language == "English":
    df = english_df
elif language == "Hindi":
    df = hindi_df
else:
    print("❌ Invalid language selection.")
    exit()

if df.empty:
    print(f"❌ File not found for {language} movies")
    exit()

# 🎥 Recommendation logic
movie_list = df["Name"].dropna().astype(str).tolist()
match = get_close_matches(movie_name, movie_list, n=1, cutoff=0.6)

if not match:
    print(f"❌ Movie '{movie_name}' not found in {language} dataset.")
else:
    matched_movie = match[0]
    idx = df[df["Name"] == matched_movie].index[0]
    start = max(0, idx - 2)
    end = min(len(df), idx + 3)
    recs = df.iloc[start:end]["Name"].tolist()

    # 🚫 Remove the entered movie from recommendations
    recs = [m for m in recs if m.lower() != matched_movie.lower()]

    if not recs:
        print(f"⚠️ No recommendations found near '{matched_movie}'.")
    else:
        print("\n🌟 Recommended Movies 🌟\n")
        emojis = ["🎞️", "🎥", "💫", "💥", "🌟"]
        for i, m in enumerate(recs, start=1):
            print(f"{i}. {emojis[(i-1)%len(emojis)]} {m} ({language})")
