import json
import csv
import os
from pathlib import Path
import re


FIO_RESULTS_DIR = "fio_output_json"
FILE_PATTERN = "*.json"
OUTPUT_BASE_DIR = "fio_output_csv"
OUTPUT_CSV = f"{OUTPUT_BASE_DIR}/fio_summary.csv"


def extract_metrics(json_file):
    with open(json_file, "r") as f:
        data = json.load(f)

    # Single job per file
    job = data["jobs"][0]
    read_stats = job.get("read", {})

    bandwidth = read_stats.get("bw", 0)
    iops = read_stats.get("iops", 0)
    # handle different units for the latency
    latency_ns = read_stats.get("lat_ns", {}).get("mean", 0)
    latency_us = latency_ns / 1000 if latency_ns else 0

    # Extract block size from filename
    match = re.search(r'_(\d+k)\.json', json_file.name)
    block_size = match.group(1) if match else "unknown"

    return block_size, bandwidth, iops, latency_us



def main():
    results_path = Path(FIO_RESULTS_DIR)

    if not results_path.is_dir():
        raise ValueError(f"Directory does not exist: {FIO_RESULTS_DIR}")

    json_files = sorted(results_path.glob(FILE_PATTERN))

    if not json_files:
        print("No JSON files found.")
        return

    with open(OUTPUT_CSV, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["block_size", "bandwidth_kib", "iops", "latency_us"])

        for json_file in json_files:
            try:
                block_size, bandwidth, iops, latency_us = extract_metrics(json_file)
                writer.writerow([
                    block_size,
                    bandwidth,
                    f"{iops:.2f}",
                    f"{latency_us:.2f}"
                ])
            except Exception as e:
                print(f"Error processing {json_file}: {e}", file=os.sys.stderr)

    print(f"Results written to {OUTPUT_CSV}")


if __name__ == "__main__":
    main()