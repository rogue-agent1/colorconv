#!/usr/bin/env python3
"""colorconv - Color space converter (HEX/RGB/HSL/HSV/CMYK) with palettes and contrast checker."""
import sys, colorsys, re

def hex_to_rgb(h):
    h = h.lstrip('#')
    if len(h) == 3: h = ''.join(c*2 for c in h)
    return tuple(int(h[i:i+2], 16) for i in (0,2,4))

def rgb_to_hex(r,g,b): return f"#{r:02x}{g:02x}{b:02x}"

def rgb_to_hsl(r,g,b):
    h,l,s = colorsys.rgb_to_hls(r/255,g/255,b/255)
    return round(h*360,1), round(s*100,1), round(l*100,1)

def hsl_to_rgb(h,s,l):
    r,g,b = colorsys.hls_to_rgb(h/360, l/100, s/100)
    return round(r*255), round(g*255), round(b*255)

def rgb_to_hsv(r,g,b):
    h,s,v = colorsys.rgb_to_hsv(r/255,g/255,b/255)
    return round(h*360,1), round(s*100,1), round(v*100,1)

def rgb_to_cmyk(r,g,b):
    if r==g==b==0: return 0,0,0,100
    c,m,y = 1-r/255, 1-g/255, 1-b/255
    k = min(c,m,y)
    return tuple(round(v*100,1) for v in ((c-k)/(1-k),(m-k)/(1-k),(y-k)/(1-k),k))

def luminance(r,g,b):
    def ch(c):
        c = c/255
        return c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4
    return 0.2126*ch(r) + 0.7152*ch(g) + 0.0722*ch(b)

def contrast_ratio(c1, c2):
    l1, l2 = luminance(*c1), luminance(*c2)
    if l1 < l2: l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)

def parse_color(s):
    s = s.strip()
    if re.match(r'^#?[0-9a-fA-F]{3,6}$', s):
        return hex_to_rgb(s)
    m = re.match(r'rgb\((\d+),\s*(\d+),\s*(\d+)\)', s)
    if m: return tuple(int(x) for x in m.groups())
    m = re.match(r'hsl\(([\d.]+),\s*([\d.]+),\s*([\d.]+)\)', s)
    if m: return hsl_to_rgb(float(m.group(1)), float(m.group(2)), float(m.group(3)))
    names = {"red":(255,0,0),"green":(0,128,0),"blue":(0,0,255),"white":(255,255,255),
             "black":(0,0,0),"yellow":(255,255,0),"cyan":(0,255,255),"magenta":(255,0,255),
             "orange":(255,165,0),"purple":(128,0,128),"pink":(255,192,203)}
    if s.lower() in names: return names[s.lower()]
    raise ValueError(f"Can't parse: {s}")

def cmd_convert(args):
    rgb = parse_color(' '.join(args))
    r,g,b = rgb
    h,s,l = rgb_to_hsl(r,g,b)
    hv,sv,v = rgb_to_hsv(r,g,b)
    c,m,y,k = rgb_to_cmyk(r,g,b)
    print(f"HEX:  {rgb_to_hex(r,g,b)}")
    print(f"RGB:  rgb({r}, {g}, {b})")
    print(f"HSL:  hsl({h}, {s}%, {l}%)")
    print(f"HSV:  hsv({hv}, {sv}%, {v}%)")
    print(f"CMYK: cmyk({c}%, {m}%, {y}%, {k}%)")
    print(f"Lum:  {luminance(r,g,b):.4f}")

def cmd_contrast(args):
    if len(args) < 2: print("Usage: contrast <color1> <color2>"); return
    c1, c2 = parse_color(args[0]), parse_color(args[1])
    ratio = contrast_ratio(c1, c2)
    aa = "✅" if ratio >= 4.5 else "❌"
    aaa = "✅" if ratio >= 7 else "❌"
    aa_lg = "✅" if ratio >= 3 else "❌"
    print(f"Color 1: {rgb_to_hex(*c1)} rgb{c1}")
    print(f"Color 2: {rgb_to_hex(*c2)} rgb{c2}")
    print(f"Contrast: {ratio:.2f}:1")
    print(f"WCAG AA:      {aa} (≥4.5)")
    print(f"WCAG AAA:     {aaa} (≥7.0)")
    print(f"WCAG AA Large:{aa_lg} (≥3.0)")

def cmd_palette(args):
    rgb = parse_color(args[0]) if args else (66, 133, 244)
    h,s,l = rgb_to_hsl(*rgb)
    print(f"Base: {rgb_to_hex(*rgb)}")
    print(f"\nComplementary: {rgb_to_hex(*hsl_to_rgb((h+180)%360, s, l))}")
    print(f"Triadic:       {rgb_to_hex(*hsl_to_rgb((h+120)%360, s, l))} {rgb_to_hex(*hsl_to_rgb((h+240)%360, s, l))}")
    print(f"Analogous:     {rgb_to_hex(*hsl_to_rgb((h+30)%360, s, l))} {rgb_to_hex(*hsl_to_rgb((h-30)%360, s, l))}")
    print(f"\nShades:")
    for pct in [90,75,50,25,10]:
        c = hsl_to_rgb(h, s, l*pct/100)
        print(f"  {pct:>3}% → {rgb_to_hex(*c)}")

def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h','--help'):
        print("Usage: colorconv.py <command> [args]\n\nCommands:\n  convert <color>       Convert between color spaces\n  contrast <c1> <c2>    WCAG contrast ratio\n  palette <color>       Generate color palette"); return
    cmds = {"convert": cmd_convert, "contrast": cmd_contrast, "palette": cmd_palette}
    cmd = sys.argv[1]
    if cmd in cmds: cmds[cmd](sys.argv[2:])
    else: print(f"Unknown: {cmd}")

if __name__ == "__main__": main()
