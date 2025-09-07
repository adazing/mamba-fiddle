# Maps for superscript and subscript digits
superscripts = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
subscripts   = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")

def format_term(coeff, i, j):
    """Format something like A^2 x_13 into Unicode pretty form."""
    if coeff == "":
        coeff_str = ""
    elif coeff == "A":
        coeff_str = "A"
    elif coeff.startswith("A^"):
        coeff_str = "A" + coeff[2:].translate(superscripts)
    else:
        coeff_str = coeff

    x_str = "x" + str(i).translate(subscripts) + str(j).translate(subscripts)
    return coeff_str + x_str

def generate_equation(i, j, n):
    """Generate the expansion for x_ij as multiline string (pretty)."""
    rows = []
    for p in range(1, n+1):
        row_terms = []
        for q in range(1, n+1):
            dist = abs(i - p) + abs(j - q)
            if dist == 0:
                coeff = ""
            elif dist == 1:
                coeff = "A"
            else:
                coeff = f"A^{dist}"
            row_terms.append(format_term(coeff, p, q))
        rows.append("+".join(row_terms))
    return "\n".join(rows)

def generate_matrix_grid(n):
    matrix = [[generate_equation(i, j, n) for j in range(1, n+1)] for i in range(1, n+1)]
    col_widths = [max(len(line) for cell in col for line in cell.split("\n")) for col in zip(*matrix)]
    row_heights = [[max(len(cell.split("\n")) for cell in row)] * n for row in matrix]

    for i in range(n):
        for line_idx in range(row_heights[i][0]):
            row_parts = []
            for j in range(n):
                lines = matrix[i][j].split("\n")
                if line_idx < len(lines):
                    content = lines[line_idx]
                else:
                    content = ""
                row_parts.append(content.ljust(col_widths[j]))
            print(" | ".join(row_parts))
        if i < n - 1:
            print("-" * (sum(col_widths) + 3 * (n - 1)))


if __name__ == "__main__":
    n = 4
    generate_matrix_grid(n)
