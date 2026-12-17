import csv
import os
import matplotlib.pyplot as plt


# 1. SETTINGS

CSV_FILE = "results.csv"
OUTPUT_FOLDER = "report"

ALGORITHMS = [
    "Iterative DFS",
    "Recursive DFS",
    "Union-Find"
]

COLORS = {
    "Iterative DFS": "#1f77b4",
    "Recursive DFS": "#ff7f0e",
    "Union-Find": "#2ca02c"
}

MARKERS = {
    "Iterative DFS": "o",
    "Recursive DFS": "s",
    "Union-Find": "^"
}

CONNECTIVITIES = [4, 8]
DENSITIES = [10, 50, 90]


# 2. LOAD EXPERIMENTAL RESULTS

def load_results():

    results = []

    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for row in reader:

            # Keep only scalability experiments
            if row["Image"] != "Scalability":
                continue

            # Ignore failed experiments
            if row["Status"] != "Success":
                continue

            results.append({
                "pixels": int(row["Total Pixels"]),
                "density": int(row["Density (%)"]),
                "connectivity": int(row["Connectivity"]),
                "algorithm": row["Algorithm"],
                "time": float(row["Average Time (ms)"]),
                "memory": float(row["Peak Memory (KB)"])
            })

    return results


# 3. GENERATE EXECUTION TIME GRAPHS (SEPARATE SUBPLOT PER DENSITY)

def plot_execution_time(results):

    for connectivity in CONNECTIVITIES:

        fig, axes = plt.subplots(1, len(DENSITIES), figsize=(15, 4.8))

        for ax, density in zip(axes, DENSITIES):

            for algorithm in ALGORITHMS:

                data = [
                    row for row in results
                    if row["connectivity"] == connectivity
                    and row["density"] == density
                    and row["algorithm"] == algorithm
                ]

                if not data:
                    continue

                data.sort(key=lambda row: row["pixels"])
                pixels = [row["pixels"] / 1000 for row in data]
                times = [row["time"] for row in data]

                ax.plot(
                    pixels,
                    times,
                    marker=MARKERS[algorithm],
                    color=COLORS[algorithm],
                    linewidth=2,
                    label=algorithm
                )

            ax.set_title(f"{density}% Foreground Density")
            ax.set_xlabel("Input Size (thousands of pixels)")
            ax.set_ylabel("Avg Execution Time (ms)")
            ax.grid(True, linestyle="--", alpha=0.5)
            ax.legend(fontsize=8)

        fig.suptitle(
            f"Execution Time vs. Input Size ({connectivity}-Connectivity)",
            fontsize=13,
            fontweight="bold"
        )
        plt.tight_layout()

        filename = os.path.join(
            OUTPUT_FOLDER,
            f"execution_time_{connectivity}.png"
        )
        plt.savefig(filename, dpi=300)
        plt.close(fig)
        print(f"Saved: {filename}")


# 4. GENERATE MEMORY CONSUMPTION GRAPHS (SEPARATE SUBPLOT PER DENSITY)

def plot_memory_usage(results):

    for connectivity in CONNECTIVITIES:

        fig, axes = plt.subplots(1, len(DENSITIES), figsize=(15, 4.8))

        for ax, density in zip(axes, DENSITIES):

            for algorithm in ALGORITHMS:

                data = [
                    row for row in results
                    if row["connectivity"] == connectivity
                    and row["density"] == density
                    and row["algorithm"] == algorithm
                ]

                if not data:
                    continue

                data.sort(key=lambda row: row["pixels"])
                pixels = [row["pixels"] / 1000 for row in data]
                memory = [row["memory"] / 1024 for row in data]

                ax.plot(
                    pixels,
                    memory,
                    marker=MARKERS[algorithm],
                    color=COLORS[algorithm],
                    linewidth=2,
                    label=algorithm
                )

            ax.set_title(f"{density}% Foreground Density")
            ax.set_xlabel("Input Size (thousands of pixels)")
            ax.set_ylabel("Peak Memory (MiB)")
            ax.grid(True, linestyle="--", alpha=0.5)
            ax.legend(fontsize=8)

        fig.suptitle(
            f"Peak Memory Consumption vs. Input Size ({connectivity}-Connectivity)",
            fontsize=13,
            fontweight="bold"
        )
        plt.tight_layout()

        filename = os.path.join(
            OUTPUT_FOLDER,
            f"memory_usage_{connectivity}.png"
        )
        plt.savefig(filename, dpi=300)
        plt.close(fig)
        print(f"Saved: {filename}")


# 5. COMPARE 4-CONNECTIVITY VS 8-CONNECTIVITY AT 800x800

def plot_connectivity_comparison(results):

    target_pixels = 800 * 800
    labels = ["10% Iter", "10% UF", "50% Iter", "50% UF", "90% Iter", "90% UF"]
    pairs = [
        (10, "Iterative DFS"), (10, "Union-Find"),
        (50, "Iterative DFS"), (50, "Union-Find"),
        (90, "Iterative DFS"), (90, "Union-Find"),
    ]

    lookup = {
        (r["density"], r["algorithm"], r["connectivity"]): r
        for r in results
        if r["pixels"] == target_pixels
    }

    times_4 = [lookup[(d, a, 4)]["time"] for d, a in pairs]
    times_8 = [lookup[(d, a, 8)]["time"] for d, a in pairs]
    mem_4 = [lookup[(d, a, 4)]["memory"] / 1024 for d, a in pairs]
    mem_8 = [lookup[(d, a, 8)]["memory"] / 1024 for d, a in pairs]

    x = list(range(len(labels)))
    w = 0.36

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8))

    ax1.bar([i - w / 2 for i in x], times_4, width=w, label="4-Connectivity", color="#1f77b4")
    ax1.bar([i + w / 2 for i in x], times_8, width=w, label="8-Connectivity", color="#d62728")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, rotation=20)
    ax1.set_ylabel("Average Execution Time (ms)")
    ax1.set_title("Execution Time at 800x800")
    ax1.grid(True, axis="y", linestyle="--", alpha=0.5)
    ax1.legend()

    ax2.bar([i - w / 2 for i in x], mem_4, width=w, label="4-Connectivity", color="#1f77b4")
    ax2.bar([i + w / 2 for i in x], mem_8, width=w, label="8-Connectivity", color="#d62728")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, rotation=20)
    ax2.set_ylabel("Peak Memory (MiB)")
    ax2.set_title("Peak Memory at 800x800")
    ax2.grid(True, axis="y", linestyle="--", alpha=0.5)
    ax2.legend()

    fig.suptitle(
        "Impact of 4-Connectivity vs. 8-Connectivity (800x800 Images)",
        fontsize=13,
        fontweight="bold"
    )
    plt.tight_layout()

    filename = os.path.join(OUTPUT_FOLDER, "connectivity_comparison.png")
    plt.savefig(filename, dpi=300)
    plt.close(fig)
    print(f"Saved: {filename}")


# 6. MAIN

if __name__ == "__main__":

    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    results = load_results()

    if not results:

        print("No successful scalability results found.")

    else:

        print(f"Loaded {len(results)} measurements.")

        plot_execution_time(results)

        plot_memory_usage(results)

        plot_connectivity_comparison(results)

        print("\nAnalysis completed successfully!")
