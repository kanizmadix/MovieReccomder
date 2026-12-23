"""TF-IDF title search and collaborative recommendations from local MovieLens CSVs."""
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from download import DATA


class Catalogue:
    def __init__(self, folder=DATA):
        try:
            self.movies = pd.read_csv(folder / "movies.csv", usecols=["movieId", "title", "genres"])
            ratings = pd.read_csv(folder / "ratings.csv", usecols=["userId", "movieId", "rating"])
        except FileNotFoundError as exc:
            raise FileNotFoundError("Run python download.py or supply a folder with both CSVs.") from exc
        if self.movies.movieId.duplicated().any():
            raise ValueError("Expected unique movie IDs")
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), token_pattern=r"(?u)\b\w+\b")
        self.matrix = self.vectorizer.fit_transform(self.movies.title)
        self.likes = ratings.loc[ratings.rating > 4, ["userId", "movieId"]].drop_duplicates()
        self.base = self.likes.movieId.value_counts() / ratings.userId.nunique()

    def search(self, title):
        query = self.vectorizer.transform([title])
        scores = (self.matrix @ query.T).toarray().ravel()
        return self.movies.assign(similarity=scores).loc[scores > 0].nlargest(5, "similarity")

    def recommend(self, movie_id):
        """Rank by lift among fans, requiring support from over 10% and at least two people."""
        fans = self.likes.loc[self.likes.movieId == movie_id, "userId"]
        if fans.empty:
            return self.movies.iloc[:0].assign(fans=0, lift=0.0)
        counts = self.likes.loc[self.likes.userId.isin(fans), "movieId"].value_counts()
        counts = counts.drop(movie_id)
        counts = counts[(counts >= 2) & (counts > 0.1 * len(fans))]
        lift = (counts / len(fans)) / self.base.loc[counts.index]
        ranked = pd.DataFrame({"fans": counts, "lift": lift})
        return (self.movies.join(ranked, on="movieId", how="inner")
                .sort_values(["lift", "fans", "movieId"], ascending=[False, False, True])
                .head(10))
