import pandas as pd
import requests
import time
import os

BASE_URL="https://musicbrainz.org/ws/2/release/"
HEADERS={"User-Agent": "SpotifyVibeRecommender/0.1 (educational project)"}

df=pd.read_csv("data/cleaned_songs.csv")
sample_df=(
    df[["track_id","track_name","artists","album_name"]]
    .drop_duplicates(subset=["album_name","artists"])
    .head(5)
)

print("Testing Musicbarainz with 5 unique albums...")

def escape_lucene_phrase(value):
    value=str(value)

    value=value.replace("\\","\\\\")
    value=value.replace('"','\\"')
    return f'"{value}"'

def search_musicbrainz(album,artist):
    query=(
        f"release:{escape_lucene_phrase(album)}"
        f"AND artist:{escape_lucene_phrase(artist)}"
    )
    params={
        "query":query,
        "fmt":"json",
        "limit":5
    }
    response=requests.get(
        BASE_URL,
        params=params,
        headers=HEADERS,
        timeout=20
    )
    response.raise_for_status()
    return response.json()

result=[]

for index,row in sample_df.iterrows():
    album=row["album_name"]
    artist=row["artists"]
    print(f"\n searching: {album}-{artist}")

    try:
        data=search_musicbrainz(album,artist)
        releases=data.get("releases",[])
        if not releases:
            print("no matching release found")

            result.append({
                "track_id": row["track_id"],
                "track_name": row["track_name"],
                "artists": artist,
                "album_name": album,
                "lookup_status":"no match"
            })
        for release in releases:
            artist_credits=release.get(
                "artist-credit",[]
            )
            matched_artists=[]

            for credit in artist_credits:
                if isinstance(credit,dict):
                    artist_info=credit.get("artist",{})
                    name=artist_info.get("name")
                    if name:
                        matched_artists.append(name)
            artist_name=", ".join(matched_artists)
            text_info=release.get(
                "text-representation",{}
            )

            language_code=text_info.get("language")
            script_code=text_info.get("script")
            result.append({
                "track_id":row["track_id"],
                "track_name":row["track_name"],
                "artists":artist,
                "album_name":album,

                "mb_release_id":release.get("id"),
                "mb_release_title":release.get("title"),
                "mb_artist_credit":artist_name,

                "mb_score":release.get("score"),
                "mb_language_code":language_code,
                "mb_script":script_code,

                "lookup_status":"candidate_needs_review"
            })
        print(f"Candidates found:{len(release)}")
    except requests.RequestException as error:
        print("API request failed",error)
        result.append({
            "track_id":row["track_id"],
            "track_name":row["track_name"],
            "artists":artist,
            "album_name":album,
            "lookup_status":"request_failed"
        })

        time.sleep(1.1)

result_df=pd.DataFrame(result)
os.makedirs("data",exist_ok=True)
result_df.to_csv("data/musicbrainz_candidates.csv",
                 index=False)
print("\n================================")
print("MUSICBRAINZ ENRICHMENT COMPLETE")
print("================================")

print("\nResults:")
print(result_df.to_string(index=False))

print("\nSaved to data/musicbrainz_candidates.csv")