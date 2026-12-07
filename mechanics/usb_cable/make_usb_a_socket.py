# Detailed 3D CAD model of the overmoulded USB 3.0 Std-A socket of the adapter
# cable, built directly from the supplier drawing:
#   mechanics/docs/usb_cable/usb_a_socket.jpg
#
# Run headless with FreeCAD:
#   "C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" mechanics/usb_cable/make_usb_a_socket.py
#
# Coordinate system (compatible with frame pocket modelling):
#   z = 0      : front face of the overmoulded socket
#   +z         : body direction (0..30 mm body, 30..42 mm strain relief, 42..62 mm cable stub)
#   x          : width (18.00 mm at head, 17.40 mm in Section A-A, 10.00 -> 9.16 mm at relief)
#   y          : thickness (10.50 mm at head, 9.90 mm in Section A-A, 10.00 -> 9.16 mm at relief)
#   +y ("上")  : USB tongue side & embossed SuperSpeed USB (SS) trident logo side
#   -y ("下")  : open mating slot side & plain oval thumb recess side

import math
import os
import FreeCAD as App
import Part

V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__))


def barrel_rrect_wire(w, h, rc, rs=None, z=0.0):
    """Closed 8-edge G1 wire of a w x h rounded rectangle in plane z.

    Top/bottom faces (y = +-h/2) are flat horizontal segments.
    Left/right faces pass through (x = +-w/2, y = 0) with convex barrel radius
    `rs` (e.g. 2*R40.00 on the head; if None or very large, effectively flat)
    and tangent corner fillets of radius `rc` (4*R1.50 on head, 4*R1.20 in A-A).
    Every returned wire has the exact same 8-edge topology and ordering so
    Part.makeLoft produces clean, twist-free analytical/NURBS surfaces.
    """
    hw, hh = w / 2.0, h / 2.0
    rc = min(rc, hw - 0.05, hh - 0.05)
    if rs is None:
        rs = 2000.0
    rs = max(rs, hh + rc + 1.0)

    # Right barrel circle center at (xcs, 0), passing through (+hw, 0)
    xcs = hw - rs
    yc = hh - rc
    dx = math.sqrt((rs - rc) ** 2 - yc ** 2)
    xc = xcs + dx

    # Tangent point between upper-right corner arc (rc) and right barrel arc (rs)
    ux, uy = dx / (rs - rc), yc / (rs - rc)
    xt, yt = xcs + rs * ux, rs * uy

    # Midpoint direction of upper-right corner arc (bisector between (0, 1) and (ux, uy))
    bx, by = ux, 1.0 + uy
    bl = math.hypot(bx, by)
    mx, my = xc + rc * (bx / bl), yc + rc * (by / bl)

    # Build the 8 segments CCW starting from top-right flat end (xc, +hh) -> (-xc, +hh)
    edges = [
        # 1. Top flat edge (+y)
        Part.LineSegment(V(xc, hh, z), V(-xc, hh, z)).toShape(),
        # 2. Top-left corner arc
        Part.Arc(V(-xc, hh, z), V(-mx, my, z), V(-xt, yt, z)).toShape(),
        # 3. Left barrel arc (-x)
        Part.Arc(V(-xt, yt, z), V(-hw, 0.0, z), V(-xt, -yt, z)).toShape(),
        # 4. Bottom-left corner arc
        Part.Arc(V(-xt, -yt, z), V(-mx, -my, z), V(-xc, -hh, z)).toShape(),
        # 5. Bottom flat edge (-y)
        Part.LineSegment(V(-xc, -hh, z), V(xc, -hh, z)).toShape(),
        # 6. Bottom-right corner arc
        Part.Arc(V(xc, -hh, z), V(mx, -my, z), V(xt, -yt, z)).toShape(),
        # 7. Right barrel arc (+x)
        Part.Arc(V(xt, -yt, z), V(hw, 0.0, z), V(xt, yt, z)).toShape(),
        # 8. Top-right corner arc
        Part.Arc(V(xt, yt, z), V(mx, my, z), V(xc, hh, z)).toShape(),
    ]
    return Part.Wire(edges)


