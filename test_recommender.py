import io
from pathlib import Path
import tempfile
import unittest
import zipfile

from download import unpack
from recommender import Catalogue


class TestCatalogue(unittest.TestCase):
    def test_download_and_rank(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("ml-latest-small/movies.csv",
                       "movieId,title,genres\n1,Sea,Drama\n2,Sea (2020),Drama\n3,I,Comedy\n")
            z.writestr("ml-latest-small/ratings.csv",
                       "userId,movieId,rating\n1,1,5\n1,2,5\n2,1,4.5\n2,2,5\n3,3,4\n")
            z.writestr("ml-latest-small/README.txt", "test")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            unpack(buf.getvalue(), root)
            with self.assertRaises(FileExistsError):
                unpack(buf.getvalue(), root)
            films = Catalogue(root)
            self.assertEqual(films.search("sea").movieId.tolist(), [1, 2])
            self.assertTrue(films.search("notinthecatalogue").empty)
            self.assertEqual(films.search("I").movieId.tolist(), [3])
            self.assertEqual(films.recommend(1).movieId.tolist(), [2])
            self.assertAlmostEqual(films.recommend(1).iloc[0].lift, 1.5)
            self.assertTrue(films.recommend(3).empty)
