from pathlib import Path
import zipfile
import re
import yaml

BASE_DIR = Path(__file__).resolve().parent

def load_law_index():
    """Load laws and organize them by category."""

    config_path = BASE_DIR / "proj3.yaml"
    results_path = BASE_DIR / "results" / "classifications.yaml"

    # Load original category configuration
    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    category_files = config["categoricals"]["files"]
    categories = [
        Path(filename).stem for filename in category_files
    ]

    # Load classification results
    with results_path.open("r", encoding="utf-8") as file:
        results = yaml.safe_load(file)

    # Create empty list for every category
    grouped_laws = {
        category: [] for category in categories
    }

    # Group all documents by category
    for law in results["documents"]:
        category = law["category"]

        grouped_laws.setdefault(category, []).append({
            "archive": law["archive"],
            "document": law["document"],
            "category": category
        })

    # Sort laws by archive and filename
    for laws in grouped_laws.values():
        laws.sort(
            key=lambda law: (
                law["archive"],
                law["document"]
            )
        )
    return grouped_laws

def format_law_name(law):
    """Create a readable name for a law."""

    filename = law["document"]

    match = re.match(
        r"scLaw(\d{4})_act(\d+)\.txt",
        filename
    )

    if match:
        year = match.group(1)
        number = int(match.group(2))
        return f"{year} Act {number}"

    return filename

def get_law_text(law):
    """Read the full text of a selected law."""

    archive_path = (
        BASE_DIR / "acts" / law["archive"]
    )

    document_name = law["document"]

    with zipfile.ZipFile(archive_path, "r") as archive:
        text = archive.read(document_name).decode(
            "utf-8-sig",
            errors="replace"
        )

    return text

def main():
    """Test the law loading functionality."""

    grouped_laws = load_law_index()

    print("=== SOUTH CAROLINA LAW INDEX ===")

    total = 0

    for category, laws in grouped_laws.items():
        print(f"{category.title()}: {len(laws)} laws")
        total += len(laws)

    print(f"\nTotal laws: {total}")

    # Find first available law
    first_law = next(
        (
            laws[0]
            for laws in grouped_laws.values()
            if laws
        ),
        None
    )

    if first_law is None:
        print("No laws found.")
        return

    print("\n=== EXAMPLE LAW ===")
    print("Name:", format_law_name(first_law))
    print("Category:", first_law["category"])
    print("Archive:", first_law["archive"])

    text = get_law_text(first_law)

    print("\n=== DOCUMENT PREVIEW ===")
    print(text[:500])

if __name__ == "__main__":
    main()