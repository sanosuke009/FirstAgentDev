from utils.source_reader import read_source_files


def main():

    files = read_source_files([
        "pom.xml",
        "src/main/java/com/agentic/employee/Employee.java",
        "src/main/java/com/agentic/employee/EmployeeController.java"
    ])

    for path, content in files.items():
        print(f"\nFILE: {path}")
        print(f"Characters: {len(content)}")


if __name__ == "__main__":
    main()