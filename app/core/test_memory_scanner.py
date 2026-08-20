from app.core.memory_source_scanner import discover_files


def main():
    files = discover_files()

    print("Discovered memory files:")

    if not files:
        print("No files found.")
        return

    for file in files:
        print(f"- {file}")


if __name__ == "__main__":
    main()