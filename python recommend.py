import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

df = pd.read_csv("movies_cleaned.csv")

required_columns = ["Movie Name", "Cleaned_Storyline"]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(f"Missing required column: {column}")

df = df.dropna(subset=required_columns).copy()
df["Cleaned_Storyline"] = df["Cleaned_Storyline"].astype(str)
df = df[df["Cleaned_Storyline"].str.strip() != ""]
df = df.reset_index(drop=True)

if df.empty:
    raise ValueError("No valid movie storylines found.")

tfidf = TfidfVectorizer(stop_words="english")
tfidf_matrix = tfidf.fit_transform(df["Cleaned_Storyline"])

cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)


def recommend(movie_name, top_n=5):
    matches = df[
        df["Movie Name"].str.casefold() == movie_name.strip().casefold()
    ]

    if matches.empty:
        return ["Movie not found in dataset"]

    idx = matches.index[0]

    sim_scores = list(enumerate(cosine_sim[idx]))
    sim_scores.sort(key=lambda x: x[1], reverse=True)
    sim_scores = [(i, score) for i, score in sim_scores if i != idx]
    sim_scores = sim_scores[:top_n]

    return [df.iloc[i]["Movie Name"] for i, score in sim_scores]


if __name__ == "__main__":
    first_movie = df.iloc[0]["Movie Name"]

    print("\nIMDb Movie Recommendation System")
    print("-" * 35)
    print("Selected Movie:", first_movie)
    print("\nRecommended Movies:")

    for movie in recommend(first_movie):
        print("-", movie)