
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

CONNECTIVITIES = [4, 8]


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
                "connectivity": int(row["Connectivity"]),
                "algorithm": row["Algorithm"],
                "time": float(row["Average Time (ms)"]),
                "memory": float(row["Peak Memory (KB)"])
            })

    return results


# 3. GENERATE EXECUTION TIME GRAPHS

def plot_execution_time(results):

    for connectivity in CONNECTIVITIES:

        plt.figure(figsize=(9, 6))

        for algorithm in ALGORITHMS:

            data = [
                row for row in results
                if row["connectivity"] == connectivity
                and row["algorithm"] == algorithm
            ]

            data.sort(key=lambda row: row["pixels"])

            pixels = [row["pixels"] for row in data]

            times = [row["time"] for row in data]

            plt.plot(
                pixels,
                times,
                marker="o",
                label=algorithm
            )

        plt.title(
            f"Execution Time - {connectivity}-Connectivity"
        )

        plt.xlabel("Number of Pixels")

        plt.ylabel("Average Execution Time (ms)")

        plt.legend()

        plt.grid(True)

        plt.tight_layout()

        filename = os.path.join(
            OUTPUT_FOLDER,
            f"execution_time_{connectivity}.png"
        )

        plt.savefig(filename, dpi=300)

        plt.close()

        print(f"Saved: {filename}")


# 4. GENERATE MEMORY CONSUMPTION GRAPHS

def plot_memory_usage(results):

    for connectivity in CONNECTIVITIES:

        plt.figure(figsize=(9, 6))

        for algorithm in ALGORITHMS:

            data = [
                row for row in results
                if row["connectivity"] == connectivity
                and row["algorithm"] == algorithm
            ]

            data.sort(key=lambda row: row["pixels"])

            pixels = [row["pixels"] for row in data]

            memory = [row["memory"] for row in data]

            plt.plot(
                pixels,
                memory,
                marker="o",
                label=algorithm
            )

        plt.title(
            f"Memory Consumption - {connectivity}-Connectivity"
        )

        plt.xlabel("Number of Pixels")

        plt.ylabel("Peak Memory (KB)")

        plt.legend()

        plt.grid(True)

        plt.tight_layout()

        filename = os.path.join(
            OUTPUT_FOLDER,
            f"memory_usage_{connectivity}.png"
        )

        plt.savefig(filename, dpi=300)

        plt.close()

        print(f"Saved: {filename}")


# 5. MAIN

if __name__ == "__main__":

    os.makedirs(OUTPUT_FOLDER, exist_ok=True)

    results = load_results()

    if not results:

        print("No successful scalability results found.")

    else:

        print(f"Loaded {len(results)} measurements.")

        plot_execution_time(results)

        plot_memory_usage(results)

        print("\nAnalysis completed successfully!")
