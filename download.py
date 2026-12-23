"""Download the small MovieLens archive for personal, local experimentation."""
import io
from pathlib import Path
import tempfile
import urllib.request
import zipfile

URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
DATA = Path(__file__).resolve().parent / "data"
LIMIT = 32 * 1024 * 1024


def unpack(payload, target=DATA):
    if target.exists():
        raise FileExistsError(f"Keep your existing {target} or move it before downloading again.")
    with zipfile.ZipFile(io.BytesIO(payload)) as archive, tempfile.TemporaryDirectory(
        dir=target.parent
    ) as temp:
        staging = Path(temp) / "data"
        staging.mkdir()
        for name in ("movies.csv", "ratings.csv", "README.txt"):
            with archive.open(f"ml-latest-small/{name}") as source:
                content = source.read(LIMIT + 1)
            if not content or len(content) > LIMIT:
                raise ValueError(f"Unexpected size for {name}")
            (staging / name).write_bytes(content)
        staging.rename(target)


if __name__ == "__main__":
    with urllib.request.urlopen(URL, timeout=60) as response:
        payload = response.read(LIMIT + 1)
    if len(payload) > LIMIT:
        raise ValueError("Archive exceeds the expected size")
    unpack(payload)
    print(f"MovieLens ready at {DATA}")
