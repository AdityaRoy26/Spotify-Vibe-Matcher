import pandas as pd
import re 
from difflib import SequenceMatcher
from pathlib import Path

BASE_DIR=Path(__file__).resolve().parent.parent

INPUT_FILE=BASE_DIR/"data"/"musicbrainz_candidates.csv"
OUTPUT_FILE=BASE_DIR/"data"/"musicbrainz_review.csv"

candidates_df=pd.read_csv(INPUT_FILE)
print("\nCSV COLUMN NAMES:")
print(candidates_df.columns.tolist())

print("\nRAW MUSICBRAINZ SCORES:")
print(candidates_df["mb_score"])

print("\nFIRST TWO CANDIDATES:")
print(
    candidates_df[
        ["track_name", "mb_score", "mb_language_code"]
    ].head(2)
)
print("Total candidates records:",len(candidates_df ))

def normalization_text(text):
    if pd.isna(text):
        return ""
    text=str(text).casefold()
    text=re.sub(r"[^\w\s]"," ",text)
    text=re.sub(r"\s+"," ",text).strip()

    return text

def claculate_similarity(vlaue1,value2):
    value1=normalization_text(vlaue1)
    value2=normalization_text(value2)

    if not value1 or not value2:
        return 0.0
    return round(
        SequenceMatcher(None,value1,value2).ratio()*100,
        2
    )

review_results=[]

for _, row in candidates_df.iterrows():
    print("\nDEBUGGING SCORE")
    print("Track:", row.get("track_name"))
    print("Original score:", row.get("mb_score"))

    mb_score = pd.to_numeric(
        row.get("mb_score"),
        errors="coerce"
    )

    print("Converted score:", mb_score)

    album_similarity=claculate_similarity(
        row.get("album_name"),
        row.get("mb_release_title")
    )
    artist_similarity=claculate_similarity(
        row.get("artists"),
        row.get("mb_artist_credit")
    )
    
    # mb_score=pd.to_numeric(
    #     row.get("mb_Score"),
    #     errors="coerce"
    # )

    language_code=row.get("mb_language_code")

    if pd.isna(language_code):
        language_code="Unknown"
    if pd.isna(row.get("mb_release_id")):
        match_status=row.get(
            "lookup_status",
            "no_candidates"
        )
        validation_status="no_candidate"
    else:
        match_status="candidate_found"

        if(
            album_similarity>=90
            and artist_similarity>=90
            and pd.notna(mb_score)
            and mb_score>=90
        ):
            validation_status="strong_candidate"
        else:
            validation_status="manual_review"
    review_results.append({
        "track_id": row.get("track_id"),
        "track_name": row.get("track_name"),
        "artists": row.get("artists"),
        "album_name": row.get("album_name"),

        "mb_release_id": row.get("mb_release_id"),
        "mb_release_title": row.get("mb_release_title"),
        "mb_artist_credit": row.get("mb_artist_credit"),

        "album_similarity": album_similarity,
        "artist_similarity": artist_similarity,

        "mb_score": mb_score,
        "mb_language_code": language_code,

        "match_status": match_status,
        "validation_status": validation_status
    })

review_df=pd.DataFrame(review_results)

review_df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\n================================")
print("VALIDATION COMPLETE")
print("================================")

print("\nValidation Distribution:")

print(
    review_df["validation_status"].value_counts()
)

print("\nReview Results:")

print(
    review_df.to_string(index=False)
)

print("\nSaved to:", OUTPUT_FILE)
