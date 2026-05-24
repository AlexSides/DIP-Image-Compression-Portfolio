# - project - DIP image compression project for EE 4323/5323.
# - file - download_dataset.py
# - purpose - Downloads the Kaggle butterfly dataset zip when Kaggle credentials are available.
# - authors - Eric Sides and Nathan Charles.
# - note - Dataset files are not included in the submission per project instructions.

# - imports - Load command line, subprocess, and path tools for dataset downloading.
from pathlib import Path
import argparse
import subprocess
import sys


# - main setup - Download the Kaggle dataset using the Kaggle command line tool.
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output-dir",
        default="datasets",
        help="Folder where the Kaggle dataset zip should be downloaded."
    )
    parser.add_argument(
        "--unzip",
        action="store_true",
        help="Extract the dataset after download."
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    command = [
        "kaggle",
        "datasets",
        "download",
        "-d",
        "phucthaiv02/butterfly-image-classification",
        "-p",
        str(output_dir),
    ]

    if args.unzip:
        command.append("--unzip")

    print("Downloading Kaggle Butterfly Image Classification dataset...")
    print("Command:", " ".join(command))

    try:
        subprocess.run(command, check=True)
    except FileNotFoundError:
        print("ERROR: Kaggle command line tool was not found.")
        print("Install it with: pip install kaggle")
        print("Then set up your Kaggle API token before running this script.")
        sys.exit(1)
    except subprocess.CalledProcessError as error:
        print("ERROR: Kaggle download failed.")
        print("Check your Kaggle API token and dataset permissions.")
        sys.exit(error.returncode)

    print("Dataset download step complete.")


if __name__ == "__main__":
    main()
