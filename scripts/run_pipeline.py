"""Run the five project stages from the public Olist CSV archive."""
import argparse
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-zip", type=Path, default=ROOT / "data/raw/olist.zip")
    parser.add_argument("--out", type=Path, default=ROOT / "outputs/reproduced")
    parser.add_argument("--bootstrap", type=int, default=2000)
    args = parser.parse_args()
    if args.bootstrap < 1:
        parser.error("--bootstrap must be positive")
    raw = args.raw_zip.resolve()
    out = args.out.resolve()
    if not raw.is_file():
        parser.error(f"Place the Olist ZIP at {raw} or pass --raw-zip")
    work = out / "processed"
    dataset = work / "modeling_dataset.csv"
    splits = work / "splits"

    stages = [
        ("1 Data Processing", "src.data_processing.01_build_modeling_dataset",
         ["--raw-zip", raw, "--output", dataset]),
        ("1 Temporal Split and Label Audit", "src.data_processing.02_split_dataset_by_time",
         ["--raw-zip", raw, "--dataset", dataset, "--output-dir", splits, "--audit-dir", out / "audit"]),
        ("2 EDA and Feature Engineering", "scripts.describe_v5",
         ["--dataset", dataset, "--split-dir", splits, "--out", out / "eda"]),
        ("3 Basic Modeling", "scripts.baseline_v5",
         ["--split-dir", splits, "--out", out / "baseline"]),
        ("4 Advanced Modeling and 5 Model Evaluation", "scripts.evaluate_v5",
         ["--raw-zip", raw, "--dataset", dataset, "--split-dir", splits, "--out", out / "evaluation",
          "--bootstrap", args.bootstrap]),
    ]
    for label, module, options in stages:
        print(f"\n{label}", flush=True)
        subprocess.run(
            [sys.executable, "-X", "utf8", "-u", "-m", module, *map(str, options)],
            cwd=ROOT, check=True,
        )


if __name__ == "__main__":
    main()

