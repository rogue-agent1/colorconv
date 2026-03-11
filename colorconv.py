#!/usr/bin/env python3
"""colorconv - Color format converter (hex, RGB, HSL, HSV, ANSI preview).

Single-file, zero-dependency CLI.
"""

import sys
import argparse
import colorsys
import re


def hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def rgb_to_hex(r, g, b):
    return f"#{r:02x}{g:02x}{b:02x}"


def rgb_to_hsl(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    return round(h * 360), round(s * 100), round(l * 100)


def rgb_to_hsv(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return round(h * 360), round(s * 100), round(v * 100)


def hsl_to_rgb(h, s, l):
    r, g, b = colorsys.hls_to_rgb(h / 360, l / 100, s / 100)
    return round(r * 255), round(g * 255), round(b * 255)


def ansi_preview(r, g, b):
    return f"\033[48;2;{r};{g};{b}m    \033[0m"


def parse_color(spec):
    """Parse color from various formats."""
    spec = spec.strip()
    # Hex
    if re.match(r'^#?[0-9a-fA-F]{3,6}$', spec):
        return hex_to_rgb(spec)
    # rgb(r,g,b)
    m = re.match(r'rgb\((\d+),\s*(\d+),\s*(\d+)\)', spec)
    if m:
        return int(m[1]), int(m[2]), int(m[3])
    # hsl(h,s%,l%)
    m = re.match(r'hsl\((\d+),\s*(\d+)%?,\s*(\d+)%?\)', spec)
    if m:
        return hsl_to_rgb(int(m[1]), int(m[2]), int(m[3]))
    # r,g,b
    m = re.match(r'^(\d+),\s*(\d+),\s*(\d+)$', spec)
    if m:
        return int(m[1]), int(m[2]), int(m[3])
    raise ValueError(f"Can't parse color: {spec}")


def cmd_convert(args):
    r, g, b = parse_color(args.color)
    h_hsl, s_hsl, l_hsl = rgb_to_hsl(r, g, b)
    h_hsv, s_hsv, v_hsv = rgb_to_hsv(r, g, b)
    preview = ansi_preview(r, g, b)
    print(f"  {preview} {rgb_to_hex(r, g, b)}")
    print(f"  RGB:  rgb({r}, {g}, {b})")
    print(f"  HSL:  hsl({h_hsl}, {s_hsl}%, {l_hsl}%)")
    print(f"  HSV:  hsv({h_hsv}, {s_hsv}%, {v_hsv}%)")
    print(f"  Dec:  {r * 65536 + g * 256 + b}")


def cmd_palette(args):
    """Show a palette of related colors."""
    r, g, b = parse_color(args.color)
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    n = args.count
    mode = args.mode
    print(f"  {mode.title()} palette for {rgb_to_hex(r, g, b)}:\n")
    for i in range(n):
        if mode == "complementary":
            nh = (h + i / n) % 1.0
            nr, ng, nb = [round(c * 255) for c in colorsys.hsv_to_rgb(nh, s, v)]
        elif mode == "shades":
            factor = 1.0 - (i / n * 0.8)
            nr, ng, nb = round(r * factor), round(g * factor), round(b * factor)
        elif mode == "tints":
            factor = i / n
            nr = round(r + (255 - r) * factor)
            ng = round(g + (255 - g) * factor)
            nb = round(b + (255 - b) * factor)
        else:
            nh = (h + i * (30 / 360)) % 1.0
            nr, ng, nb = [round(c * 255) for c in colorsys.hsv_to_rgb(nh, s, v)]
        print(f"  {ansi_preview(nr, ng, nb)} {rgb_to_hex(nr, ng, nb)}  rgb({nr}, {ng}, {nb})")


def cmd_blend(args):
    c1 = parse_color(args.color1)
    c2 = parse_color(args.color2)
    steps = args.steps
    print(f"  Blend {rgb_to_hex(*c1)} → {rgb_to_hex(*c2)} ({steps} steps):\n")
    for i in range(steps):
        t = i / (steps - 1) if steps > 1 else 0
        r = round(c1[0] + (c2[0] - c1[0]) * t)
        g = round(c1[1] + (c2[1] - c1[1]) * t)
        b = round(c1[2] + (c2[2] - c1[2]) * t)
        print(f"  {ansi_preview(r, g, b)} {rgb_to_hex(r, g, b)}")


def main():
    parser = argparse.ArgumentParser(prog="colorconv", description="Color format converter")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("convert", aliases=["c"], help="Convert color format")
    p.add_argument("color", help="#hex, rgb(r,g,b), hsl(h,s,l), or r,g,b")

    p = sub.add_parser("palette", help="Generate color palette")
    p.add_argument("color")
    p.add_argument("-m", "--mode", choices=["complementary", "shades", "tints", "analogous"], default="complementary")
    p.add_argument("-n", "--count", type=int, default=6)

    p = sub.add_parser("blend", help="Blend between two colors")
    p.add_argument("color1")
    p.add_argument("color2")
    p.add_argument("-s", "--steps", type=int, default=8)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return 1
    cmds = {"convert": cmd_convert, "c": cmd_convert, "palette": cmd_palette, "blend": cmd_blend}
    return cmds[args.command](args) or 0


if __name__ == "__main__":
    sys.exit(main())