def rrect_prism(w, h, rc, z0, z1, rs=None):
    face = Part.Face(barrel_rrect_wire(w, h, rc, rs=rs, z=z0))
    return face.extrude(V(0, 0, z1 - z0))


def taper_half_w(z):
    """Exact front-view half-width profile from z=15.0 (9.00) to z=30.0 (5.00):
    G1 tangent arc from z=15..24.35 transitioning tangentially to 21.5 deg cone,
    hitting 5.000000 mm (width 10.00 mm) at z=30.0."""
    theta = math.radians(21.5)
    c = math.cos(theta)
    R = (15.0 * math.tan(theta) - 4.0) * c / (1.0 - c)
    zt = 15.0 + R * math.sin(theta)
    if z <= 15.0:
        return 9.0
    if z <= zt:
        dz = z - 15.0
        return 9.0 - (R - math.sqrt(R * R - dz * dz))
    xt = 9.0 - R * (1.0 - c)
    return xt - (z - zt) * math.tan(theta)


def taper_half_h(z):
    """Exact side-view half-thickness profile from z=15.0 (5.25) to z=30.0 (5.00),
    G1 tangent at z=15.0."""
    if z <= 15.0:
        return 5.25
    # Circular arc tangent to vertical at z=15, passing through (30, 5.00): R = 450.125
    R = 450.125
    dz = z - 15.0
    return 5.25 - (R - math.sqrt(R * R - dz * dz))


