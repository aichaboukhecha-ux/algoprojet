import sys
import os

sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
)

from union_find import connected_component_labeling
from itertools import product


def count_labels(labels):
    return {
        value
        for row in labels
        for value in row
        if value != 0
    }

# TEST 1: All background


img = [
    [0, 0, 0],
    [0, 0, 0]
]

labels, n = connected_component_labeling(img, 4)

assert n == 0
assert count_labels(labels) == set()

print("Test 1 (all background)                    OK")


# TEST 2: Single foreground pixel

img = [[1]]

labels, n = connected_component_labeling(img, 4)

assert n == 1
assert labels == [[1]]

print("Test 2 (single pixel)                      OK")


# TEST 3: Four isolated pixels

img = [
    [1, 0, 1],
    [0, 0, 0],
    [1, 0, 1]
]

labels4, n4 = connected_component_labeling(img, 4)
labels8, n8 = connected_component_labeling(img, 8)

assert n4 == 4
assert n8 == 4

print("Test 3 (four isolated pixels)              OK")


# TEST 4: Diagonal chain


img = [
    [1, 0, 0],
    [0, 1, 0],
    [0, 0, 1]
]

labels4, n4 = connected_component_labeling(img, 4)
labels8, n8 = connected_component_labeling(img, 8)

assert n4 == 3
assert n8 == 1

print("Test 4 (diagonal chain)                    OK")


# TEST 5: Solid 3x3 square

img = [
    [1, 1, 1],
    [1, 1, 1],
    [1, 1, 1]
]

labels4, n4 = connected_component_labeling(img, 4)
labels8, n8 = connected_component_labeling(img, 8)

assert n4 == 1
assert n8 == 1

print("Test 5 (solid square)                      OK")


# TEST 6: Multiple components


img = [
    [1, 1, 0, 0, 1, 1],
    [1, 1, 0, 0, 1, 1],
    [0, 0, 0, 0, 0, 0],
    [1, 1, 1, 1, 1, 1]
]

labels, n = connected_component_labeling(img, 4)

assert n == 3

print("Test 6 (multiple components)               OK")


# TEST 7: Label consistency


img = [
    [1, 1, 1, 0, 0],
    [1, 0, 1, 0, 1],
    [1, 1, 1, 0, 1],
    [0, 0, 0, 1, 1]
]

labels, n = connected_component_labeling(img, 8)

for r, c in product(range(len(img)), range(len(img[0]))):

    if labels[r][c] != 0:
        assert img[r][c] == 1

assert len(count_labels(labels)) == n

print("Test 7 (label consistency)                 OK")



# TEST 8: Minimal 2x2 diagonal


img = [
    [1, 0],
    [0, 1]
]

_, n4 = connected_component_labeling(img, 4)
_, n8 = connected_component_labeling(img, 8)

assert n4 == 2
assert n8 == 1

print("Test 8 (2x2 diagonal)                      OK")



# TEST 9: Invalid connectivity


try:
    connected_component_labeling([[1, 0]], 6)
    raise AssertionError("Expected ValueError")

except ValueError:
    pass

print("Test 9 (invalid connectivity)              OK")



# TEST 10: Empty image


labels, n = connected_component_labeling([], 4)

assert labels == []
assert n == 0

print("Test 10 (empty image)                      OK")



# TEST 11: Invalid binary values


try:
    connected_component_labeling([[0, 2]], 4)
    raise AssertionError("Expected ValueError")

except ValueError:
    pass

print("Test 11 (invalid pixel value)              OK")



# TEST 12: Non rectangular image


try:
    connected_component_labeling([[1, 0], [1]], 4)
    raise AssertionError("Expected ValueError")

except ValueError:
    pass

print("Test 12 (non rectangular image)            OK")


print("\nAll Union-Find tests passed!")