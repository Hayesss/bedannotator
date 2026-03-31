from pydantic import BaseModel


class AnnotationReferenceResponse(BaseModel):
    id: int
    name: str
    species: str
    genome_build: str
