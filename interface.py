"""Common interface between the application and the CCL algorithms.

Every algorithm is exposed through the same signature:

    algorithm(image, connectivity) -> (labels, num_components)

where `image` is a list of lists of 0/1, `connectivity` is 4 or 8, `labels`
is a list of lists of the same size (0 = background, 1..N = components) and
`num_components` is N.

This module wraps the three implementations (each lives in its own module),
runs them safely, verifies their output and renders images for display.
"""

import time
import zlib
import struct

from iterative_dfs import ccl_iterative_dfs
from recursive_dfs import connected_component_labeling as recursive_dfs
from union_find import connected_component_labeling as union_find
from verification import verify_ccl


# ---------------------------------------------------------------------------
# 1. Algorithm registry (single place that knows the three implementations)
# ---------------------------------------------------------------------------

ALGORITHMS = {
    "iterative": ("Iterative DFS", ccl_iterative_dfs),
    "recursive": ("Recursive DFS", recursive_dfs),
    "unionfind": ("Union-Find", union_find),
}

CONNECTIVITIES = (4, 8)


def algorithm_names():
    return list(ALGORITHMS.keys())


# ---------------------------------------------------------------------------
# 2. Input handling
# ---------------------------------------------------------------------------

def validate_image(image):
    """Raise ValueError unless `image` is a rectangular 0/1 matrix."""
    if not image or not image[0]:
        raise ValueError("Image is empty")
    width = len(image[0])
    for row in image:
        if len(row) != width:
            raise ValueError("Image must be rectangular")
        if any(p not in (0, 1) for p in row):
            raise ValueError("Image must contain only 0 and 1")


def parse_image_text(text):
    """Parse a text image: one row per line, pixels as 0/1 (spaces or commas
    between pixels are allowed). '#' and '.' are also accepted for 1 and 0."""
    image = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("//"):
            continue
        row = []
        for ch in line:
            if ch in "01":
                row.append(int(ch))
            elif ch == "#":
                row.append(1)
            elif ch == ".":
                row.append(0)
            elif ch in " ,;\t[]":
                continue
            else:
                raise ValueError(f"Unexpected character {ch!r} in image")
        if row:
            image.append(row)
    validate_image(image)
    return image


def load_image_file(path):
    """Load a binary image from a text file (0/1 rows)."""
    with open(path, "r", encoding="utf-8") as f:
        return parse_image_text(f.read())


# The example given in the project brief (expected: 4 components, 4-conn.)
BRIEF_EXAMPLE = [
    [1, 1, 0, 0, 1, 0],
    [1, 0, 0, 1, 1, 0],
    [0, 0, 0, 0, 0, 0],
    [1, 1, 0, 1, 0, 0],
    [0, 1, 0, 1, 1, 0],
]


# ---------------------------------------------------------------------------
# 3. Running, timing and verifying one algorithm
# ---------------------------------------------------------------------------

def run_algorithm(key, image, connectivity, repeat=1):
    """Run one algorithm and verify its output.

    Returns a dict:
        name, key, connectivity, labels, components, time_ms,
        valid (bool), message (verification message), error (None or str)
    A RecursionError (recursive DFS on a large component) is reported in
    `error` instead of crashing the application.
    """
    name, func = ALGORITHMS[key]
    result = {
        "key": key, "name": name, "connectivity": connectivity,
        "labels": None, "components": None, "time_ms": None,
        "valid": False, "message": "", "error": None,
    }
    try:
        labels, count = func(image, connectivity)
        best = None
        for _ in range(max(1, repeat)):
            start = time.perf_counter()
            func(image, connectivity)
            elapsed = time.perf_counter() - start
            best = elapsed if best is None else min(best, elapsed)
        valid, message = verify_ccl(image, labels, count, connectivity)
        result.update(labels=labels, components=count, time_ms=best * 1000,
                      valid=valid, message=message)
    except RecursionError:
        result["error"] = "Recursion limit reached"
        result["message"] = "Recursion limit reached"
    except ValueError as exc:
        result["error"] = str(exc)
        result["message"] = str(exc)
    return result


def compare(image, keys=None, connectivities=CONNECTIVITIES, repeat=3):
    """Run several algorithms in both connectivity modes on the same image.

    Returns a list of result dicts (see run_algorithm).
    """
    validate_image(image)
    keys = keys or algorithm_names()
    return [run_algorithm(k, image, c, repeat)
            for c in connectivities for k in keys]


