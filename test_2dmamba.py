import sympy as sp
import shutil
import textwrap

def two_d_mamba_accum(n, passes=1):
    x = sp.Matrix(n, n, lambda i, j: sp.Symbol(f"x{i+1}{j+1}"))
    A = sp.Symbol("A")

    # hidden states start at 0
    h = sp.Matrix(n, n, lambda i, j: 0)

    for p in range(passes):
        direction = p % 4

        if direction == 0:  # left → right
            for i in range(n):
                prev = 0
                for j in range(n):
                    h[i, j] = sp.expand(A*prev + x[i, j] + h[i, j])
                    prev = h[i, j]

        elif direction == 1:  # top → bottom
            for j in range(n):
                prev = 0
                for i in range(n):
                    h[i, j] = sp.expand(A*prev + h[i, j])
                    prev = h[i, j]

        elif direction == 2:  # right → left
            for i in range(n):
                prev = 0
                for j in reversed(range(n)):
                    h[i, j] = sp.expand(A*prev + x[i, j] + h[i, j])
                    prev = h[i, j]

        elif direction == 3:  # bottom → top
            for j in range(n):
                prev = 0
                for i in reversed(range(n)):
                    h[i, j] = sp.expand(A*prev + h[i, j])
                    prev = h[i, j]

    return h

def print_wrapped_matrix(mat):
    n, m = mat.shape
    term_width = shutil.get_terminal_size((120, 20)).columns  # fallback 120
    cell_width = term_width // m - 3

    wrapped = []
    for i in range(n):
        row_wrapped = []
        for j in range(m):
            s = sp.simplify(mat[i, j])   # fully simplified polynomial in A
            s = str(s)
            lines = textwrap.wrap(s, width=cell_width) or [""]
            row_wrapped.append(lines)
        wrapped.append(row_wrapped)

    for i in range(n):
        max_h = max(len(cell) for cell in wrapped[i])
        for j in range(m):
            while len(wrapped[i][j]) < max_h:
                wrapped[i][j].append("")

        for line_idx in range(max_h):
            line_parts = [wrapped[i][j][line_idx].ljust(cell_width) for j in range(m)]
            print(" | ".join(line_parts))
        print("-" * term_width)


# Example: 3x3, 1 full cycle (4 scans)
h_final = two_d_mamba_accum(3, passes=4)
print_wrapped_matrix(h_final)
