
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


# 5. Generate a complex spiral pattern (single long winding component)
def generate_spiral_pattern(height, width):

    if height <= 0 or width <= 0:
        raise ValueError("Dimensions must be positive")

    image = [[0 for _ in range(width)] for _ in range(height)]
    top, bottom = 0, height - 1
    left, right = 0, width - 1

    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            image[top][c] = 1
        top += 1

        for r in range(top, bottom + 1):
            image[r][right] = 1
        right -= 1

        if top <= bottom:
            for c in range(right, left - 1, -1):
                image[bottom][c] = 1
            bottom -= 1

        if left <= right:
            for r in range(bottom, top, -1):
                image[r][left] = 1
            left += 1

        # Leave a 1-pixel corridor and bridge into the next inner turn
        if top + 1 <= bottom - 1 and left + 1 <= right - 1:
            image[top + 1][left] = 1

        top += 1
        left += 1
        bottom -= 1
        right -= 1

    return image


# 6. Generate an image with components of varied shapes and sizes
def generate_varied_shapes(height, width):

    if height <= 0 or width <= 0:
        raise ValueError("Dimensions must be positive")

    image = [[0 for _ in range(width)] for _ in range(height)]

    # Repeating 10x10 tiles containing separated shapes of varied sizes:
    # 1x1 dot, 1x3 bar, 3x1 bar, L-shape, 3x3 hollow frame, 3x3 block, 3x4 block
    shapes = [
        [(0, 0)],
        [(0, 2), (0, 3), (0, 4)],
        [(0, 7), (1, 7), (2, 7)],
        [(2, 0), (3, 0), (4, 0), (4, 1)],
        [(2, 3), (2, 4), (2, 5), (3, 3), (3, 5), (4, 3), (4, 4), (4, 5)],
        [(6, 0), (6, 1), (6, 2), (7, 0), (7, 1), (7, 2), (8, 0), (8, 1), (8, 2)],
        [(6, 4), (6, 5), (6, 6), (6, 7),
         (7, 4), (7, 5), (7, 6), (7, 7),
         (8, 4), (8, 5), (8, 6), (8, 7)],
    ]

    for tile_r in range(0, height, 10):
        for tile_c in range(0, width, 10):
            for shape in shapes:
                for dr, dc in shape:
                    r, c = tile_r + dr, tile_c + dc
                    if r < height and c < width:
                        image[r][c] = 1

    return image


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
