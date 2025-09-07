def generate_simple_matrix(n):
    matrix = [[[] for _ in range(n)] for _ in range(n)]

    # Fill matrix with powers of A
    for i in range(n):
        for j in range(n):
            cell_lines = []
            for p in range(n):
                line_terms = []
                for q in range(n):
                    power = abs(i - p) + abs(j - q)
                    line_terms.append(f"{power:2d}")  # <-- pad numbers to width 2
                cell_lines.append(" ".join(line_terms))
            matrix[i][j] = "\n".join(cell_lines)

    # Compute column widths
    col_widths = [
        max(len(line) for cell in col for line in cell.split("\n"))
        for col in zip(*matrix)
    ]
    row_heights = [
        [max(len(cell.split("\n")) for cell in row)] * n for row in matrix
    ]
    print(matrix)
    # Print grid
    for i in range(n):
        for line_idx in range(row_heights[i][0]):
            row_parts = []
            for j in range(n):
                lines = matrix[i][j].split("\n")
                content = lines[line_idx] if line_idx < len(lines) else ""
                row_parts.append(content.ljust(col_widths[j]))
            print(" | ".join(row_parts))
        if i < n - 1:
            print("-" * (sum(col_widths) + 3 * (n - 1)))


if __name__ == "__main__":
    n = 2
    generate_simple_matrix(n)