def build_outer_overmould():
    # 1. Straight head: z = 0.00 .. 15.00 (18.00 x 10.50, 2*R40.00 sides, 4*R1.50 corners)
    head = rrect_prism(18.00, 10.50, 1.50, 0.0, 15.00, rs=40.00)

    # Fillet the front outer perimeter edge at z = 0 with R0.50 (per drawing)
    front_edges = [
        e for e in head.Edges
        if abs(e.BoundBox.ZMin) < 1e-4 and abs(e.BoundBox.ZMax) < 1e-4
    ]
    head = head.makeFillet(0.50, front_edges)

    # 2. Smooth G1 body taper: z = 15.00 .. 30.00 -> transitions from
    #    (18.00 x 10.50, rc=1.50, rs=40.00) to strain-relief top (10.00 x 10.00, rc=4.20)
    z_samples = [15.0, 16.5, 18.0, 20.0, 22.0, 24.0, 26.0, 28.0, 30.0]
    taper_wires = []
    for z in z_samples:
        u = (z - 15.0) / 15.0
        # Smooth Hermite blend of corner radius 1.50 -> 4.20 and side radius 40 -> 120
        s = u * u * (3.0 - 2.0 * u)
        w = 2.0 * taper_half_w(z)
        h = 2.0 * taper_half_h(z)
        rc = 1.50 + (4.20 - 1.50) * s
        rs = 40.00 + (120.00 - 40.00) * s
        taper_wires.append(barrel_rrect_wire(w, h, rc, rs=rs, z=z))
    taper = Part.makeLoft(taper_wires, True, False)

    # 3. Tapered strain relief boot: z = 30.00 .. 42.00
    #    10.00 x 10.00 (rc=4.20, 1.60 mm flat web) -> 9.16 x 9.16 (rc=3.78, 1.60 mm flat web)
    relief_wires = [
        barrel_rrect_wire(10.00, 10.00, 4.20, rs=120.0, z=30.00),
        barrel_rrect_wire(9.16, 9.16, 3.78, rs=120.0, z=42.00),
    ]
    relief = Part.makeLoft(relief_wires, True, True)

    body = head.fuse([taper, relief]).removeSplitter()

    # 4. Circumferential curved groove (Section A-A: 17.40 x 9.90, 4*R1.20;
    #    bounded by coaxial Y-cylinders R30.00 and R32.00 centered at z = -20.00
    #    so apex at x = 0 sits at z = 10.00 and z = 12.00)
    groove_outer = rrect_prism(19.00, 11.50, 1.50, 7.50, 13.00, rs=40.50)
    groove_inner = rrect_prism(17.40, 9.90, 1.20, 7.00, 13.50, rs=39.70)
    groove_shell = groove_outer.cut(groove_inner)

    cyl_outer = Part.makeCylinder(32.00, 24.0, V(0, -12.0, -20.00), V(0, 1, 0))
    cyl_inner = Part.makeCylinder(30.00, 24.0, V(0, -12.0, -20.00), V(0, 1, 0))
    cyl_band = cyl_outer.cut(cyl_inner)
    body = body.cut(groove_shell.common(cyl_band)).removeSplitter()

    # 5. Three alternating keyhole flex-slots in the strain relief:
    #    - z = 32.25 (9.75 from end): X-slot pair (left/right)
    #    - z = 35.75 (6.25 from end): Y-slot pair (top/bottom)
    #    - z = 39.25 (2.75 from end): X-slot pair (left/right)
    #    Each slot has 2.00 mm central web (inner tip at u = +-1.00), R0.75 inner
    #    radius (center at u = +-1.75), and 6.00 deg flare (3.00 deg each wall).
    slot_cutters = []
    r_tip = 0.75
    uc = 1.00 + r_tip  # 1.75 mm
    half_ang = math.radians(3.00)
    ut = uc - r_tip * math.sin(half_ang)
    dz_t = r_tip * math.cos(half_ang)
    u_far = 8.0
    dz_far = dz_t + (u_far - ut) * math.tan(half_ang)

    slot_specs = [(32.25, "x"), (35.75, "y"), (39.25, "x")]
    for zc, axis in slot_specs:
        for sgn in (-1.0, 1.0):
            if axis == "x":
                p_top_far = V(sgn * u_far, -8.0, zc - dz_far)
                p_top_tan = V(sgn * ut, -8.0, zc - dz_t)
                p_arc_mid = V(sgn * 1.00, -8.0, zc)
                p_bot_tan = V(sgn * ut, -8.0, zc + dz_t)
                p_bot_far = V(sgn * u_far, -8.0, zc + dz_far)
                extrude_vec = V(0, 16.0, 0)
            else:
                p_top_far = V(-8.0, sgn * u_far, zc - dz_far)
                p_top_tan = V(-8.0, sgn * ut, zc - dz_t)
                p_arc_mid = V(-8.0, sgn * 1.00, zc)
                p_bot_tan = V(-8.0, sgn * ut, zc + dz_t)
                p_bot_far = V(-8.0, sgn * u_far, zc + dz_far)
                extrude_vec = V(16.0, 0, 0)

            w_slot = Part.Wire([
                Part.LineSegment(p_top_far, p_top_tan).toShape(),
                Part.Arc(p_top_tan, p_arc_mid, p_bot_tan).toShape(),
                Part.LineSegment(p_bot_tan, p_bot_far).toShape(),
                Part.LineSegment(p_bot_far, p_top_far).toShape(),
            ])
            slot_cutters.append(Part.Face(w_slot).extrude(extrude_vec))

    body = body.cut(slot_cutters).removeSplitter()

    # Fillet bottom edge of strain relief (z = 42.00) and outer breakout edges of
    # the 6 keyhole slots with R0.30 (per drawing R0.30 callouts).
    bot_edges = [
        e for e in body.Edges
        if abs(e.BoundBox.ZMin - 42.0) < 1e-3 and abs(e.BoundBox.ZMax - 42.0) < 1e-3
    ]
    body = body.makeFillet(0.30, bot_edges)

    # Outer breakout edges of the 6 keyhole slots lie on the strain relief surface
    # (z in 30.8..40.8) and curve in 3D (neither purely straight along X nor purely along Y,
    # and outside the inner R0.75 cylinder |x|>2.0 or |y|>2.0).
    slot_outer_edges = []
    for e in body.Edges:
        bb = e.BoundBox
        if 30.8 < bb.ZMin and bb.ZMax < 41.0:
            # Exclude straight extruded generator edges of the slot walls/arcs:
            # X-slot generator edges span full Y (-4.9..+4.9) at constant X,Z (XLength < 1e-3)
            # Y-slot generator edges span full X (-4.9..+4.9) at constant Y,Z (YLength < 1e-3)
            if bb.XLength > 0.05 and bb.YLength > 0.05 and bb.ZLength > 0.05:
                slot_outer_edges.append(e)
    if slot_outer_edges:
        body = body.makeFillet(0.30, slot_outer_edges)

    # 6. Two 7.00 x 13.00 oval thumb recesses (z = 13.50 .. 26.50, floor at |y| = 4.75,
    #    i.e. 0.50 mm deep from the 10.50 head/upper taper on both +Y and -Y faces)
    #    In FreeCAD Part.Ellipse(center, major_r, minor_r), major_r >= minor_r;
    #    default plane is XY with major along +X, so rotate so major (6.50) lies along Z
    #    and minor (3.50) lies along X in plane y = +-4.75.
    for sgn in (-1.0, 1.0):
        el = Part.Ellipse(V(0, 0, 0), 6.50, 3.50).toShape()
        # Rotate: local X (major=6.5) -> global Z, local Y (minor=3.5) -> global X
        # Check: R maps (1,0,0)->(0,0,1), (0,1,0)->(1,0,0), (0,0,1)->(0,1,0) (det=+1)
        pl = App.Placement()
        pl.Rotation = App.Rotation(V(0, 1, 0), V(0, 0, 1), V(1, 0, 0), "ZXY")
        # Wait: let's set placement explicitly via matrix to be 100% exact!
        m = App.Matrix(
            0, 1, 0, 0,
            0, 0, 1, sgn * 4.75,
            1, 0, 0, 20.00,
            0, 0, 0, 1,
        )
        el_wire = Part.Wire([el.transformed(m)])
        oval_cut = Part.Face(el_wire).extrude(V(0, sgn * 2.0, 0))
        body = body.cut(oval_cut)

    # 7. Embossed 0.20 mm SuperSpeed USB ("SS" + trident) logo inside the +Y oval
    #    recess (y = 4.75 .. 4.95, standing 0.20 mm proud of the recess floor).
    logo = build_superspeed_usb_logo(y0=4.74, height=0.21)
    body = body.fuse(logo).removeSplitter()

    # 8. Stepped 1.20 mm front recess (4*R1.00) + USB-A receptacle cavity + cable bore
    #    Outer shallow lip (z = 0..0.45): 15.40 x 7.70, R1.00
    #    Main 1.20 mm pocket (z = 0..1.20): 14.70 x 7.00, R1.00
    #    Shell pocket (z = 1.20..10.60): 13.10 x 5.72
    body = body.cut(rrect_prism(15.40, 7.70, 1.00, -0.1, 0.45))
    body = body.cut(rrect_prism(14.70, 7.00, 1.00, -0.1, 1.20))
    body = body.cut(Part.makeBox(13.10, 5.72, 9.45, V(-6.55, -2.86, 1.15)))
    # Cable bore at z = 42.0
    body = body.cut(Part.makeCylinder(2.10, 4.0, V(0, 0, 39.0), V(0, 0, 1)))

    return body.removeSplitter()


