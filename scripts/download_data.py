from pathlib import Path
import zipfile
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

DATASETS = {
    "olympics": "jayrav13/olympic-track-field-results",
    "olympic_history": "heesoo37/120-years-of-olympic-history-athletes-and-results",
    "world-athletics-database": "jeanmidev/world-athletics-database",
    "world-athletics_all-time-top-lists": "jeannicolasduval/world-athletics-all-time-rankings",
}

DATA_DIR.mkdir(exist_ok=True)

for folder_name, dataset_slug in DATASETS.items():
    output_dir = DATA_DIR / folder_name
    output_dir.mkdir(exist_ok=True)

    print(f"Downloading {dataset_slug} to {output_dir}")

    subprocess.run(
        [
            "kaggle",
            "datasets",
            "download",
            "-d",
            dataset_slug,
            "-p",
            str(output_dir),
            "--unzip",
        ],
        check=True
    )

print("Done downloading datasets.")