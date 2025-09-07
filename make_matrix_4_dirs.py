import numpy as np
import random
import copy
import math
import colorsys


np.random.seed(0)
random.seed(0)

def highlight_color(i, total):
    hue = i / total
    sat = 0.6
    val = 0.9
    a = 0.5
    r, g, b = colorsys.hsv_to_rgb(hue, sat, val)
    return f'rgba({int(r*255)}, {int(g*255)}, {int(b*255)}, {a})'

def text_color(i, total):
    hue = i / total
    sat = 1
    val = 0.7
    r, g, b = [int(x * 255) for x in colorsys.hsv_to_rgb(hue, sat, val)]
    return f"rgb({r},{g},{b})"

highlight_color_dict = dict()

_superscripts = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")

def exponents_to_text(exp_vector):
    if exp_vector is None or all(x is None or np.isnan(x) for x in exp_vector):
        return "&nbsp;"  # use non-breaking space to fill cell
    variables = ["A", "B", "C", "D"]
    parts = []
    for var, exp in zip(variables, exp_vector):
        if exp is None or exp == 0:
            continue
        elif exp == 1:
            parts.append(var)
        else:
            parts.append(var + str(int(exp)).translate(_superscripts))
    return "".join(parts) if parts else "1"

def generate_html(matrix_highlight_pairs, highlight_color_dict, output_file="matrix_visualization.html"):
    html_content = """
    <html>
    <head>
        <style>
            body {
                font-family: Arial, sans-serif;
                background-color: #f5f5f5;
                padding: 20px;
            }
            h3 {
                margin-top: 30px;
                color: #333;
            }
            table.outer, table.inner {
                border-collapse: collapse;
                table-layout: fixed;
                width: 100%;
            }
            td {
                border: 1px solid #aaa;
                text-align: center;
                vertical-align: middle;
                font-size: 14px;
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
                padding: 4px;
            }
            table.inner td {
                padding: 2px;
            }
        </style>
    </head>
    <body>
    """
    # color key
    html_content += f"<h3>Color Key</h3>\n<ul>"
    for h in highlight_color_dict:
        html_content+=f"""
        <li>
        <b>&#215;{exponents_to_text(h)}:<span style="background-color:{highlight_color_dict[h]}">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</span></b>
        </li>
        """
    html_content += "</ul>"
    # matrices
    for pair_idx, (matrix, highlights) in enumerate(matrix_highlight_pairs):
        n = matrix.shape[0]
        html_content += f"<h3>Matrix {pair_idx}</h3>\n"
        html_content += '<table class="outer">\n'
        for i in range(n):
            html_content += "<tr>\n"
            for j in range(n):
                html_content += "<td>\n"
                html_content += '<table class="inner">\n'
                for si in range(n):
                    html_content += "<tr>\n"
                    for sj in range(n):
                        if si < matrix.shape[2] and sj < matrix.shape[3]:
                            exp_vector = matrix[i, j, si, sj]
                            cell_value = exponents_to_text(exp_vector)
                        else:
                            cell_value = "&nbsp;"

                        # default colors
                        bg_color = ""
                        font_color = "black"

                        # apply highlights
                        for h in highlights:
                            if len(h) == 8:
                                idx_x, idx_y, idx_sx, idx_sy, h_h, h_w, h_bg, h_font = h
                            else:
                                idx_x, idx_y, idx_sx, idx_sy, h_h, h_w, h_bg = h
                                h_font = None
                            if idx_x == i and idx_y == j:
                                if idx_sx <= si < idx_sx + h_h and idx_sy <= sj < idx_sy + h_w:
                                    if h_bg is not None:
                                        bg_color = h_bg
                                    if h_font is not None:
                                        font_color = h_font
                        if bg_color:
                            style = f'style="background-color:{bg_color}; color:{font_color};"'
                        else:
                            style = f'style="color:{font_color};"'
                        html_content += f"<td {style}><b>{cell_value}</b></td>\n"
                    html_content += "</tr>\n"
                html_content += "</table>\n"
                html_content += "</td>\n"
            html_content += "</tr>\n"
        html_content += "</table>\n"

    html_content += "</body></html>"

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)



