import json

from llm.gemini_client import GeminiClient
from schemas.code_generation import GeneratedProject
from utils.context_loader import load_document


class DeveloperAgent:

    def __init__(self):
        self.llm = GeminiClient()

    def run(self, architecture: dict) -> GeneratedProject:

        technology_stack = load_document("technology_stack")
        prompt = f"""
        You are a senior Java Spring Boot developer.

        Generate a minimal Java Spring Boot REST API
        project from the following architecture:

        {json.dumps(architecture, indent=2)}

        Approved technology stack:

        {technology_stack}

        Requirements:
        - Java 21
        - Maven project
        - Spring Boot
        - REST API
        - PostgreSQL integration
        - WAR packaging for external Apache Tomcat

        Generate these files:
        1. pom.xml
        2. Application.java
        3. Employee.java
        4. EmployeeRepository.java
        5. EmployeeService.java
        6. EmployeeController.java
        7. application.properties

        Use the package:
        com.agentic.employee

        Follow standard Maven directory structure.

        For external Tomcat deployment:
        - Use WAR packaging.
        - Extend SpringBootServletInitializer.
        - Configure Tomcat dependency as provided.

        Return complete file contents using the
        provided structured output schema.

        Do not include explanations or Markdown.

        Code formatting requirements:
            - Generate human-readable, professionally formatted code.
            - Use proper line breaks between statements.
            - Use consistent indentation.
            - Put Java class members and methods on separate lines.
            - Use standard Java naming conventions.
            - Format pom.xml as readable XML.
            - Format application.properties with one property per line.
            - Do not minify or compress source code.
            - Preserve comments where useful.
        """

        return self.llm.generate_structured(
            prompt,
            GeneratedProject
        )