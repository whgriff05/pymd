#!/Users/whgriff/Desktop/Code/pymd/venv/bin/python3

import math
import sys
import curses

# Curses screen
def draw_screen(stdscr):
    # Function initialization
    key = 0
    cursor_x = 0
    cursor_y = 0
    file_name = sys.argv[1]
    file_lines = 0
    prev_skips = 0

    # Count lines in file
    with open(file_name, "r") as f:
        file_lines = sum(1 for line in f)

    # Initialize file read lines
    top_file_line = 0
    bottom_file_line = min(stdscr.getmaxyx()[0] - 1, file_lines) 

    # Use terminal color scheme
    curses.use_default_colors()

    # Custom color schemes
    curses.start_color()
    curses.init_pair(10, curses.COLOR_BLACK, curses.COLOR_GREEN) # Modeline

    # Clear and refresh screen for blank canvas
    stdscr.clear()
    stdscr.refresh()


    while (key != ord('q')):

        # Initialization
        stdscr.clear()
        height, width = stdscr.getmaxyx()

        # Key handling
        if key == ord("j"):
            if bottom_file_line + 1 <= file_lines + prev_skips:
                top_file_line += 1
                bottom_file_line += 1
        elif key == ord("k"):
            if top_file_line - 1 >= 0:
                top_file_line -= 1
                bottom_file_line -= 1

        file_contents = []
        with open(file_name, "r") as f:
            file_contents = [line.strip() for line in f]

        curses_line_no = 0
        current_line = top_file_line
        prev_skips = 0
        while curses_line_no < height-1:
            line = file_contents[current_line]
            if line == "":
                curses_line_no += 1
                current_line += 1
                continue
            stdscr.addstr(curses_line_no, 0, line)
            curses_line_no += math.ceil(len(line) / width)
            if math.ceil(len(line) / width) > 1:
                prev_skips += 1
            current_line += 1

        statusbarstr = f"[{file_name}] | Press 'q' to exit | Pos: {bottom_file_line-prev_skips}/{file_lines} | {int(round((bottom_file_line-prev_skips) / file_lines, 2)*100)}%"
        stdscr.attron(curses.color_pair(10))
        stdscr.addstr(height-1, 0, statusbarstr)
        stdscr.addstr(height-1, len(statusbarstr), " " * (width - len(statusbarstr) - 1))
        stdscr.attroff(curses.color_pair(1))

        stdscr.refresh()

        key = stdscr.getch()


# Number of arguments
if len(sys.argv) != 2:
    print("Error: incorrect usage")
    print("\tpymd <file>")
    sys.exit(1)

# Does file exist
try:
    file_name = sys.argv[1]
    with open(file_name) as f:
        pass
except Exception as e:
    print(e)
    sys.exit(1)

curses.wrapper(draw_screen)

'''
# Starter code from AI
console = Console()
with open(sys.argv[1]) as f:
    renderable_markup = Markdown(f.read())
console.print(renderable_markup)
'''