def make_capsule_xz(x1, z1, x2, z2, r, y0, dy):
    """2D rounded-cap stroke of radius `r` (width 2*r) from (x1,z1) to (x2,z2),
    extruded from y = y0 by dy."""
    c1 = Part.makeCylinder(r, dy, V(x1, y0, z1), V(0, 1, 0))
    c2 = Part.makeCylinder(r, dy, V(x2, y0, z2), V(0, 1, 0))
    dx, dz = x2 - x1, z2 - z1
    L = math.hypot(dx, dz)
    if L < 1e-6:
        return c1
    nx, nz = -dz / L * r, dx / L * r
    pts = [
        V(x1 + nx, y0, z1 + nz),
        V(x2 + nx, y0, z2 + nz),
        V(x2 - nx, y0, z2 - nz),
        V(x1 - nx, y0, z1 - nz),
        V(x1 + nx, y0, z1 + nz),
    ]
    bar = Part.Face(Part.makePolygon(pts)).extrude(V(0, dy, 0))
    return bar.fuse([c1, c2])


def make_arc_band_xz(cx, cz, r_mid, r_half, deg_start, deg_end, y0, dy):
    """Analytical circular-arc stroke of centerline radius `r_mid` and half-width
    `r_half` from `deg_start` to `deg_end` (CCW, deg_end > deg_start) with rounded
    end caps, extruded along +Y from y0 by dy."""
    ro = r_mid + r_half
    ri = r_mid - r_half
    a0 = math.radians(deg_start)
    a1 = math.radians(deg_end)
    am = 0.5 * (a0 + a1)

    p_o0 = V(cx + ro * math.cos(a0), y0, cz + ro * math.sin(a0))
    p_om = V(cx + ro * math.cos(am), y0, cz + ro * math.sin(am))
    p_o1 = V(cx + ro * math.cos(a1), y0, cz + ro * math.sin(a1))

    p_i0 = V(cx + ri * math.cos(a0), y0, cz + ri * math.sin(a0))
    p_im = V(cx + ri * math.cos(am), y0, cz + ri * math.sin(am))
    p_i1 = V(cx + ri * math.cos(a1), y0, cz + ri * math.sin(a1))

    w = Part.Wire([
        Part.Arc(p_o0, p_om, p_o1).toShape(),
        Part.LineSegment(p_o1, p_i1).toShape(),
        Part.Arc(p_i1, p_im, p_i0).toShape(),
        Part.LineSegment(p_i0, p_o0).toShape(),
    ])
    band = Part.Face(w).extrude(V(0, dy, 0))
    cap0 = Part.makeCylinder(
        r_half, dy, V(cx + r_mid * math.cos(a0), y0, cz + r_mid * math.sin(a0)), V(0, 1, 0)
    )
    cap1 = Part.makeCylinder(
        r_half, dy, V(cx + r_mid * math.cos(a1), y0, cz + r_mid * math.sin(a1)), V(0, 1, 0)
    )
    return band.fuse([cap0, cap1])


