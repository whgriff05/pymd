import sys
import curses

VERSION = '1.0.2'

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

def print_line(stdscr, line, line_number, height, width):
    lines_used = 1
    char_count = 0

    # Headings/Image 
    if parse_formatting(line) in [1, 2, 3, 4]:
        stdscr.attron(curses.color_pair(parse_formatting(line)))
        char_x = 0
        for char in line:
            stdscr.addstr(line_number, char_x, char)
            char_x += 1
            char_count += 1

            if char_x >= width:
                char_x = 0
                line_number += 1
                lines_used += 1

            if line_number >= height - 1:
                break

        stdscr.attroff(curses.color_pair(parse_formatting(line)))

    # Regular Inline Text
    else:
        char_x = 0
        states = {"code": False, "italics": False, "bold": False}
        for j in range(len(line)):
            char = line[j]
            if char == '`':
                if states["code"]:
                    states["code"] = False
                else:
                    states["code"] = True
            elif char == "_" and j != 0 and line[j-1] == "_":
                if states["bold"]:
                    states["bold"] = False
                else:
                    states["bold"] = True
            elif char == "_" and j+1 < len(line) and line[j+1] == "_":
                pass
            elif char == "*":
                if states["italics"]:
                    states["italics"] = False
                else:
                    states["italics"] = True
            else:
                attribute = 0
                if states["italics"] and not states["code"]:
                    attribute |= curses.A_ITALIC
                if states["bold"] and not states["code"]:
                    attribute |= curses.A_BOLD
                if states["code"]:
                    attribute |= curses.color_pair(5)

                stdscr.attron(attribute)
                stdscr.addstr(line_number, char_x, char)
                char_count += 1
                stdscr.attroff(attribute)

                char_x += 1 

                if char_x >= width:
                    char_x = 0
                    line_number += 1
                    lines_used += 1

                if line_number >= height - 1:
                    break
    
    return (lines_used, char_count)


                

def print_lines(stdscr, height, width, file_contents, start_line):
    char_count = 0
    line_number = 0
    for i in range(start_line, len(file_contents)):
        line = file_contents[i]

        if line_number >= height - 1:
            break

        if len(line) == 0:
            line_number += 1
            continue

        lu, cc = print_line(stdscr, line, line_number, height, width)
        line_number += lu
        char_count += cc

    return char_count



def draw_screen(stdscr):
    key = 0
    file_name = sys.argv[1]
    file_lines = 0
    current_top = 0

    with open(file_name, "r") as f:
        file_lines = sum(1 for _ in f)

    curses.use_default_colors()

    curses.start_color()
    curses.init_pair(10, curses.COLOR_BLACK, curses.COLOR_GREEN) #ml
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_RED) #h1
    curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_BLUE) #h2
    curses.init_pair(3, curses.COLOR_BLACK, curses.COLOR_MAGENTA) #h3
    curses.init_pair(4, curses.COLOR_BLACK, curses.COLOR_WHITE) #pic
    curses.init_pair(5, curses.COLOR_BLACK, curses.COLOR_YELLOW) #code

    stdscr.clear()
    stdscr.refresh()

    while (key != ord('q')):
        
        # Initialization
        stdscr.clear()
        height, width = stdscr.getmaxyx()

        if key == ord("j"):
            current_top += 1
        elif key == ord("k"):
            if current_top > 0:
                current_top -= 1

        file_contents = []
        with open(file_name, "r") as f:
            for line in f:
                if line[-1] == "\n":
                    line = line[:-1]
                file_contents.append(line)

        total_char_count = 0
        for line in file_contents:
            for _ in line:
                total_char_count += 1

        char_count = print_lines(stdscr, height, width, file_contents, current_top)

        status_bar_string = f"\"{file_name}\" | {char_count}/{total_char_count} | {int(round(char_count / total_char_count, 2)*100)}"
        stdscr.attron(curses.color_pair(10))
        stdscr.addstr(height-1, 0, status_bar_string)
        stdscr.addstr(height-1, len(status_bar_string), " " * (width - len(status_bar_string) - 1))
        stdscr.attroff(curses.color_pair(10))

        stdscr.refresh()

        key = stdscr.getch()


if len(sys.argv) != 2:
    print("Error: incorrect usage")
    print("\tpymd <file>")
    sys.exit(1)

if sys.argv[1] == "-v" or sys.argv[1] == "--version":
    print(f"pymd version {VERSION}")
    sys.exit(0)
elif sys.argv[1] == "-h" or sys.argv[1] == "--help":
    print("Usage:")
    print("\tpymd <file>")
    sys.exit(0)

try:
    file_name = sys.argv[1]
    with open(file_name) as f:
        pass
except Exception as e:
    print(e)
    sys.exit(1)

file_name = sys.argv[1]
file_contents = []
with open(file_name, "r") as f:
    for line in f:
        if line[-1] == "\n":
            line = line[:-1]
        file_contents.append(line)

curses.wrapper(draw_screen)
    
