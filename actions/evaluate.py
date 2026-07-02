from actions.actions import ContentBasedRecommender, MovieRepository, DB_PATH


def main() -> None:
    repo = MovieRepository(DB_PATH)
    movies = repo.all_movies()
    recommender = ContentBasedRecommender(movies)
    ponyo = repo.find_movie_in_text("toi thich Ponyo")

    if not ponyo:
        print("Khong tim thay Ponyo trong movies.db")
        return

    print("Demo content-based recommendation cho phim Ponyo:")
    for movie, score, reasons in recommender.recommend_similar(ponyo, limit=5):
        print(f"- {movie['title']} | score={score:.2f} | reasons={', '.join(reasons)}")


if __name__ == "__main__":
    main()
