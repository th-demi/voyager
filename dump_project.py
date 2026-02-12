import os
from pathlib import Path

# ==========================
# CONFIGURATION
# ==========================

ROOT_DIR = Path(".").resolve()   # Change this to your project root if needed
OUTPUT_FILE = "project_dump.txt"

# Folders to ignore (common ones you may not want)
IGNORE_DIRS = {
    ".git",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    ".idea",
    ".vscode"
}

# File extensions to ignore (optional)
IGNORE_EXTENSIONS = {
    ".pyc",
    ".log",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".ico",
    ".exe",
    ".dll"
}


# ==========================
# DIRECTORY TREE GENERATOR
# ==========================

def generate_tree(start_path):
    tree_lines = []

    for root, dirs, files in os.walk(start_path):
        # Remove ignored directories
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

        level = Path(root).relative_to(start_path).parts
        indent = "│   " * len(level)
        tree_lines.append(f"{indent}📂 {Path(root).name}")

        sub_indent = "│   " * (len(level) + 1)
        for file in files:
            if Path(file).suffix not in IGNORE_EXTENSIONS:
                tree_lines.append(f"{sub_indent}📄 {file}")

    return "\n".join(tree_lines)


# ==========================
# FILE CONTENT COLLECTOR
# ==========================

def collect_file_contents(start_path):
    content_lines = []

    for root, dirs, files in os.walk(start_path):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

        for file in files:
            file_path = Path(root) / file

            if file_path.suffix in IGNORE_EXTENSIONS:
                continue

            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    file_content = f.read()

                relative_path = file_path.relative_to(start_path)

                content_lines.append("\n" + "=" * 80)
                content_lines.append(f"FILE: {relative_path}")
                content_lines.append("=" * 80 + "\n")
                content_lines.append(file_content)

            except Exception as e:
                content_lines.append("\n" + "=" * 80)
                content_lines.append(f"FILE: {file_path}")
                content_lines.append("=" * 80)
                content_lines.append(f"[ERROR READING FILE: {e}]")

    return "\n".join(content_lines)


# ==========================
# MAIN EXECUTION
# ==========================

def main():
    print("Generating project structure and content dump...")

    tree_structure = generate_tree(ROOT_DIR)
    file_contents = collect_file_contents(ROOT_DIR)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as output:
        output.write("PROJECT DIRECTORY STRUCTURE\n")
        output.write("=" * 80 + "\n\n")
        output.write(tree_structure)
        output.write("\n\n\n")
        output.write("PROJECT FILE CONTENTS\n")
        output.write("=" * 80 + "\n")
        output.write(file_contents)

    print(f"Done! Output saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
