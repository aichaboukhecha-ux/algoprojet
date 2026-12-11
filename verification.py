
def verify_ccl(image, labels, num_components, connectivity):

    if connectivity not in (4, 8):
        return False, "Invalid connectivity"

    if not isinstance(num_components, int) or num_components < 0:
        return False, "Invalid number of components"

    if not image or not image[0]:
        if labels == [] and num_components == 0:
            return True, "Validation passed"
        return False, "Invalid empty image result"

    rows = len(image)
    cols = len(image[0])

    if any(len(row) != cols for row in image):
        return False, "Image must be rectangular"

    if any(pixel not in (0, 1) for row in image for pixel in row):
        return False, "Image must be binary"

    if len(labels) != rows:
        return False, "Incorrect number of rows"

    if any(len(row) != cols for row in labels):
        return False, "Incorrect number of columns"

    for r in range(rows):
        for c in range(cols):
            if image[r][c] == 0 and labels[r][c] != 0:
                return False, "Background pixel has a label"

            if image[r][c] == 1:
                if not isinstance(labels[r][c], int) or labels[r][c] <= 0:
                    return False, "Foreground pixel has an invalid label"

    if connectivity == 4:
        neighbours = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    else:
        neighbours = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]

    visited = [[False] * cols for _ in range(rows)]

    component_labels = {}
    label_components = {}

    component_count = 0

    for r in range(rows):
        for c in range(cols):

            if image[r][c] == 1 and not visited[r][c]:

                component_count += 1
                stack = [(r, c)]
                visited[r][c] = True

                while stack:

                    x, y = stack.pop()
                    label = labels[x][y]

                    if component_count not in component_labels:
                        component_labels[component_count] = set()

                    if label not in label_components:
                        label_components[label] = set()

                    component_labels[component_count].add(label)
                    label_components[label].add(component_count)

                    for dx, dy in neighbours:

                        nx = x + dx
                        ny = y + dy

                        if 0 <= nx < rows and 0 <= ny < cols:

                            if image[nx][ny] == 1 and not visited[nx][ny]:
                                visited[nx][ny] = True
                                stack.append((nx, ny))

    if component_count != num_components:
        return False, "Incorrect number of components"

    if len(label_components) != num_components:
        return False, "Incorrect number of labels"

    for component in component_labels.values():
        if len(component) != 1:
            return False, "A component has different labels"

    for label in label_components.values():
        if len(label) != 1:
            return False, "Different components share the same label"

    return True, "Validation passed"
