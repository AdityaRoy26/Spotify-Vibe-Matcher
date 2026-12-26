import pandas as pd
import re 
from difflib import SequenceMatcher
from pathlib import Path

BASE_DIR=Path(__file__).resolve().parent.parent

INPUT_FILE=BASE_DIR/"data"/"musicbrainz_candidates.csv"
OUTPUT_FILE=BASE_DIR/"data"/"musicbrainz_review.csv"

candidates_df=pd.read_csv(INPUT_FILE)
print("Total candidates records:",len(candidates_df ))

def normalization_text(text):
    if pd.isna(text):
        return ""
    text=str(text).casefold()
    text=re.sub(r"[^\w\s]"," ",text)
    text=re.sub(r"\s+"," ",text).strip()

    return text