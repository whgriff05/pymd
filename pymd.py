import math
import sys
import curses


# Parse formatting
def parse_formatting(line):
    if len(line) < 3: 
        return -1
    if line[0] == "#":
        if line[1] == "#":
            if line[2] == "#":
                return 3
            return 2
        return 1
    elif line[0] == "!":
        return 4
    return 0

def print_line(stdscr, line, curses_line_no):
    _, width = stdscr.getmaxyx()
    lenline = len(line)
    if parse_formatting(line) in [1, 2, 3, 4]:
        stdscr.attron(curses.color_pair(parse_formatting(line)))
        stdscr.addstr(curses_line_no, 0, line)
        stdscr.attroff(curses.color_pair(parse_formatting(line)))
    else:
        char_x = 0
        char_y = curses_line_no
        states = {"code": False, "italics": False, "bold": False}
        for i in range(len(line)):
            char = line[i]
            if char == '`':
                if states["code"]:
                    states["code"] = False
                else:
                    states["code"] = True
                lenline -= 1
            elif char == "_" and i != 0 and line[i-1] == "_":
                if states["bold"]:
                    states["bold"] = False
                else:
                    states["bold"] = True
                lenline -= 1
            elif char == "_" and i+1 < len(line) and line[i+1] == "_":
                lenline -= 1
            elif char == "*":
                if states["italics"]:
                    states["italics"] = False
                else:
                    states["italics"] = True
                lenline -= 1
            else:
                attribute = 0
                if states["italics"] and not states["code"]:
                    attribute |= curses.A_ITALIC
                if states["bold"] and not states["code"]:
                    attribute |= curses.A_BOLD
                if states["code"]:
                    attribute |= curses.color_pair(5)


                stdscr.attron(attribute)
                stdscr.addstr(char_y, char_x, char)
                stdscr.attroff(attribute)

                char_x += 1

                if char_x >= width:
                    char_x = 0
                    char_y += 1
                
        #stdscr.addstr(curses_line_no, 0, line)
    return lenline 

# Curses screen
def draw_screen(stdscr):
    # Function initialization
    key = 0
    file_name = sys.argv[1]
    file_lines = 0
    prev_skips = 0

    # Count lines in file
    with open(file_name, "r") as f:
        file_lines = sum(1 for _ in f)

    # Initialize file read lines
    top_file_line = 0
    bottom_file_line = min(stdscr.getmaxyx()[0] - 1, file_lines) 

    # Use terminal color scheme
    curses.use_default_colors()

    # Custom color schemes
    curses.start_color()
    curses.init_pair(10, curses.COLOR_BLACK, curses.COLOR_GREEN) # Modeline
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_RED) # Heading 1
    curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_BLUE) # Heading 2
    curses.init_pair(3, curses.COLOR_BLACK, curses.COLOR_MAGENTA) # Heading 3
    curses.init_pair(4, curses.COLOR_BLACK, curses.COLOR_WHITE) # Picture
    curses.init_pair(5, curses.COLOR_BLACK, curses.COLOR_YELLOW) # Code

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
            for line in f:
                if line[-1] == "\n":
                    line = line[:-1]
                file_contents.append(line)

        curses_line_no = 0
        current_line = top_file_line
        prev_skips = 0
        while curses_line_no < height-1 and current_line <= file_lines - 1:
            line = file_contents[current_line]
            if line == "":
                curses_line_no += 1
                current_line += 1
                continue
            linelen = print_line(stdscr, line, curses_line_no)
            curses_line_no += math.ceil(linelen / width)
            if math.ceil(linelen / width) > 1:
                prev_skips += 1
            current_line += 1

        statusbarstr = f"[{file_name}] | Press 'q' to exit | Pos: {bottom_file_line-prev_skips}/{file_lines} | {int(round((bottom_file_line-prev_skips) / file_lines, 2)*100)}%"
        stdscr.attron(curses.color_pair(10))
        stdscr.addstr(height-1, 0, statusbarstr)
        stdscr.addstr(height-1, len(statusbarstr), " " * (width - len(statusbarstr) - 1))
        stdscr.attroff(curses.color_pair(10))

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

