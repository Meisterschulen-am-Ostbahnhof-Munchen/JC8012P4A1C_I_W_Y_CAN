"""Footprints for the Würth WR-PHD 2.54 mm 2x3 board-to-board connection (keypad v3 <-> daughter board,
two of them, at the top and bottom end of the daughter board).

python make_wrphd.py  ->  Keypad.pretty/J_Wurth_WR-PHD_61030621121.kicad_mod   (SMT dual pin header, on the keypad back)
                          Keypad.pretty/J_Wurth_WR-PHD_610306243021.kicad_mod  (SMT dual socket, bottom entry, daughter board)
Dimensions from the Würth datasheets (61030621121 rev 003.002 2025-08-19, 610306243021 rev 003.000 2022-11-08).
Both: pin 1 bottom left (row 1 = odd pins at +y), pitch 2.54, row distance 2.54, 3 pins per row.
Header: pads 1.0 x 3.1 (land pattern 8.5 outside, 2.3 inside), insulator 7.62 x 5.08 x 2.54, pins 6 mm above it
        (pick and place cap 11.24 x 7.2, removed after soldering).
Socket: pads 0.9 x 1.8 (8.2 outside), 6 holes dia 1.1 for the pins coming through the board from below,
        body 7.62 x 5.0, 4.7 high. Mated: the daughter board lies on the header insulator, 2.54 mm above the keypad.
"""
import os, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
P = 2.54
N = 3
XS = [(i - (N - 1) / 2) * P for i in range(N)]
HL = N * P / 2


def u():
    return str(uuid.uuid4())


def txt(kind, val, x, y, layer, hide=False):
    return ('\t(property "%s" "%s"\n\t\t(at %g %g 0)\n\t\t(layer "%s")\n%s\t\t(uuid "%s")\n'
            '\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)\n'
            % (kind, val, x, y, layer, "\t\t(hide yes)\n" if hide else "", u()))


def rect(x0, y0, x1, y1, layer, w):
    return ('\t(fp_rect\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(stroke\n\t\t\t(width %g)\n\t\t\t(type solid)\n\t\t)\n'
            '\t\t(fill no)\n\t\t(layer "%s")\n\t\t(uuid "%s")\n\t)\n' % (x0, y0, x1, y1, w, layer, u()))


def line(x0, y0, x1, y1, layer, w):
    return ('\t(fp_line\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(stroke\n\t\t\t(width %g)\n\t\t\t(type solid)\n\t\t)\n'
            '\t\t(layer "%s")\n\t\t(uuid "%s")\n\t)\n' % (x0, y0, x1, y1, w, layer, u()))


def circle(x, y, r, layer, w, fill):
    return ('\t(fp_circle\n\t\t(center %g %g)\n\t\t(end %g %g)\n\t\t(stroke\n\t\t\t(width %g)\n\t\t\t(type solid)\n\t\t)\n'
            '\t\t(fill %s)\n\t\t(layer "%s")\n\t\t(uuid "%s")\n\t)\n' % (x, y, x + r, y, w, "yes" if fill else "no", layer, u()))


def smd(num, x, y, w, h):
    return ('\t(pad "%s" smd roundrect\n\t\t(at %g %g)\n\t\t(size %g %g)\n\t\t(layers "F.Cu" "F.Mask" "F.Paste")\n'
            '\t\t(roundrect_rratio 0.1)\n\t\t(uuid "%s")\n\t)\n' % (num, x, y, w, h, u()))


def npth(x, y, d):
    return ('\t(pad "" np_thru_hole circle\n\t\t(at %g %g)\n\t\t(size %g %g)\n\t\t(drill %g)\n\t\t(layers "*.Cu" "*.Mask")\n'
            '\t\t(uuid "%s")\n\t)\n' % (x, y, d, d, d, u()))


def footprint(name, descr, body):
    return ('(footprint "%s"\n\t(version 20260206)\n\t(generator "make_wrphd.py")\n\t(layer "F.Cu")\n\t(descr "%s")\n'
            '\t(tags "WR-PHD 2.54 dual SMT")\n%s\t(attr smd)\n\t(duplicate_pad_numbers_are_jumpers no)\n%s\t(embedded_fonts no)\n)\n'
            % (name, descr, body[0], body[1]))


def header():
    name = "J_Wurth_WR-PHD_61030621121"
    props = txt("Reference", "REF**", 0, -5.5, "F.SilkS") + txt("Value", name, 0, 5.5, "F.Fab") + \
        txt("Datasheet", "https://www.we-online.com/components/products/datasheet/61030621121.pdf", 0, 0, "F.Fab", True) + \
        txt("Description", "WR-PHD 2.54 mm SMT dual pin header 2x3, insulator 2.54 mm, pins 6 mm", 0, 0, "F.Fab", True)
    g = rect(-HL, -2.54, HL, 2.54, "F.Fab", 0.1)
    g += line(-HL, 1.54, -HL + 1, 2.54, "F.Fab", 0.1)
    g += rect(-HL - 0.25, -4.5, HL + 0.25, 4.5, "F.CrtYd", 0.05)
    g += circle(XS[0], 4.75, 0.15, "F.SilkS", 0.1, True)
    pads = ""
    for i, x in enumerate(XS):
        pads += smd(str(2 * i + 1), x, 2.7, 1.0, 3.1)
        pads += smd(str(2 * i + 2), x, -2.7, 1.0, 3.1)
    return name, footprint(name, "Wurth WR-PHD 2.54mm SMT dual pin header 2x3, 61030621121", (props, g + pads))


def socket():
    name = "J_Wurth_WR-PHD_610306243021"
    props = txt("Reference", "REF**", 0, -5.3, "F.SilkS") + txt("Value", name, 0, 5.3, "F.Fab") + \
        txt("Datasheet", "https://www.we-online.com/components/products/datasheet/610306243021.pdf", 0, 0, "F.Fab", True) + \
        txt("Description", "WR-PHD 2.54 mm SMT dual socket header 2x3, bottom entry, 4.7 mm high", 0, 0, "F.Fab", True)
    g = rect(-HL, -2.5, HL, 2.5, "F.Fab", 0.1)
    g += line(-HL, 1.5, -HL + 1, 2.5, "F.Fab", 0.1)
    g += rect(-HL - 0.28, -4.35, HL + 0.28, 4.35, "F.CrtYd", 0.05)
    g += circle(XS[0], 4.55, 0.15, "F.SilkS", 0.1, True)
    pads = ""
    for i, x in enumerate(XS):
        pads += smd(str(2 * i + 1), x, 3.2, 0.9, 1.8)
        pads += smd(str(2 * i + 2), x, -3.2, 0.9, 1.8)
        pads += npth(x, 1.27, 1.1) + npth(x, -1.27, 1.1)
    return name, footprint(name, "Wurth WR-PHD 2.54mm SMT dual socket header 2x3, bottom entry, 610306243021", (props, g + pads))


for n, s in (header(), socket()):
    with open(os.path.join(HERE, "Keypad.pretty", n + ".kicad_mod"), "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok", n)
