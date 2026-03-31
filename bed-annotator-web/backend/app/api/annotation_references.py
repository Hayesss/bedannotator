from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.annotation_reference import AnnotationReference
from app.schemas.annotation_reference import AnnotationReferenceResponse


router = APIRouter(prefix="/api/annotation-references", tags=["annotation-references"])


@router.get("", response_model=list[AnnotationReferenceResponse])
def list_annotation_references(db: Session = Depends(get_db)) -> list[AnnotationReferenceResponse]:
    statement = (
        select(AnnotationReference)
        .where(AnnotationReference.is_active.is_(True))
        .order_by(
            AnnotationReference.species.asc(),
            AnnotationReference.genome_build.asc(),
            AnnotationReference.name.asc(),
        )
    )
    rows = db.execute(statement).scalars().all()
    return [
        AnnotationReferenceResponse(
            id=row.id,
            name=row.name,
            species=row.species,
            genome_build=row.genome_build,
        )
        for row in rows
    ]