def make_rotated_S_xz(xc, zc, y0, dy, r_stroke=0.14):
    """Analytical rotated 'S' glyph (reading upward along -Z, matching the supplier
    drawing's SS logo) centered at (xc, zc): two tangent circular-arc strokes."""
    R = 0.58
    # Left loop centered at (xc - R, zc): sweeps 0 deg (xc, zc) -> 90 (bottom) -> 180 (left) -> 252 (top-left open tip)
    left_loop = make_arc_band_xz(xc - R, zc, R, r_stroke, 0.0, 252.0, y0, dy)
    # Right loop centered at (xc + R, zc): sweeps 180 deg (xc, zc) -> 270 (top) -> 360 (right) -> 432 (bottom-right open tip)
    right_loop = make_arc_band_xz(xc + R, zc, R, r_stroke, 180.0, 432.0, y0, dy)
    return left_loop.fuse(right_loop)


def build_superspeed_usb_logo(y0=4.74, height=0.21):
    """Builds the embossed SuperSpeed USB ('SS' + trident) solid on the +Y oval floor."""
    r = 0.16  # 0.32 mm stroke width
    parts = []

    # 1. Trident arrow head pointing toward -Z (socket face): tip at z = 14.55
    arrow_pts = [
        V(0.0, y0, 14.55),
        V(0.68, y0, 15.65),
        V(-0.68, y0, 15.65),
        V(0.0, y0, 14.55),
    ]
    parts.append(Part.Face(Part.makePolygon(arrow_pts)).extrude(V(0, height, 0)))

    # 2. Central trident stem from arrow base (z=15.55) down into the center spine of the upper 'S' (z=21.85)
    parts.append(make_capsule_xz(0.0, 15.55, 0.0, 21.85, r, y0, height))

    # 3. Right branch (+X) -> Square node
    parts.append(make_capsule_xz(0.0, 19.30, 1.32, 17.95, 0.15, y0, height))
    parts.append(make_capsule_xz(1.32, 17.95, 1.32, 17.05, 0.15, y0, height))
    parts.append(Part.makeBox(0.88, height, 0.88, V(1.32 - 0.44, y0, 16.95 - 0.44)))

    # 4. Left branch (-X) -> Circle node
    parts.append(make_capsule_xz(0.0, 20.55, -1.35, 19.20, 0.15, y0, height))
    parts.append(make_capsule_xz(-1.35, 19.20, -1.35, 18.20, 0.15, y0, height))
    parts.append(Part.makeCylinder(0.50, height, V(-1.35, y0, 18.10), V(0, 1, 0)))

    # 5. Upper and lower rotated 'S' glyphs ("SS")
    parts.append(make_rotated_S_xz(0.0, 21.85, y0, height, r_stroke=0.14))
    parts.append(make_rotated_S_xz(0.0, 24.45, y0, height, r_stroke=0.14))

    return parts[0].fuse(parts[1:]).removeSplitter()


