"""Check the public five-film production inventories and optional release downloads."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile


PROJECTS = Path(__file__).resolve().parents[1] / "projects"
FILMS = ("lantern-shoal", "ocean-downstairs", "open-wide", "one-more-tap", "chance-of-fingers")


def file_digest(stream):
    return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(project, archive_dir):
    inventory = json.loads((project / "artifact-inventory.json").read_bytes())
    entries = inventory["files"]
    assert len({item["path"] for item in entries}) == len(entries)
    for item in entries:
        if item["storage"] == "git":
            path = project / item["path"]
            assert path.resolve().is_relative_to(project.resolve())
            with path.open("rb") as stream:
                assert file_digest(stream) == item["sha256"], path
    with (project / "film.mp4").open("rb") as stream:
        assert file_digest(stream) == inventory["film_sha256"]
    if archive_dir is not None:
        archive_path = archive_dir / inventory["release_asset"]
        with archive_path.open("rb") as stream:
            assert file_digest(stream) == inventory["release_asset_sha256"], archive_path
        members = {item["path"]: item for item in entries if item["storage"] == "render-archive"}
        with ZipFile(archive_path) as archive:
            assert sorted(archive.namelist()) == sorted(members)
            for name, item in members.items():
                with archive.open(name) as stream:
                    assert file_digest(stream) == item["sha256"], name
    return len(entries)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, help="Directory containing all five release ZIPs")
    args = parser.parse_args()
    total = sum(verify(PROJECTS / slug, args.archive_dir) for slug in FILMS)
    print(f"Verified five project inventories covering {total} paths.")
