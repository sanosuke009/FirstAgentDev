from llm.gemini_client import GeminiClient


class ArchitectAgent:

    def __init__(self):
        self.llm = GeminiClient()

    def run(self, requirement: str) -> str:

        prompt = f"""
        You are a senior software architect.

        Design a web application based on this requirement:

        {requirement}

        Technology stack:
        - Java Spring Boot
        - Apache Tomcat
        - PostgreSQL
        - REST API
        - Docker
        - Kubernetes

        Provide:
        1. Application architecture
        2. Components
        3. REST API endpoints
        4. Database entities
        5. Deployment approach

        Keep the response concise.
        """

        return self.llm.generate(prompt)