def initialize_matrix(n=4):
    # initialize everything as None
    matrix = np.full((n, n, n, n, 4), None, dtype=object)
    highlights = []
    filled = []
    for r in range(matrix.shape[0]):
        for c in range(matrix.shape[1]):
            if r%2==0:
                matrix[r, c, r, c] = [0, 0, 0, 0]
                matrix[r, c, r+1, c] = [0, 0, 1, 0]
                highlights.append([r, c, r, c, 2, 1, None, None])
                filled.append([r, c, r, c, 2, 1])
            else:
                matrix[r, c, r-1, c] = [0, 0, 0, 1]
                matrix[r, c, r, c] = [0, 0, 0, 0]
                highlights.append([r, c, r-1, c, 2, 1, None, None])
                filled.append([r, c, r-1, c, 2, 1])
    return matrix, highlights, filled

def step(old_matrix, goal_matrix, old_filled, side, highlight_color_total, highlight_color_idx, text_color_total):
    text_color_idx = 1
    new_filled = []
    new_matrix = copy.deepcopy(old_matrix)
    new_highlights = []
    text_color_dict = dict()
    for r, c, rs, cs, h, w in old_filled:
        if side:
            if cs%(w*2)==0:#right, A
                new_filled.append([r, c, rs, cs, h, w*2])
                # new_highlights.append([r, c, rs, cs, h, w*2, color])
                small = goal_matrix[r, c, rs:rs+h, cs+w:cs+w*2, :]
                new_small=copy.deepcopy(small)
                for x in range(10):
                    new_small[:, :, 0] -= 1
                    results = find_submatrices(old_matrix, new_small, rs, cs+w)
                    if results:
                        break
                result_x, result_y = results[0]
                
                highlight_color_key = (x+1, 0, 0, 0)
                if highlight_color_key in highlight_color_dict:
                    highlight = highlight_color_dict[highlight_color_key]
                else:
                    highlight = highlight_color(highlight_color_idx, highlight_color_total)
                    highlight_color_idx += 1
                    highlight_color_dict[highlight_color_key] = highlight
                
                text_color_key = (result_x, result_y, rs, cs+w)
                if text_color_key in text_color_dict:
                    color = text_color_dict[text_color_key]
                else:
                    color = text_color(text_color_idx, text_color_total)
                    text_color_idx += 1
                    text_color_dict[text_color_key] = color
                    
                new_highlights.append([r, c, rs, cs+w, h, w, highlight, color]) # NEW
                new_highlights.append([result_x, result_y, rs, cs+w, h, w, None, color]) # OLD
                new_matrix[r, c, rs:rs+h, cs+w:cs+w*2, :] = small
                
            else: #left, B
                new_filled.append([r, c, rs, cs-w, h, w*2])
                
                small = goal_matrix[r, c, rs:rs+h, cs-w:cs, :]
                new_small=copy.deepcopy(small)
                for x in range(10):
                    new_small[:, :, 1] -= 1
                    results = find_submatrices(old_matrix, new_small, rs, cs-w)
                    if results:
                        break
                result_x, result_y = results[0]
                
                highlight_color_key = (0, x+1, 0, 0)
                if highlight_color_key in highlight_color_dict:
                    highlight = highlight_color_dict[highlight_color_key]
                else:
                    highlight = highlight_color(highlight_color_idx, highlight_color_total)
                    highlight_color_idx += 1
                    highlight_color_dict[highlight_color_key] = highlight
                
                text_color_key = (result_x, result_y, rs, cs-w)
                if text_color_key in text_color_dict:
                    color = text_color_dict[text_color_key]
                else:
                    color = text_color(text_color_idx, text_color_total)
                    text_color_idx += 1
                    text_color_dict[text_color_key] = color

                new_highlights.append([r, c, rs, cs-w, h, w, highlight, color]) # NEW
                new_highlights.append([result_x, result_y, rs, cs-w, h, w, None, color]) # OLD
                new_matrix[r, c, rs:rs+h, cs-w:cs, :] = small
        else:
            if rs%(h*2)==0: # down, C
                new_filled.append([r, c, rs, cs, h*2, w])
                small = goal_matrix[r, c, rs+h:rs+h*2, cs:cs+w, :]
                new_small=copy.deepcopy(small)
                for x in range(10):
                    new_small[:, :, 2] -= 1
                    results = find_submatrices(old_matrix, new_small, rs+h, cs)
                    if results:
                        break
                result_x, result_y = results[0]
                
                highlight_color_key = (0, 0, x+1, 0)
                if highlight_color_key in highlight_color_dict:
                    highlight = highlight_color_dict[highlight_color_key]
                else:
                    highlight = highlight_color(highlight_color_idx, highlight_color_total)
                    highlight_color_idx += 1
                    highlight_color_dict[highlight_color_key] = highlight
                
                text_color_key = (result_x, result_y, rs+h, cs)
                if text_color_key in text_color_dict:
                    color = text_color_dict[text_color_key]
                else:
                    color = text_color(text_color_idx, text_color_total)
                    text_color_idx += 1
                    text_color_dict[text_color_key] = color
                
                new_highlights.append([r, c, rs+h, cs, h, w, highlight, color]) # NEW
                new_highlights.append([result_x, result_y, rs+h, cs, h, w, None, color]) # OLD
                new_matrix[r, c, rs+h:rs+h*2, cs:cs+w, :] = small
            else: # up, D
                new_filled.append([r, c, rs-h, cs, h*2, w])
                small = goal_matrix[r, c, rs-h:rs, cs:cs+w, :]
                new_small=copy.deepcopy(small)
                for x in range(10):
                    new_small[:, :, 3] -= 1
                    results = find_submatrices(old_matrix, new_small, rs-h, cs)
                    if results:
                        break
                result_x, result_y = results[0]
                highlight_color_key = (0, 0, 0, x+1)
                if highlight_color_key in highlight_color_dict:
                    highlight = highlight_color_dict[highlight_color_key]
                else:
                    highlight = highlight_color(highlight_color_idx, highlight_color_total)
                    highlight_color_idx += 1
                    highlight_color_dict[highlight_color_key] = highlight
                
                text_color_key = (result_x, result_y, rs-h, cs)
                if text_color_key in text_color_dict:
                    color = text_color_dict[text_color_key]
                else:
                    color = text_color(text_color_idx, text_color_total)
                    text_color_idx += 1
                    text_color_dict[text_color_key] = color

                new_highlights.append([r, c, rs-h, cs, h, w, highlight, color]) # NEW
                new_highlights.append([result_x, result_y, rs-h, cs, h, w, None, color]) # OLD
                new_matrix[r, c, rs-h:rs, cs:cs+w, :] = small
    return new_matrix, new_highlights, new_filled, highlight_color_idx

