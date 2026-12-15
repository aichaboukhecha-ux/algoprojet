
import random


# 1. Generate a random binary image
def generate_binary_image(height, width, density, seed=None):

    if height <= 0 or width <= 0:
        raise ValueError("Height and width must be positive")

    if not 0 <= density <= 100:
        raise ValueError("Density must be between 0 and 100")

    rng = random.Random(seed)

    image = []

    for i in range(height):
        row = []

        for j in range(width):
            if rng.random() < density / 100:
                row.append(1)
            else:
                row.append(0)

        image.append(row)

    return image


# 2. Generate an image containing isolated pixels
def generate_isolated_pixels(height, width):

    if height <= 0 or width <= 0:
        raise ValueError("Height and width must be positive")

    image = [[0 for _ in range(width)] for _ in range(height)]

    for i in range(0, height, 2):
        for j in range(0, width, 2):
            image[i][j] = 1

    return image


# 3. Generate an image containing many small components
def generate_many_components(height, width, block_size=2):

    if height <= 0 or width <= 0 or block_size <= 0:
        raise ValueError("Dimensions and block_size must be positive")

    image = [[0 for _ in range(width)] for _ in range(height)]

    for i in range(0, height - block_size + 1, block_size + 1):
        for j in range(0, width - block_size + 1, block_size + 1):

            for r in range(i, i + block_size):
                for c in range(j, j + block_size):
                    image[r][c] = 1

    return image


# 4. Generate an image containing one large connected region
def generate_large_region(height, width):

    if height <= 0 or width <= 0:
        raise ValueError("Dimensions must be positive")

    return [[1 for _ in range(width)] for _ in range(height)]


# 5. Test all image generators
if __name__ == "__main__":

    print("--- BINARY IMAGE ---")
    image = generate_binary_image(5, 5, 40, seed=42)

    for row in image:
        print(row)

    print("\n--- ISOLATED PIXELS ---")
    image = generate_isolated_pixels(5, 5)

    for row in image:
        print(row)

    print("\n--- MANY COMPONENTS ---")
    image = generate_many_components(8, 8, block_size=2)

    for row in image:
        print(row)

    print("\n--- LARGE REGION ---")
    image = generate_large_region(5, 5)

    for row in image:
        print(row)

    print("\n--- REPRODUCIBILITY TEST ---")
    image1 = generate_binary_image(5, 5, 40, seed=42)
    image2 = generate_binary_image(5, 5, 40, seed=42)

    print(image1 == image2)
