

import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from recursive_dfs import connected_component_labeling
from itertools import product



def count_labels(labels):
    """Return the set of distinct non-zero labels present."""
    return {v for row in labels for v in row if v != 0}



# Test 1: image with only background

img = [
    [0, 0, 0],
    [0, 0, 0],
]
labels, n = connected_component_labeling(img, 4)
assert n == 0, f"Test 1: expected 0 components, got {n}"
assert count_labels(labels) == set()
print("Test 1 (all background)                        OK")



# Test 2: single foreground pixel

img = [[1]]
labels, n = connected_component_labeling(img, 4)
assert n == 1, f"Test 2: expected 1 component, got {n}"
assert labels == [[1]]
print("Test 2 (single pixel)                          OK")



# Test 3: 4 isolated pixels at the corners -> 4 components in 4-connectivity

img = [
    [1, 0, 1],
    [0, 0, 0],
    [1, 0, 1],
]
labels, n = connected_component_labeling(img, 4)
assert n == 4, f"Test 3: expected 4 components (4-conn), got {n}"
# In 4-connectivity, corners never touch, so also 4 with 8-connectivity
labels8, n8 = connected_component_labeling(img, 8)
assert n8 == 4, f"Test 3b: expected 4 components (8-conn, gap = 2), got {n8}"
print("Test 3 (4 corners, gap=2, both modes)          OK")


# Test 4: diagonal chain -> 1 component in 8-conn, 3 in 4-conn
# Pixels (0,0), (1,1), (2,2) are diagonally adjacent (gap = 1).

img = [
    [1, 0, 0],
    [0, 1, 0],
    [0, 0, 1],
]
labels8, n8 = connected_component_labeling(img, 8)
assert n8 == 1, f"Test 4: expected 1 component (8-conn), got {n8}"
assert labels8[0][0] == labels8[1][1] == labels8[2][2]

labels4, n4 = connected_component_labeling(img, 4)
assert n4 == 3, f"Test 4b: expected 3 components (4-conn), got {n4}"
print("Test 4 (diagonal chain: 8-conn=1, 4-conn=3)    OK")


# Test 5: solid 3x3 square -> 1 component in both modes

img = [
    [1, 1, 1],
    [1, 1, 1],
    [1, 1, 1],
]
labels, n = connected_component_labeling(img, 4)
assert n == 1, f"Test 5: expected 1 component, got {n}"
assert labels == [[1, 1, 1]] * 3
labels8, n8 = connected_component_labeling(img, 8)
assert n8 == 1
print("Test 5 (solid 3x3 square)                      OK")


# Test 6: two blocks + one row -> 3 components in 4-connectivity

img = [
    [1, 1, 0, 0, 1, 1],
    [1, 1, 0, 0, 1, 1],
    [0, 0, 0, 0, 0, 0],
    [1, 1, 1, 1, 1, 1],
]
labels, n = connected_component_labeling(img, 4)
assert n == 3, f"Test 6: expected 3 components, got {n}"
print("Test 6 (two blocks + one row, 4-conn)          OK")


# Test 7: label consistency check (label present => foreground pixel)

img = [
    [1, 1, 1, 0, 0],
    [1, 0, 1, 0, 1],
    [1, 1, 1, 0, 1],
    [0, 0, 0, 1, 1],
]
labels, n = connected_component_labeling(img, 8)
for r, c in product(range(len(img)), range(len(img[0]))):
    if labels[r][c] != 0:
        assert img[r][c] == 1, f"Test 7: label on background at ({r},{c})"
assert len(count_labels(labels)) == n, "Test 7: label count mismatch"
print("Test 7 (label consistency)                     OK")


# Test 8: minimal 2x2 diagonal — smallest illustration of 4 vs 8 difference

img = [
    [1, 0],
    [0, 1],
]
_, n4 = connected_component_labeling(img, 4)
_, n8 = connected_component_labeling(img, 8)
assert n4 == 2, f"Test 8: expected 2 components (4-conn), got {n4}"
assert n8 == 1, f"Test 8: expected 1 component (8-conn), got {n8}"
print("Test 8 (2x2 diagonal: 4-conn=2, 8-conn=1)      OK")


# Test 9: input validation

try:
    connected_component_labeling([[1, 0]], connectivity=6)
    raise AssertionError("Test 9: expected ValueError for connectivity=6")
except ValueError:
    pass
print("Test 9 (invalid connectivity raises)           OK")


# Test 10: empty image

labels, n = connected_component_labeling([], 4)
assert labels == [] and n == 0, "Test 10: empty image should return ([], 0)"
print("Test 10 (empty image)                          OK")


print("\n All tests passed.")