from llm.gemini_client import GeminiClient
from schemas.architecture import Architecture


class ArchitectAgent:

    def __init__(self):
        self.llm = GeminiClient()

    def run(self, requirement: str) -> Architecture:

        prompt = f"""
        You are a senior software architect.

        Design a Java Spring Boot web application
        based on the following requirement:

        {requirement}

        Technology stack:
        - Java Spring Boot
        - Apache Tomcat
        - PostgreSQL
        - REST API
        - Docker
        - Kubernetes

        Provide:
        - Application name and description
        - Application components
        - REST API endpoints
        - Database entities and fields
        - Acceptance criteria
        - Deployment steps

        Use the provided output schema.
        """

        return self.llm.generate_structured(
            prompt,
            Architecture
        )