def build_usb_a_insert():
    """Builds the metallic USB 3.0 Std-A receptacle shell (with 4 flared entry lips)
    and the SuperSpeed blue insulator tongue (with chamfered lead-in tip and contact ribs)."""
    # Shell: 13.10 x 5.72 outside, 12.50 x 5.12 inside (0.30 mm sheet), z = 1.20 .. 10.60
    T = 0.30
    outer = Part.makeBox(13.10, 5.72, 9.40, V(-6.55, -2.86, 1.20))
    inner = Part.makeBox(12.50, 5.12, 9.10, V(-6.25, -2.56, 1.20))
    shell = outer.cut(inner)

    # Four flared lead-in lips curving from the inner opening at z = 1.20 out to z = 0.58
    # inside the 1.20 mm front recess (matching top & section views in the drawing)
    lips = []
    # Top (+Y) and bottom (-Y) flared lips (width 11.4 mm)
    for sgn in (-1.0, 1.0):
        y_in = sgn * 2.56
        y_out = sgn * (2.56 + T)
        pts = [
            V(-5.70, y_in, 1.25),
            V(-5.70, y_in + sgn * 0.55, 0.58),
            V(-5.70, y_out + sgn * 0.55, 0.58 + T * 0.5),
            V(-5.70, y_out, 1.25),
            V(-5.70, y_in, 1.25),
        ]
        lips.append(Part.Face(Part.makePolygon(pts)).extrude(V(11.40, 0, 0)))

    # Left (-X) and right (+X) flared lips (height 4.2 mm)
    for sgn in (-1.0, 1.0):
        x_in = sgn * 6.25
        x_out = sgn * (6.25 + T)
        pts = [
            V(x_in, -2.10, 1.25),
            V(x_in + sgn * 0.55, -2.10, 0.58),
            V(x_out + sgn * 0.55, -2.10, 0.58 + T * 0.5),
            V(x_out, -2.10, 1.25),
            V(x_in, -2.10, 1.25),
        ]
        lips.append(Part.Face(Part.makePolygon(pts)).extrude(V(0, 4.20, 0)))

    shell = shell.fuse(lips).removeSplitter()

    # USB 3.0 Std-A insulator tongue on the +Y ("上") upper side:
    # 11.00 mm wide, 1.84 mm thick, z = 1.75 .. 10.30, with 0.55 mm upper gap to shell
    # and chamfered mating lead-in tip at z = 1.75 (per longitudinal section drawing)
    y_top = 2.56 - 0.55          # +2.01
    y_bot = y_top - 1.84         # +0.17
    t_pts = [
        V(-5.50, y_top, 1.75),
        V(-5.50, y_top, 10.30),
        V(-5.50, y_bot, 10.30),
        V(-5.50, y_bot, 2.35),
        V(-5.50, y_bot + 0.55, 1.75),
        V(-5.50, y_top, 1.75),
    ]
    tongue = Part.Face(Part.makePolygon(t_pts)).extrude(V(11.00, 0, 0))

    # Rear base block of the insulator inside the shell back (z = 9.90 .. 10.30)
    base = Part.makeBox(12.50, 5.12, 0.40, V(-6.25, -2.56, 9.90))
    insulator = tongue.fuse(base).removeSplitter()

    # 9 gold contact pads (4 USB 2.0 + 5 SuperSpeed front pads) represented cleanly
    # as 5 SuperSpeed front pads + 4 USB 2.0 pads slightly recessed/flush on y_bot
    contacts = []
    # 5 SuperSpeed front pads near tip (pitch 1.50 mm, width 0.80 mm)
    for i in range(5):
        xc = (i - 2) * 1.60
        contacts.append(Part.makeBox(0.80, 0.12, 2.00, V(xc - 0.40, y_bot - 0.08, 2.45)))
    # 4 USB 2.0 wiping contacts further back (x = +-3.5, +-1.0)
    for xc in (-3.50, -1.00, 1.00, 3.50):
        contacts.append(Part.makeBox(0.90, 0.14, 4.60, V(xc - 0.45, y_bot - 0.10, 4.80)))
    contact_shp = contacts[0].fuse(contacts[1:])

    return shell, insulator, contact_shp


