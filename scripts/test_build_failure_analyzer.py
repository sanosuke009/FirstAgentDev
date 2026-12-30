from agents.build_failure_analyzer import BuildFailureAnalyzer
from llm.gemini_client import GeminiClient


def main():

    llm = GeminiClient()
    analyzer = BuildFailureAnalyzer(llm)

    # Historical failure from JAVA-001.
    # This is a test fixture, not a new Maven execution.
    build_result = {
        "status": "FAILED",
        "exit_code": 1,
        "errors": [
            "[ERROR] EmployeeController.java:[32,10] cannot find symbol",
            "[ERROR] symbol: method setId(java.lang.Long)",
            "[ERROR] location: variable e of type com.agentic.employee.Employee"
        ]
    }

    result = analyzer.analyze(build_result)

    print("\nBuild Failure Analysis:")
    print(result["analysis"])


if __name__ == "__main__":
    main()