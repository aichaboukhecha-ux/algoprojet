
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from iterative_dfs import ccl_iterative_dfs
from recursive_dfs import connected_component_labeling as recursive_dfs
from union_find import connected_component_labeling as union_find
from verification import verify_ccl


algorithms = {
    "Iterative DFS": ccl_iterative_dfs,
    "Recursive DFS": recursive_dfs,
    "Union-Find": union_find
}


images = [
    [
        [0, 0, 0],
        [0, 0, 0]
    ],
    [
        [1]
    ],
    [
        [1, 0],
        [0, 1]
    ],
    [
        [1, 1, 0, 0, 1],
        [1, 1, 0, 0, 1],
        [0, 0, 0, 0, 0],
        [1, 1, 1, 1, 1]
    ],
    [
        [1, 1, 1],
        [1, 1, 1],
        [1, 1, 1]
    ],
    []
]


class TestCCLVerification(unittest.TestCase):

    def test_all_algorithms(self):

        for name, algorithm in algorithms.items():

            for connectivity in (4, 8):

                for image in images:

                    with self.subTest(
                        algorithm=name,
                        connectivity=connectivity,
                        image=image
                    ):

                        labels, n = algorithm(image, connectivity)

                        valid, message = verify_ccl(
                            image, labels, n, connectivity
                        )

                        self.assertTrue(valid, f"{name}: {message}")

    def test_wrong_labels(self):

        image = [
            [1, 0],
            [0, 1]
        ]

        labels = [
            [1, 0],
            [0, 2]
        ]

        valid, message = verify_ccl(image, labels, 2, 8)

        self.assertFalse(valid)

    def test_background_label(self):

        image = [[0, 1]]
        labels = [[2, 1]]

        valid, message = verify_ccl(image, labels, 2, 4)

        self.assertFalse(valid)

    def test_foreground_label(self):

        image = [[1, 0]]
        labels = [[0, 0]]

        valid, message = verify_ccl(image, labels, 0, 4)

        self.assertFalse(valid)


if __name__ == "__main__":
    unittest.main()