def main():
    body = build_outer_overmould()
    shell, insulator, contacts = build_usb_a_insert()
    cable = Part.makeCylinder(2.10, 20.0, V(0, 0, 42.0), V(0, 0, 1))

    doc = App.newDocument("usb_a_socket")
    items = [
        ("overmould", body, (0.16, 0.16, 0.17)),
        ("shell", shell, (0.76, 0.77, 0.80)),
        ("insulator", insulator, (0.05, 0.38, 0.78)),
        ("contacts", contacts, (0.85, 0.68, 0.18)),
        ("cable", cable, (0.12, 0.12, 0.13)),
    ]
    for name, shp, col in items:
        o = doc.addObject("Part::Feature", name)
        o.Shape = shp
        if hasattr(o, "ViewObject") and o.ViewObject:
            o.ViewObject.ShapeColor = col

    doc.recompute()
    for o in doc.Objects:
        assert o.Shape.isValid(), f"Invalid shape: {o.Name}"
        bb = o.Shape.BoundBox
        print(
            f"{o.Name:10s} vol {o.Shape.Volume:8.1f}  "
            f"x {bb.XLength:6.2f} y {bb.YLength:6.2f} z {bb.ZMin:6.2f}..{bb.ZMax:6.2f}"
        )

    # Verify key cross-sections against supplier drawing dimensions
    for z_chk, label in [(5.0, "Head"), (10.3, "Section A-A"), (30.0, "Relief top"), (41.69, "Relief bot")]:
        sl = body.slice(V(0, 0, 1), z_chk)
        comp = Part.Compound(sl)
        comp.tessellate(0.01)
        bb = comp.BoundBox
        print(f"  slice z={z_chk:5.2f} ({label:11s}): {bb.XLength:.2f} x {bb.YLength:.2f} mm")

    out_step = os.path.join(HERE, "usb_a_socket.step")
    # Export with colors if Import module is available, fallback to Part.export
    try:
        import Import
        Import.export(doc.Objects, out_step)
    except Exception:
        Part.export(doc.Objects, out_step)
    print("written", out_step)


main()
