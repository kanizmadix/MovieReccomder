# MovieMuse · MovieLens notebook

This educational notebook uses historical MovieLens ratings for collaborative filtering. For the maintained Streamlit app with daily Wikidata checks, see [Movie Recommender](https://github.com/kanizmadix/Movie-Recommender-System-master).

## Local setup

Use Python 3.11 in the repository root. Read the [GroupLens MovieLens Small usage terms](https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html) before downloading for research.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python download.py
python -m unittest -v
jupyter lab movie_recommendations.ipynb
```

The helper downloads the official small archive once and saves only its two required CSVs and accompanying terms in the ignored data directory. It refuses to overwrite existing data. You can also provide compatible movies.csv and ratings.csv files there manually. The root README.txt documents the original 25M dataset. See data/README.txt for the small dataset.

Run the notebook from the top. Enter a title and select the release. TF-IDF ranks matching titles. A fan is a user who rated the seed film above four stars. A candidate needs at least two fans and more than 10% support in that group. Lift compares that fraction with the fraction of all users who liked the candidate. Small groups can produce unstable rankings. These scores describe this sample only.

Data credit: GroupLens Research, University of Minnesota. F. Maxwell Harper and Joseph A. Konstan (2015), [The MovieLens Datasets: History and Context](https://doi.org/10.1145/2827872).
