#!/usr/bin/python3
# b.nelissen
# change layout of all tables in an .md file in bbedit to get a more human readable file
# slightly modified leancrew.com
# https://leancrew.com/all-this/2012/11/markdown-table-scripts-for-bbedit/
# published under https://creativecommons.org/licenses/by-sa/3.0/
# Extended to find and normalise all tables in a document automatically.

import sys

def just(string, type, n):
    "Justify a string to length n according to type."

    if type == '::':
        return string.center(n)
    elif type == '-:':
        return string.rjust(n)
    elif type == ':-':
        return string.ljust(n)
    else:
        return string


def normtable(text):
    "Aligns the vertical bars in a text table."

    # Start by turning the text into a list of lines.
    lines = text.splitlines()
    rows = len(lines)

    # Figure out the cell formatting.
    # First, find the separator line.
    for i in range(rows):
        if lines[i] and '-' in lines[i] and set(lines[i]).issubset('|:.-'):
            formatline = lines[i]
            formatrow = i
            break

    # Delete the separator line from the content.
    del lines[formatrow]

    # Determine how each column is to be justified.
    formatline = formatline.strip(' ')
    if formatline[0] == '|': formatline = formatline[1:]
    if formatline[-1] == '|': formatline = formatline[:-1]
    fstrings = formatline.split('|')
    justify = []
    for cell in fstrings:
        ends = cell[0] + cell[-1]
        if ends == '::':
            justify.append('::')
        elif ends == '-:':
            justify.append('-:')
        else:
            justify.append(':-')

    # Assume the number of columns in the separator line is the number
    # for the entire table.
    columns = len(justify)

    # Extract the content into a matrix.
    content = []
    for line in lines:
        line = line.strip(' ')
        if not line:
            continue
        if line[0] == '|': line = line[1:]
        if line[-1] == '|': line = line[:-1]
        cells = line.split('|')
        # Put exactly one space at each end as "bumpers."
        linecontent = [ ' ' + x.strip() + ' ' for x in cells ]
        content.append(linecontent)

    # Append cells to rows that don't have enough.
    rows = len(content)
    for i in range(rows):
        while len(content[i]) < columns:
            content[i].append('')

    # Get the width of the content in each column. The minimum width will
    # be 2, because that's the shortest length of a formatting string and
    # because that matches an empty column with "bumper" spaces.
    widths = [2] * columns
    for row in content:
        for i in range(columns):
            widths[i] = max(len(row[i]), widths[i])

    # Add whitespace to make all the columns the same width and
    formatted = []
    for row in content:
        formatted.append('|' + '|'.join([ just(s, t, n) for (s, t, n) in zip(row, justify, widths) ]) + '|')

    # Recreate the format line with the appropriate column widths.
    formatline = '|' + '|'.join([ s[0] + '-'*(n-2) + s[-1] for (s, n) in zip(justify, widths) ]) + '|'

    # Insert the formatline back into the table.
    formatted.insert(formatrow, formatline)

    # Return the formatted table.
    return '\n'.join(formatted)


def is_table_line(line):
    "Returns True if the line is part of a markdown table."
    return line.strip().startswith('|')


def has_separator(lines):
    "Returns True if a block of lines contains a separator row."
    for line in lines:
        s = line.strip()
        if s and '-' in s and set(s).issubset('|:.-'):
            return True
    return False


def process_document(text):
    "Find all markdown tables in a document and normalise each one."
    lines = text.splitlines()
    output = []
    i = 0
    while i < len(lines):
        if is_table_line(lines[i]):
            # Collect all consecutive table lines.
            block = []
            while i < len(lines) and is_table_line(lines[i]):
                block.append(lines[i])
                i += 1
            # Only normalise if the block looks like a valid table.
            if has_separator(block):
                output.append(normtable('\n'.join(block)))
            else:
                output.extend(block)
        else:
            output.append(lines[i])
            i += 1
    return '\n'.join(output)


# Read the input, process, and print.
unformatted = sys.stdin.read()
print(process_document(unformatted))
