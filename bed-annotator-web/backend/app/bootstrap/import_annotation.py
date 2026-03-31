import argparse
import hashlib
import shutil
from collections.abc import Callable
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.db import SessionLocal
from app.models.annotation_reference import AnnotationReference


def _validate_source_file(file_path: Path) -> None:
    if not file_path.is_file():
        raise SystemExit("annotation file does not exist")

    if file_path.suffix.lower() not in {".gtf", ".gff", ".gff3"}:
        raise SystemExit("annotation file must be .gtf, .gff, or .gff3")


def import_annotation(
    *,
    name: str,
    species: str,
    genome_build: str,
    file_path: Path,
    session_factory: Callable[[], Session] = SessionLocal,
    annotation_dir: Path | None = None,
) -> int:
    _validate_source_file(file_path)

    destination_root = annotation_dir or settings.annotation_root
    destination_root.mkdir(parents=True, exist_ok=True)

    file_bytes = file_path.read_bytes()
    file_sha256 = hashlib.sha256(file_bytes).hexdigest()

    with session_factory() as session:
        existing = session.execute(
            select(AnnotationReference).where(AnnotationReference.name == name)
        ).scalar_one_or_none()
        if existing is not None:
            raise SystemExit(f"annotation reference '{name}' already exists")

        row = AnnotationReference(
            name=name,
            species=species,
            genome_build=genome_build,
            source_filename=file_path.name,
            stored_path="",
            file_size=len(file_bytes),
            sha256=file_sha256,
            is_active=True,
        )
        session.add(row)
        session.flush()

        destination_dir = destination_root / str(row.id)
        destination_dir.mkdir(parents=True, exist_ok=True)
        destination_path = destination_dir / file_path.name
        shutil.copy2(file_path, destination_path)
        row.stored_path = str(destination_path)
        session.commit()

    return 0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--species", required=True)
    parser.add_argument("--build", required=True)
    parser.add_argument("--file", required=True)
    args = parser.parse_args()

    raise SystemExit(
        import_annotation(
            name=args.name,
            species=args.species,
            genome_build=args.build,
            file_path=Path(args.file),
        )
    )


if __name__ == "__main__":
    main()
