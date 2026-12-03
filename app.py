import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Page configuration
st.set_page_config(
    page_title="IMDb Movie Recommendation System",
    page_icon="🎬",
    layout="wide"
)

# Application title
st.title("🎬 IMDb Movie Recommendation System")
st.write("Enter a movie storyline and discover similar movies!")

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_csv("movies_cleaned.csv")

    required_columns = ["Movie Name", "Cleaned_Storyline"]

    for column in required_columns:
        if column not in df.columns:
            st.error(f"Missing column: {column}")
            st.stop()

    df = df.dropna(subset=required_columns)
    df["Cleaned_Storyline"] = df["Cleaned_Storyline"].astype(str)
    df = df[df["Cleaned_Storyline"].str.strip() != ""]

    return df.reset_index(drop=True)


try:
    movies = load_data()
except FileNotFoundError:
    st.error("movies_cleaned.csv file not found!")
    st.stop()

if len(movies) < 2:
    st.error("At least two movies are required for recommendations.")
    st.stop()

# Create TF-IDF model
@st.cache_resource
def create_model(storylines):
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(storylines)
    return vectorizer, tfidf_matrix


vectorizer, tfidf_matrix = create_model(
    tuple(movies["Cleaned_Storyline"])
)

# User input
st.subheader("🔍 Enter Your Storyline")

user_storyline = st.text_area(
    "Type or paste your movie storyline below:",
    height=150,
    placeholder="Example: A young man discovers he has supernatural powers and must save the world..."
)

number_of_recommendations = st.slider(
    "Number of recommendations",
    min_value=1,
    max_value=min(10, len(movies)),
    value=min(5, len(movies))
)

# Recommendation function
def recommend_movies(storyline, top_n=5):
    cleaned_input = storyline.lower().strip()

    if not cleaned_input:
        return pd.DataFrame()

    input_vector = vectorizer.transform([cleaned_input])

    similarity_scores = cosine_similarity(
        input_vector,
        tfidf_matrix
    ).flatten()

    top_indices = similarity_scores.argsort()[::-1][:top_n]

    results = movies.iloc[top_indices].copy()
    results["Similarity Score"] = similarity_scores[top_indices]

    return results


# Button
if st.button("🎬 Recommend Movies"):
    if not user_storyline.strip():
        st.warning("Please enter a storyline first!")

    else:
        recommendations = recommend_movies(
            user_storyline,
            number_of_recommendations
        )

        if recommendations.empty or recommendations["Similarity Score"].max() == 0:
            st.warning("No similar movies found. Try another storyline.")

        else:
            st.success("Here are your recommended movies!")

            for index, row in recommendations.iterrows():
                st.markdown("---")
                st.subheader(f"🎥 {row['Movie Name']}")
                st.write(row["Cleaned_Storyline"])
                st.write(
                    f"Similarity Score: {row['Similarity Score']:.2%}"
                )

# Footer
st.markdown("---")
st.caption("IMDb Movie Recommendation System | NLP | TF-IDF | Cosine Similarity")