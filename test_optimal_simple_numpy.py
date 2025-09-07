import numpy as np


def find_submatrices(power_matrix, small, x, y):
    H = power_matrix.shape[0]
    W = power_matrix.shape[1]
    sH = small.shape[0]
    sW = small.shape[1]
    results = []
    for h in range(H):
        for w in range(W):
            sub_matrix = power_matrix[h, w]
            print(sub_matrix[x:x+sH, y:y+sW])
            print(small)
            if np.array_equal(sub_matrix[x:x+sH, y:y+sW], small):
                results.append([h, w])
    return results
            # print(sub_matrix)
    

def generate_power_matrix(n):
    # shape: (n, n, n, n)
    M = np.zeros((n, n, n, n), dtype=int)
    for i in range(n):
        for j in range(n):
            for p in range(n):
                for q in range(n):
                    M[i, j, p, q] = abs(i - p) + abs(j - q)
    return M

import numpy as np


def generate_empty_matrix(n):
    M = np.zeros((n, n, n, n), dtype=int)
    return M

def generate_power_matrix(n):
    """Generate 4D numpy array where M[i,j,p,q] is distance between (i,j) and (p,q)."""
    M = generate_empty_matrix(n)
    for i in range(n):
        for j in range(n):
            for p in range(n):
                for q in range(n):
                    M[i, j, p, q] = abs(i - p) + abs(j - q)
    return M


# ANSI color codes
COLORS = {
    "red": "\033[91m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "blue": "\033[94m",
    "magenta": "\033[95m",
    "cyan": "\033[96m",
    "reset": "\033[0m",
}

def pretty_print_blocks_with_highlights(M, highlights=None, filename="matrix.html"):
    """
    Pretty print the 4D matrix (n,n,n,n) as a grid of n×n blocks with optional highlights.

    Args:
        M (np.ndarray): Shape (n,n,n,n)
        highlights (list): list of [y, x, sy, sx, h, w, c]
            y, x = block indices
            sy, sx = top-left corner inside block
            h, w = height and width of submatrix to highlight
            c = color name ("red", "green", etc.)
    """
    n = M.shape[0]
    max_width = max(len(str(int(x))) for x in M.flatten())
    highlights = highlights or []

    # precompute highlight masks per block
    masks = [[np.full((n, n), None) for _ in range(n)] for _ in range(n)]
    for (y, x, sy, sx, h, w, c) in highlights:
        masks[y][x][sy:sy+h, sx:sx+w] = c

    html = ["<html><body><pre style='font-family:monospace'>"]
    for block_row in range(n):
        for inner_row in range(n):
            row_parts = []
            for block_col in range(n):
                row = []
                for j in range(n):
                    val = str(M[block_row, block_col, inner_row, j]).rjust(max_width+1)
                    color = masks[block_row][block_col][inner_row, j]
                    if color:
                        val = f"<span style='color:{color}'>{val}</span>"
                    row.append(val)
                row_parts.append("".join(row))
            html.append(" |".join(row_parts))
        if block_row < n - 1:
            html.append("<hr>")
    html.append("</pre></body></html>")

    with open(filename, "w") as f:
        f.write("\n".join(html))



if __name__ == "__main__":
    n = 4
    M = generate_empty_matrix(n)
    highlights = [
        [0, 0, 1, 1, 2, 2, "red"],    # highlight 2x2 submatrix in red
        [1, 1, 3, 0, 2, 3, "cyan"],   # highlight 2x3 submatrix in cyan
    ]
    # highlights = None
    # print("hi")
    pretty_print_blocks_with_highlights(M, highlights)
    # find 0-1 blocks
    # print(find_submatrices(M, np.asarray([[0], [1]]), 0, 0))
