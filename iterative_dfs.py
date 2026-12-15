
def _neighbor_offsets(connectivity):
    if connectivity == 4:
        return ((-1, 0), (1, 0), (0, -1), (0, 1))
    if connectivity == 8:
        return (
            (-1, 0), (1, 0), (0, -1), (0, 1),
            (-1, -1), (-1, 1), (1, -1), (1, 1),
        )
    raise ValueError("connectivity must be 4 or 8")


def ccl_iterative_dfs(image, connectivity=4):
    offsets = _neighbor_offsets(connectivity)

    H = len(image)
    if H == 0:
        return [], 0

    W = len(image[0])
    if W == 0:
        return [[] for _ in range(H)], 0

    labels = [[0] * W for _ in range(H)]
    current_label = 0

    for i in range(H):
        for j in range(W):
            # Start a new component only on an unlabeled foreground pixel.
            if image[i][j] == 1 and labels[i][j] == 0:
                current_label += 1
                labels[i][j] = current_label
                stack = [(i, j)]

                while stack:
                    r, c = stack.pop()

                    for dr, dc in offsets:
                        nr, nc = r + dr, c + dc

                        if 0 <= nr < H and 0 <= nc < W:
                            if image[nr][nc] == 1 and labels[nr][nc] == 0:
                                # Label when pushing to avoid duplicate pushes.
                                labels[nr][nc] = current_label
                                stack.append((nr, nc))

    return labels, current_label
