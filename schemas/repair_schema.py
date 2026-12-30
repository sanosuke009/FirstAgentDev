from pydantic import BaseModel, Field


class FileRepair(BaseModel):
    file_path: str
    explanation: str
    original_code: str
    corrected_code: str


class RepairProposal(BaseModel):
    error_id: str
    root_cause: str
    repairs: list[FileRepair] = Field(default_factory=list)
    validation_command: str = "mvn clean compile"