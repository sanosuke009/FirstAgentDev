import json

from utils.maven_runner import run_maven


def main():

    print("Starting automated Maven validation...")

    result = run_maven(
        project_dir="generated/employee-app",
        goals=("clean", "compile")
    )

    print(json.dumps(result, indent=2))

    if result["status"] == "SUCCESS":
        print("\nMaven compilation successful!")
    else:
        print("\nMaven compilation failed.")
        for error in result["errors"]:
            print(error)


if __name__ == "__main__":
    main()