# print("Dataset shape",df.shape)
# print("Columns names",df.columns.tolist())
# print(df.head())
# print("Missing values",df.isnull().sum())
# print(df.describe)


# print("Duplicate rows",df["track_id"].duplicated().sum())
# print("Duplicate songs:",df.duplicated(subset=["track_name","artists"]).sum())
# print(df.info())


import pandas as pd
df=pd.read_csv("data/cleaned_songs.csv")
cleaned_df=df.copy()

cleaned_df.dropna(subset=["artists","track_name"], inplace=True)

cleaned_df["album_name"]=cleaned_df["album_name"].fillna("unknown")

cleaned_df.drop(columns=["Unnamed: 0"], errors="ignore", inplace=True)
text_columns=["artists", "album_name", "track_name", "track_genre"]

for col in text_columns:
    cleaned_df[col]=cleaned_df[col].astype(str).str.strip()

print("clean dataset shape",cleaned_df.shape)

print("remaining missing values:",cleaned_df.isnull().sum())

cleaned_df.to_csv(
    "data/cleaned_songs.csv",
    index=False
)

print("\nTotal unique genres:",cleaned_df["track_genre"].nunique())
print("\nAvailable Gnere", sorted(cleaned_df["track_genre"]))

print("Top 20 genre")
print(cleaned_df["track_genre"].value_counts().head(20))

indian_keywords=["indian", "bollywood", "hindi",
    "punjabi", "bengali", "bhangra",
    "filmi", "desi"]

indian_genre=cleaned_df[
    cleaned_df["track_genre"].str.lower().apply(
        lambda genre: any(
            keyword in genre
            for keyword in indian_keywords

        )
    )
]
print("\n Potential Indian music genres")
print( indian_genre["track_genre"].value_counts())

print("Some indian music tracks:")
print(
    indian_genre[
        ["track_name","artists","track_genre"]
    ].head(30).to_string(index=False)
)

cleaned_df["language"]="unknown"
language_file="data/language_overrides.csv"
language_df = pd.read_csv(language_file)
required_columns = {"track_id", "language"}

if not required_columns.issubset(language_df.columns):
    raise ValueError(
        "LANGUAGE_OVERRIDES MUST CONTAIN TRACK_ID AND LANGUAGES COLUMNS"
    )

language_df=language_df.dropna(subset=["track_id","language"])

language_df["track_id"]=language_df["track_id"].astype(str).str.strip()
language_df["language"]=language_df["language"].astype(str).str.strip()

language_df=language_df.drop_duplicates(subset=["track_id"],keep="last")

language_mapping=dict(
    zip(language_df["track_id"],language_df["language"])
)

cleaned_df["language"]=(
    cleaned_df["track_id"]
    .astype(str)
    .str.strip()
    .map(language_mapping)
    .fillna("Unknown")
)

print("Lnaguage Distribution")
print(cleaned_df["language"].value_counts())

print("total songs:",len(cleaned_df))

