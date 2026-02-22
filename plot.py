import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


PLOT_BASE_DIR = "plot"
CSV_BASE_DIR = "fio_output_csv"

CSV_FILE = f"{CSV_BASE_DIR}/fio_summary.csv"
PLOT_OUTPUT = f"{PLOT_BASE_DIR}/plot.png"

df = pd.read_csv(CSV_FILE)

# sort by block size
df["block_size_numeric"] = df["block_size"].str.replace("k", "").astype(int)
df = df.sort_values("block_size_numeric")

metrics = ["bandwidth_kib", "iops", "latency_us"]
values = df[metrics]

# Normalize metrics for plotting (0-1 scale)
scaled_values = values / values.max()

# X positions
x = np.arange(len(df))
width = 0.25

plt.bar(x - width, scaled_values["bandwidth_kib"], width, label="Bandwidth (MB/s)", color='skyblue')
plt.bar(x, scaled_values["iops"], width, label="IOPS", color='salmon')
plt.bar(x + width, scaled_values["latency_us"], width, label="Latency (us)", color='lightgreen')

for i in x:
    plt.text(i - width, scaled_values["bandwidth_kib"].iloc[i] + 0.02,
             f"{values['bandwidth_kib'].iloc[i]/1024:.1f}", ha='center', fontsize=8)
    plt.text(i, scaled_values["iops"].iloc[i] + 0.02,
             f"{values['iops'].iloc[i]:.1f}", ha='center', fontsize=8)
    plt.text(i + width, scaled_values["latency_us"].iloc[i] + 0.02,
             f"{values['latency_us'].iloc[i]:.0f}", ha='center', fontsize=8)

# X-axis labels
plt.xticks(x, df["block_size"])
plt.xlabel("Block Size")
plt.ylabel("Normalized Value (0–1)")


plt.legend(loc='upper center', bbox_to_anchor=(0.5, 1.15), ncol=3)

plt.tight_layout()
plt.savefig(PLOT_OUTPUT)
