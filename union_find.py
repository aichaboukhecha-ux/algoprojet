# Connected Component Labeling using Union-Find

class UnionFind:

    def __init__(self):
        self.parent = [0]
        self.rank = [0]

    # Create a new independent set
    def make_set(self):
        label = len(self.parent)

        self.parent.append(label)
        self.rank.append(0)

        return label

    # Find with Path Compression
    def find(self, x):

        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])

        return self.parent[x]

    # Union by Rank
    def union(self, x, y):

        root_x = self.find(x)
        root_y = self.find(y)

        if root_x == root_y:
            return

        if self.rank[root_x] < self.rank[root_y]:
            self.parent[root_x] = root_y

        elif self.rank[root_x] > self.rank[root_y]:
            self.parent[root_y] = root_x

        else:
            self.parent[root_y] = root_x
            self.rank[root_x] += 1

# Get previously processed neighbours


def get_previous_neighbours(connectivity):

    if connectivity == 4:
        return [
            (-1, 0),   # Up
            (0, -1)    # Left
        ]

    elif connectivity == 8:
        return [
            (-1, -1),  # Upper-left
            (-1, 0),   # Up
            (-1, 1),   # Upper-right
            (0, -1)    # Left
        ]

    else:
        raise ValueError("Connectivity must be 4 or 8")

# Connected Component Labeling
# using Union-Find


def connected_component_labeling(image, connectivity=8):

    # Handle empty image
    if not image or not image[0]:
        return [], 0

    if connectivity not in (4, 8):
        raise ValueError("Connectivity must be 4 or 8")

    rows = len(image)
    cols = len(image[0])

    # Validate image dimensions and binary values
    for row in image:
        if len(row) != cols:
            raise ValueError("Image must be rectangular")

        if any(pixel not in (0, 1) for pixel in row):
            raise ValueError("Image must contain only 0 and 1")

    neighbours = get_previous_neighbours(connectivity)

    # Initialize structures
    labels = [[0] * cols for _ in range(rows)]
    uf = UnionFind()

   
    # PASS 1: Assign provisional labels
    

    for r in range(rows):
        for c in range(cols):

            # Background pixel
            if image[r][c] == 0:
                continue

            neighbour_labels = []

            # Examine previously processed neighbours
            for dr, dc in neighbours:

                nr = r + dr
                nc = c + dc

                if 0 <= nr < rows and 0 <= nc < cols:

                    if labels[nr][nc] != 0:
                        neighbour_labels.append(labels[nr][nc])

            # No foreground neighbour
            if not neighbour_labels:

                labels[r][c] = uf.make_set()

            else:

                # Assign the first neighbour's label
                labels[r][c] = neighbour_labels[0]

                # Merge all equivalent labels
                for label in neighbour_labels[1:]:

                    uf.union(neighbour_labels[0], label)

    
    # PASS 2: Resolve labels and compact them
  

    final_labels = {}
    current_label = 0

    for r in range(rows):
        for c in range(cols):

            if labels[r][c] != 0:

                # Find the representative
                root = uf.find(labels[r][c])

                # Give each component a consecutive label
                if root not in final_labels:

                    current_label += 1
                    final_labels[root] = current_label

                labels[r][c] = final_labels[root]

    return labels, current_label