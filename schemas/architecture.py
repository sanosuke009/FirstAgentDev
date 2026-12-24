from pydantic import BaseModel, Field


class ApiEndpoint(BaseModel):
    method: str
    path: str
    description: str


class DatabaseEntity(BaseModel):
    name: str
    fields: list[str]


class Architecture(BaseModel):
    application_name: str
    description: str
    components: list[str] = Field(min_length=1)
    api_endpoints: list[ApiEndpoint]
    database_entities: list[DatabaseEntity]
    acceptance_criteria: list[str]
    deployment_steps: list[str]