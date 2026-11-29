"""Assemble the original relative layout in a fresh directory for a local review."""
import argparse
import json
from pathlib import Path
import shutil


SHARED = Path(__file__).resolve().parent
REPO = SHARED.parents[1]
FILMS = ("lantern-shoal", "ocean-downstairs", "open-wide", "one-more-tap", "chance-of-fingers")
STUDIES = FILMS[:2]


def assemble(destination, concept_only):
    destination = destination.resolve()
    if destination.is_relative_to(REPO):
        raise ValueError("Choose an output directory outside the repository")
    if destination.exists():
        raise FileExistsError("Choose a new directory so existing work is preserved")

    for film in FILMS if not concept_only else STUDIES:
        source = REPO / "projects" / film
        required = ("concept/brief.json", "concept/reference.png") if concept_only else ("film.mp4", "receipts.zip", "screening")
        for relative in required:
            if not (source / relative).exists():
                raise FileNotFoundError(source / relative)

    atlas = destination / "film-atlas"
    atlas.mkdir(parents=True)
    for tool in (SHARED / "concept-tools").glob("*.py"):
        shutil.copyfile(tool, atlas / tool.name)
    briefs = []
    for film in STUDIES:
        source = REPO / "projects" / film / "concept"
        briefs.append(json.loads((source / "brief.json").read_text(encoding="utf8")))
        for filename, folder, extension in (
            ("reference.png", "references", ".png"),
            ("style-study.svg", "vector", ".svg"),
            ("style-study.png", "previews", ".png"),
        ):
            (atlas / folder).mkdir(exist_ok=True)
            shutil.copyfile(source / filename, atlas / folder / (film + extension))
    (atlas / "briefs.json").write_text(json.dumps(briefs, indent=2), encoding="utf8")
    if concept_only:
        return atlas

    work = atlas / "five-films"
    shutil.copytree(SHARED / "screening-tools", work, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(SHARED / "review-images", work / "screening")
    shutil.copyfile(SHARED / "screening-room.html.template", work / "index.html")
    for film in FILMS:
        source = REPO / "projects" / film

        def skip(folder, names):
            return set(names).intersection({"screening", "concept"} if Path(folder) == source else {"__pycache__"})

        shutil.copytree(source, work / film, ignore=skip)
        shutil.copytree(source / "screening", work / "screening" / film)
    return work


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="A new directory outside the Git checkout")
    parser.add_argument("--concept-only", action="store_true", help="Prepare the two historical style studies")
    arguments = parser.parse_args()
    print(assemble(arguments.destination, arguments.concept_only))

