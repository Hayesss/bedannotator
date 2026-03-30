from pydantic import BaseModel


class FileUploadResponse(BaseModel):
    id: int
    kind: str
    original_name: str
    stored_path: str
    size_bytes: int
    sha256: str
