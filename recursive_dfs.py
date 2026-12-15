import sys
from typing import Tuple


<<<<<<< HEAD
=======
sys.setrecursionlimit(1_000_000)

>>>>>>> origin/main
NEIGHBOURS_4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]
NEIGHBOURS_8 = NEIGHBOURS_4 + [(-1, -1), (-1, 1), (1, -1), (1, 1)]


def _get_neighbours(connectivity: int):
    if connectivity == 4:
        return NEIGHBOURS_4
    elif connectivity == 8:
        return NEIGHBOURS_8
    else:
        raise ValueError("connectivity must be 4 or 8")


def _dfs_recursive(image, labels, row, col, current_label, neighbours):
    """
    Recursive DFS: labels (row, col) with current_label,
    then recurses on all connected neighbours that are
    foreground (1) and not yet labelled.
    """
    rows, cols = len(image), len(image[0])
    labels[row][col] = current_label

    for dr, dc in neighbours:
        nr, nc = row + dr, col + dc
        # Inside bounds ?
        if 0 <= nr < rows and 0 <= nc < cols:
            # Foreground and not yet labelled ?
            if image[nr][nc] == 1 and labels[nr][nc] == 0:
                _dfs_recursive(image, labels, nr, nc, current_label, neighbours)


def connected_component_labeling(image, connectivity: int = 8) -> Tuple[list, int]:
    
    if not image or not image[0]:
        return [], 0

    if connectivity not in (4, 8):
        raise ValueError("connectivity must be 4 or 8")

    neighbours = _get_neighbours(connectivity)
    rows, cols = len(image), len(image[0])
    labels = [[0] * cols for _ in range(rows)]
    current_label = 0

    for r in range(rows):
        for c in range(cols):
            if image[r][c] == 1 and labels[r][c] == 0:
                current_label += 1
                _dfs_recursive(image, labels, r, c, current_label, neighbours)

    return labels, current_label
