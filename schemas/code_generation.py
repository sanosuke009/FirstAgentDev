from pydantic import BaseModel, Field


class GeneratedFile(BaseModel):
    path: str
    content: str


class GeneratedProject(BaseModel):
    files: list[GeneratedFile] = Field(min_length=1)