def agreement(results):
    """For each connectivity, tell whether all successful algorithms found
    the same number of components. Returns {connectivity: bool}."""
    out = {}
    for conn in sorted({r["connectivity"] for r in results}):
        counts = {r["components"] for r in results
                  if r["connectivity"] == conn and r["error"] is None}
        out[conn] = len(counts) <= 1
    return out


# ---------------------------------------------------------------------------
# 4. Display: terminal
# ---------------------------------------------------------------------------

# Distinct ANSI 256-colour codes cycled over the labels.
_PALETTE = [196, 46, 33, 226, 201, 51, 208, 129, 118, 214, 39, 160, 82, 99]


def _cell(value, use_color, width):
    if value == 0:
        return ".".rjust(width)
    text = str(value).rjust(width)
    if use_color:
        return f"\x1b[38;5;{_PALETTE[(value - 1) % len(_PALETTE)]}m{text}\x1b[0m"
    return text


def format_image(image):
    """ASCII view of the binary input ('#' = foreground, '.' = background)."""
    return "\n".join("".join("#" if p else "." for p in row) for row in image)


def format_labels(labels, use_color=False):
    """Text view of the labeled image (0 shown as '.')."""
    width = max([len(str(v)) for row in labels for v in row] + [1])
    return "\n".join(
        " ".join(_cell(v, use_color, width) for v in row) for row in labels)


def format_summary_table(results):
    """Comparison table of several runs."""
    header = f"{'Algorithm':<15}{'Conn.':<7}{'Components':<12}" \
             f"{'Time (ms)':<12}{'Verification'}"
    lines = [header, "-" * len(header)]
    for r in results:
        comp = "-" if r["components"] is None else str(r["components"])
        t = "-" if r["time_ms"] is None else f"{r['time_ms']:.3f}"
        status = "OK" if r["valid"] else f"FAILED ({r['message']})"
        lines.append(f"{r['name']:<15}{r['connectivity']:<7}{comp:<12}"
                     f"{t:<12}{status}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 5. Display: PNG export (standard library only) and optional matplotlib
# ---------------------------------------------------------------------------

def _label_color(value):
    if value == 0:
        return (0, 0, 0)
    # Deterministic, well separated colours (golden-ratio hue stepping).
    h = (value * 0.61803398875) % 1.0
    i = int(h * 6)
    f = h * 6 - i
    q, t = 1 - f, f
    r, g, b = [(1, t, 0.2), (q, 1, 0.2), (0.2, 1, t),
               (0.2, q, 1), (t, 0.2, 1), (1, 0.2, q)][i % 6]
    return (int(r * 255), int(g * 255), int(b * 255))


def _png_bytes(pixels, scale):
    """Encode a matrix of (r,g,b) tuples as a PNG, upscaled by `scale`."""
    h, w = len(pixels), len(pixels[0])
    raw = bytearray()
    for row in pixels:
        line = bytearray([0])
        for rgb in row:
            line += bytes(rgb) * scale
        for _ in range(scale):
            raw += line
    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", w * scale, h * scale, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def save_png(path, image, labels, scale=None):
    """Save the input image (white on black) and the coloured labeled image
    side by side in one PNG file."""
    h, w = len(image), len(image[0])
    if scale is None:
        scale = max(1, min(40, 400 // max(h, w)))
    gap = [(60, 60, 60)]
    rows = []
    for i in range(h):
        left = [(255, 255, 255) if p else (0, 0, 0) for p in image[i]]
        right = [_label_color(v) for v in labels[i]]
        rows.append(left + gap + right)
    with open(path, "wb") as f:
        f.write(_png_bytes(rows, scale))


def show_matplotlib(image, labels, count, title=""):
    """Open a matplotlib window (input | labeled). Returns False if
    matplotlib is not installed."""
    try:
        import matplotlib.pyplot as plt
        from matplotlib.colors import ListedColormap
    except ImportError:
        return False
    colors = [(0, 0, 0)] + [tuple(c / 255 for c in _label_color(v))
                            for v in range(1, count + 1)]
    fig, axes = plt.subplots(1, 2, figsize=(9, 4.5))
    axes[0].imshow(image, cmap="gray", interpolation="nearest")
    axes[0].set_title("Input image")
    axes[1].imshow(labels, cmap=ListedColormap(colors), vmin=0,
                   vmax=max(count, 1), interpolation="nearest")
    axes[1].set_title(f"Labeled image ({count} components)")
    for ax in axes:
        ax.set_xticks([])
        ax.set_yticks([])
    if title:
        fig.suptitle(title)
    plt.tight_layout()
    plt.show()
    return True
