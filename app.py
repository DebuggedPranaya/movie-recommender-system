
import streamlit as st
import pickle
import requests

# Enter your TMDB API key
TMDB_API_KEY = st.secrets["TMDB_API_KEY"]


# Fetch movie poster from TMDB
def fetch_poster(movie_id):

    url = (
        f"https://api.themoviedb.org/3/movie/{movie_id}"
        f"?api_key={TMDB_API_KEY}"
    )

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()

        data = response.json()
        poster_path = data.get('poster_path')

        if poster_path:
            return "https://image.tmdb.org/t/p/w500" + poster_path

        return None

    except requests.exceptions.RequestException as e:
        print("TMDB API Error:", e)
        return None


# Recommend movies
def recommend(movie):

    movie_index = movies_list[
        movies_list['title'] == movie
    ].index[0]

    top_indices = similarity[movie_index][:5]

    recommended_movies = []
    recommended_movies_posters = []

    for idx in top_indices:

        # Get recommended movie title
        recommended_movies.append(
            movies_list.iloc[idx].title
        )

        # Get actual TMDB movie ID, not the row index
        recommended_movie_id = movies_list.iloc[idx].movie_id

        # Fetch poster
        recommended_movies_posters.append(
            fetch_poster(recommended_movie_id)
        )

    return recommended_movies, recommended_movies_posters


# Load saved files
movies_list = pickle.load(open('movies.pkl', 'rb'))
similarity = pickle.load(open('similarity.pkl', 'rb'))


# Streamlit application
st.title('Movie Recommender System')

selected_movie_name = st.selectbox(
    "Select a movie",
    movies_list['title'].values
)


# Recommend button
if st.button("Recommend"):

    names, posters = recommend(selected_movie_name)

    # Display recommendations in rows of three
    for start in range(0, len(names), 3):

        cols = st.columns(3)

        for col, name, poster in zip(
            cols,
            names[start:start + 3],
            posters[start:start + 3]
        ):

            with col:
                st.text(name)

                if poster:
                    st.image(poster)
                else:
                    st.warning("Poster unavailable")
