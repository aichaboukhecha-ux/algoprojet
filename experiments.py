
import time
import csv
import tracemalloc

from image_generator import (
    generate_binary_image,
    generate_isolated_pixels,
    generate_many_components,
    generate_large_region,
    generate_spiral_pattern,
    generate_varied_shapes
)

from iterative_dfs import ccl_iterative_dfs

from recursive_dfs import (
    connected_component_labeling as recursive_dfs
)

from union_find import (
    connected_component_labeling as union_find
)

from verification import verify_ccl


# 1. ALGORITHMS TO COMPARE

algorithms = {
    "Iterative DFS": ccl_iterative_dfs,
    "Recursive DFS": recursive_dfs,
    "Union-Find": union_find
}


# 2. EXPERIMENTAL SETTINGS

REPETITIONS = 5

SIZES = [
    (100, 100),
    (200, 200),
    (400, 400),
    (800, 800)
]

DENSITIES = [10, 50, 90]

CSV_FILE = "results.csv"


# 3. MEASURE EXECUTION TIME

def measure_execution_time(algorithm, image, connectivity):

    total_time = 0

    for _ in range(REPETITIONS):

        start = time.perf_counter()

        algorithm(image, connectivity)

        end = time.perf_counter()

        total_time += end - start

    average_time = total_time / REPETITIONS

    return average_time


# 4. MEASURE MEMORY CONSUMPTION

def measure_memory(algorithm, image, connectivity):

    tracemalloc.start()

    try:

        algorithm(image, connectivity)

        current_memory, peak_memory = tracemalloc.get_traced_memory()

    finally:

        tracemalloc.stop()

    peak_memory_kb = peak_memory / 1024

    return peak_memory_kb


# 5. TEST AND MEASURE ONE ALGORITHM

def test_algorithm(
    name,
    algorithm,
    image,
    connectivity,
    image_name,
    density=None
):

    height = len(image)
    width = len(image[0])

    result = {
        "Image": image_name,
        "Height": height,
        "Width": width,
        "Total Pixels": height * width,
        "Density (%)": density,
        "Connectivity": connectivity,
        "Algorithm": name,
        "Components": "",
        "Verification": "",
        "Average Time (ms)": "",
        "Peak Memory (KB)": "",
        "Status": "Failed",
        "Error": ""
    }
    print(f"Running {name}...", flush=True)

    try:

        # Verify algorithm correctness first
        labels, num_components = algorithm(image, connectivity)

        result["Components"] = num_components

        valid, message = verify_ccl(
            image,
            labels,
            num_components,
            connectivity
        )

        result["Verification"] = message

        if not valid:
            raise AssertionError(message)

        # Measure execution time
        average_time = measure_execution_time(
            algorithm,
            image,
            connectivity
        )

        # Measure memory separately
        peak_memory = measure_memory(
            algorithm,
            image,
            connectivity
        )

        result["Average Time (ms)"] = average_time * 1000

        result["Peak Memory (KB)"] = peak_memory

        result["Status"] = "Success"

        print(f"{name}:")
        print(f"  Components: {num_components}")
        print(f"  Verification: {message}")
        print(f"  Average time: {average_time * 1000:.6f} ms")
        print(f"  Peak memory: {peak_memory:.2f} KB")

    except RecursionError:

        result["Error"] = "Recursion limit reached"

        print(f"{name}:")
        print("  ERROR: Recursion limit reached")

    except AssertionError as error:

        result["Error"] = str(error)

        print(f"{name}:")
        print(f"  ERROR: Verification failed: {error}")

    return result


# 6. TEST DIFFERENT IMAGE STRUCTURES

def run_experiment():

    print("\n========== STRUCTURED PATTERN EXPERIMENTS ==========\n")

    images = {
        "Binary Image (5x5)": generate_binary_image(
            5, 5, 40, seed=42
        ),

        "Isolated Pixels (200x200)": generate_isolated_pixels(
            200, 200
        ),

        "Many Components (200x200)": generate_many_components(
            200, 200, 2
        ),

        "Large Region (200x200)": generate_large_region(
            200, 200
        ),

        "Spiral Pattern (200x200)": generate_spiral_pattern(
            200, 200
        ),

        "Varied Shapes (200x200)": generate_varied_shapes(
            200, 200
        )
    }

    results = []

    for image_name, image in images.items():

        print(f"\nIMAGE: {image_name}")

        for connectivity in (4, 8):

            print(f"\nConnectivity: {connectivity}")

            for algorithm_name, algorithm in algorithms.items():

                result = test_algorithm(
                    algorithm_name,
                    algorithm,
                    image,
                    connectivity,
                    image_name
                )

                results.append(result)

    return results


# 7. SCALABILITY EXPERIMENT

def run_scalability_experiment():

    print("\n========== SCALABILITY EXPERIMENT ==========\n")

    results = []

    for height, width in SIZES:

        for density in DENSITIES:

            print(f"\nIMAGE SIZE: {height} x {width}")
            print(f"FOREGROUND DENSITY: {density}%")

            image = generate_binary_image(
                height,
                width,
                density,
                seed=42
            )

            print(f"Total pixels: {height * width}")

            for connectivity in (4, 8):

                print(f"\nConnectivity: {connectivity}")

                for algorithm_name, algorithm in algorithms.items():

                    result = test_algorithm(
                        algorithm_name,
                        algorithm,
                        image,
                        connectivity,
                        "Scalability",
                        density
                    )

                    results.append(result)

    return results


# 8. SAVE RESULTS TO CSV

def save_results(results):

    if not results:
        print("No results to save.")
        return

    fieldnames = results[0].keys()

    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(results)

    print(f"\nResults successfully saved to {CSV_FILE}")


# 9. MAIN

if __name__ == "__main__":

    all_results = []

    # Run basic experiments
    all_results.extend(run_experiment())

    # Run scalability experiments
    all_results.extend(run_scalability_experiment())

    # Save all measurements
    save_results(all_results)

    print("\n========== EXPERIMENTS COMPLETED ==========")
