# Envelope model of the overmoulded USB-A socket of the adapter cable,
# from the supplier drawing mechanics/docs/usb_cable/usb_a_socket.jpg.
#
#   "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" make_usb_a_socket.py
#
# Coordinates: face of the socket at z = 0, body along +z, cable leaves at
# z = 42 (+ 20 mm cable stub). x = width (18.0), y = thickness (10.5).
# Envelope for frame pockets: the outer dimensions are from the drawing, the
# taper and the strain relief grooves are approximated, the USB-A opening and
# the tongue follow the USB 3.0 Std-A receptacle.
import os
import FreeCAD as App
import Part

V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__))


def rrect(w, h, r, z):
    """Closed wire of a w x h rectangle with corner radius r in the plane z."""
    x, y = w / 2, h / 2
    e = []
    pts = [(x - r, -y), (x, -y + r), (x, y - r), (x - r, y),
           (-x + r, y), (-x, y - r), (-x, -y + r), (-x + r, -y)]
    ctr = [(x - r, -y + r), (x - r, y - r), (-x + r, y - r), (-x + r, -y + r)]
    s = 0.7071067811865476
    dirs = [(s, -s), (s, s), (-s, s), (-s, -s)]
    for i in range(4):
        a, b = pts[2 * i], pts[2 * i + 1]
        c = ctr[i]
        m = V(c[0] + r * dirs[i][0], c[1] + r * dirs[i][1], z)
        e.append(Part.Arc(V(a[0], a[1], z), m, V(b[0], b[1], z)).toShape())
        n = pts[(2 * i + 2) % 8]
        e.append(Part.LineSegment(V(b[0], b[1], z), V(n[0], n[1], z)).toShape())
    return Part.Wire(Part.__sortEdges__(e))


def prism(w, h, r, z0, z1):
    return Part.Face(rrect(w, h, r, z0)).extrude(V(0, 0, z1 - z0))


# head: 18.0 x 10.5, R1.0, straight down to the section A-A (13.5)
head = prism(18.0, 10.5, 1.0, 0, 13.5)
# taper (front view R30/R32, side view 6 deg) down to the strain relief at 30
secs = [rrect(17.4, 9.9, 1.2, 13.5), rrect(16.6, 9.8, 1.3, 19.0),
        rrect(13.6, 9.55, 1.4, 25.0), rrect(10.0, 9.16, 1.5, 30.0)]
taper = Part.makeLoft(secs, True, False)
# strain relief 10.0 x 9.16, 12 mm, with alternating grooves
relief = prism(10.0, 9.16, 1.5, 30.0, 42.0)
body = head.fuse([taper, relief])
for zc, wz, side in [(32.0, 0.6, "x"), (34.5, 1.5, "y"), (37.0, 0.6, "x"),
                     (39.5, 1.5, "y")]:
    # slots from both sides, 2.0 mm web in the middle
    for sgn in (-1, 1):
        if side == "x":
            b = Part.makeBox(5, 12, wz, V(1.0 if sgn > 0 else -6.0, -6, zc - wz / 2))
        else:
            b = Part.makeBox(12, 5, wz, V(-6, 1.0 if sgn > 0 else -6.0, zc - wz / 2))
        body = body.cut(b)

# USB-A opening: shell 12.5 x 5.12 outside, 0.3 sheet, 10 mm deep
SH_W, SH_H, SH_D, T = 12.5, 5.12, 10.0, 0.3
body = body.cut(Part.makeBox(SH_W, SH_H, SH_D, V(-SH_W / 2, -SH_H / 2, 0)))
shell = Part.makeBox(SH_W, SH_H, SH_D, V(-SH_W / 2, -SH_H / 2, 0)).cut(
    Part.makeBox(SH_W - 2 * T, SH_H - 2 * T, SH_D - T,
                 V(-SH_W / 2 + T, -SH_H / 2 + T, 0)))
# tongue 11.0 x 1.84, 8.4 long from the back of the shell, on the upper side
tongue = Part.makeBox(11.0, 1.84, 8.4, V(-5.5, SH_H / 2 - T - 0.6 - 1.84, SH_D - T - 8.4))
insert = shell.fuse(tongue)

cable = Part.makeCylinder(2.1, 20.0, V(0, 0, 42.0), V(0, 0, 1))

doc = App.newDocument("usb_a_socket")
for name, shp, col in [("overmould", body, (0.15, 0.15, 0.15)),
                       ("insert", insert, (0.75, 0.75, 0.78)),
                       ("cable", cable, (0.1, 0.1, 0.1))]:
    o = doc.addObject("Part::Feature", name)
    o.Shape = shp.removeSplitter() if name == "overmould" else shp
    if hasattr(o, "ViewObject") and o.ViewObject:
        o.ViewObject.ShapeColor = col
doc.recompute()
for o in doc.Objects:
    assert o.Shape.isValid(), o.Name
    bb = o.Shape.BoundBox
    print(f"{o.Name:10s} vol {o.Shape.Volume:8.1f}  "
          f"x {bb.XLength:.2f} y {bb.YLength:.2f} z {bb.ZMin:.2f}..{bb.ZMax:.2f}")
Part.export(doc.Objects, os.path.join(HERE, "usb_a_socket.step"))
print("written", os.path.join(HERE, "usb_a_socket.step"))