def calculate_goal(n=4):
    matrix = np.full((n, n, n, n, 4), None, dtype=object)
    for r in range(n): # initialize 1s
        for c in range(n):
            for rs in range(n):
                for cs in range(n):
                    matrix[r, c, rs, cs] = [max(0, cs-c),  max(0, c-cs), max(0, rs-r), max(0, r-rs)]
    return matrix
                    
    

def find_submatrices(matrix, small, x, y):
    H = matrix.shape[0]
    W = matrix.shape[1]
    sH = small.shape[0]
    sW = small.shape[1]
    results = []
    for r in range(H):
        for c in range(W):
            sub_matrix = matrix[r, c]
            # print(sub_matrix[x:x+sH, y:y+sW, :])
            # print(small)
            if np.array_equal(sub_matrix[x:x+sH, y:y+sW, :], small):
                results.append([r, c])
    return results

# Example usage
if __name__ == "__main__":
    n = 4
    
    # colors
    highlight_color_total = 4*int(math.sqrt(n))
    highlight_color_idx = 1
    text_color_total = pow(n, 2)
    
    # initialize matrix + calculate goal
    goal_matrix = calculate_goal(n)
    matrix, highlights, filled = initialize_matrix(n)
    info=[(matrix, highlights)]
    # print(int(math.log(n*n, 2))-1)
    for s in range(int(math.log(n*n, 2))-1):
        matrix, highlights, filled, highlight_color_idx = step(matrix, goal_matrix, filled, s%2==0, highlight_color_total, highlight_color_idx, text_color_total)
        info.append((matrix, highlights))
    # matrix, highlights = step(matrix, highlights, False)
    # matrix, highlights = step(matrix, highlights, True)
    
    # highlights = [
    #     [0, 0, 0, 0, 2, 2, random_color()],
    #     [1, 1, 1, 1, 1, 1, random_color()],
    #     [2, 2, 0, 1, 3, 2, random_color()]
    # ]
    # info = [[calculate_goal(n), []]]
    generate_html(info, highlight_color_dict)
    print("HTML file generated with empty cells still filling space!")
