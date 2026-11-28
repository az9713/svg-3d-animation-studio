"""Verify the two script-led productions and, optionally, their release archives."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ("a-crack-of-daylight", "the-borrowed-minute")


def digest(stream):
    return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_project(project, archive_dir):
    inventory = json.loads((project / "production-inventory.json").read_bytes())
    check = json.loads((project / "public-copy-check.json").read_bytes())
    with (project / check["film"]).open("rb") as film:
        assert digest(film) == check["sha256"]
    archive_members = {}
    for item in inventory["files"]:
        if item["location"] == "render archive":
            archive_members[item["path"]] = item
        else:
            with (project / item["path"]).open("rb") as source:
                assert digest(source) == item["sha256"], item["path"]
    if archive_dir is not None:
        path = archive_dir / inventory["render_archive"]
        with path.open("rb") as file:
            assert digest(file) == inventory["archive_sha256"], path.name
        with ZipFile(path) as archive:
            assert sorted(archive.namelist()) == sorted(archive_members), path.name
            for name, item in archive_members.items():
                with archive.open(name) as source:
                    assert digest(source) == item["sha256"], name
    print(f"Verified {project.name} ({check['film']})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-dir", type=Path, help="Folder containing both release ZIPs")
    args = parser.parse_args()
    for slug in PROJECTS:
        verify_project(ROOT / "projects" / slug, args.archive_dir)
