import math
import os
import sys
import time

WIDTH = 44
HEIGHT = 22
SHADES = " .:-=+*#%@"


def inside_ghost(x, y, phase):
    """True if the character cell (x, y) is part of the ghost's sheet."""
    cx, head_y = WIDTH / 2, 9.0
    rx, ry = 15.5, 8.4
    dx = (x - cx) / rx
    if y <= head_y:
        return dx * dx + ((y - head_y) / ry) ** 2 <= 1
    hem = 17.2 + 2.6 * abs(math.sin((x - cx) * 0.42 + phase))
    return abs(dx) <= 1 and y <= hem


def in_eye(x, y):
    for eye_x in (WIDTH / 2 - 6, WIDTH / 2 + 6):
        if ((x - eye_x) / 3.2) ** 2 + ((y - 8.5) / 2.4) ** 2 <= 1:
            return True
    return False


def in_pupil(x, y, look):
    for eye_x in (WIDTH / 2 - 6, WIDTH / 2 + 6):
        if ((x - eye_x - look) / 1.3) ** 2 + ((y - 9.0) / 1.1) ** 2 <= 1:
            return True
    return False


def in_mouth(x, y):
    return ((x - WIDTH / 2) / 2.2) ** 2 + ((y - 13.5) / 1.6) ** 2 <= 1


def shade(x, y):
    """Lighter near the top left, darker towards the bottom right edge."""
    light = 1 - (0.55 * y / HEIGHT + 0.45 * x / WIDTH)
    return SHADES[max(1, min(len(SHADES) - 3, int(light * (len(SHADES) - 1))))]


def draw(phase=0.0, look=0.0, color=True):
    white, grey, dark, reset = ("\033[97m", "\033[37m", "\033[90m", "\033[0m") if color else ("",) * 4
    rows = []
    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            if in_pupil(x, y, look):
                row.append(dark + "@" + reset)
            elif in_eye(x, y):
                row.append(white + "O" + reset)
            elif in_mouth(x, y):
                row.append(dark + "#" + reset)
            elif inside_ghost(x, y, phase):
                edge = not all(inside_ghost(x + dx, y + dy, phase) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                row.append(grey + ("%" if edge else shade(x, y)) + reset)
            else:
                row.append(" ")
        rows.append("".join(row).rstrip())
    return "\n".join(rows).rstrip()


def float_around(seconds=None):
    """Bob up and down with a rippling hem and wandering eyes. Ctrl+C stops it."""
    start = time.time()
    frame = 0
    try:
        sys.stdout.write("\033[?25l")
        while seconds is None or time.time() - start < seconds:
            t = frame * 0.15
            lift = round(1.5 + 1.5 * math.sin(t))
            art = draw(phase=t * 2, look=1.5 * math.sin(t * 0.6), color=sys.stdout.isatty())
            sys.stdout.write("\033[H\033[J" + "\n" * lift + art + "\n\n   Boo!  (Ctrl+C to stop)\n")
            sys.stdout.flush()
            time.sleep(0.08)
            frame += 1
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[?25h\n")


if __name__ == "__main__":
    if "--float" in sys.argv:
        os.system("")  # turns on ANSI colour codes in the Windows console
        float_around()
    else:
        print(draw(color=sys.stdout.isatty()))
        print("\n   Boo!  Run with --float to watch it drift.")
