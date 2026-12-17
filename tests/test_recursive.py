import os
import sys
import unittest
from itertools import product

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from recursive_dfs import connected_component_labeling


def count_labels(labels):
    """Return the set of distinct non-zero labels present."""
    return {v for row in labels for v in row if v != 0}


class TestRecursiveDFS(unittest.TestCase):

    def test_all_background(self):
        img = [[0, 0, 0], [0, 0, 0]]
        labels, n = connected_component_labeling(img, 4)
        self.assertEqual(n, 0)
        self.assertEqual(count_labels(labels), set())

    def test_single_pixel(self):
        img = [[1]]
        labels, n = connected_component_labeling(img, 4)
        self.assertEqual(n, 1)
        self.assertEqual(labels, [[1]])

    def test_four_corners(self):
        img = [
            [1, 0, 1],
            [0, 0, 0],
            [1, 0, 1],
        ]
        _, n4 = connected_component_labeling(img, 4)
        _, n8 = connected_component_labeling(img, 8)
        self.assertEqual(n4, 4)
        self.assertEqual(n8, 4)

    def test_diagonal_chain(self):
        img = [
            [1, 0, 0],
            [0, 1, 0],
            [0, 0, 1],
        ]
        labels8, n8 = connected_component_labeling(img, 8)
        self.assertEqual(n8, 1)
        self.assertEqual(labels8[0][0], labels8[1][1])
        self.assertEqual(labels8[1][1], labels8[2][2])

        _, n4 = connected_component_labeling(img, 4)
        self.assertEqual(n4, 3)

    def test_solid_square(self):
        img = [
            [1, 1, 1],
            [1, 1, 1],
            [1, 1, 1],
        ]
        labels, n4 = connected_component_labeling(img, 4)
        self.assertEqual(n4, 1)
        self.assertEqual(labels, [[1, 1, 1]] * 3)
        _, n8 = connected_component_labeling(img, 8)
        self.assertEqual(n8, 1)

    def test_two_blocks_and_row(self):
        img = [
            [1, 1, 0, 0, 1, 1],
            [1, 1, 0, 0, 1, 1],
            [0, 0, 0, 0, 0, 0],
            [1, 1, 1, 1, 1, 1],
        ]
        _, n = connected_component_labeling(img, 4)
        self.assertEqual(n, 3)

    def test_label_consistency(self):
        img = [
            [1, 1, 1, 0, 0],
            [1, 0, 1, 0, 1],
            [1, 1, 1, 0, 1],
            [0, 0, 0, 1, 1],
        ]
        labels, n = connected_component_labeling(img, 8)
        for r, c in product(range(len(img)), range(len(img[0]))):
            if labels[r][c] != 0:
                self.assertEqual(img[r][c], 1)
        self.assertEqual(len(count_labels(labels)), n)

    def test_minimal_diagonal(self):
        img = [[1, 0], [0, 1]]
        _, n4 = connected_component_labeling(img, 4)
        _, n8 = connected_component_labeling(img, 8)
        self.assertEqual(n4, 2)
        self.assertEqual(n8, 1)

    def test_invalid_connectivity(self):
        with self.assertRaises(ValueError):
            connected_component_labeling([[1, 0]], connectivity=6)

    def test_empty_image(self):
        labels, n = connected_component_labeling([], 4)
        self.assertEqual(labels, [])
        self.assertEqual(n, 0)


if __name__ == "__main__":
    unittest.main()
