"""Slim screwless two-part snap-fit case for Pico-CEC (XIAO RP2040 + WP-905 HDMI adapter).

Based on the Pico-CEC enclosure (gkoh/pico-cec, LaserBearIndustries/CEC_Enabler).
The upper part is set back along the whole -X side to clear a long DE10-Nano power
plug; a sloped eave and a low rim cover the adapter board edge there. PCB corner cut 5 x 8.5.
Units mm. Assembled coordinates: HDMI runs along Y, Z is up.
Run: .venv/bin/python turn_case.py

The XIAO lies across the case between the HDMI shells; USB-C exits on the +X side.
Closing: rigid hooks on the -X side go in first, then the +X side is pressed down
and a long horizontal spring bar clicks. Nothing flexes across the print layers.
"""
import zipfile
import numpy as np
import manifold3d as m3
from manifold3d import Manifold as M, CrossSection as C


# --- main dimensions -------------------------------------------------------
HX, HY = 15.7, 21.0          # outer half width / length
UP = .4                      # XIAO height trim: room for the wire joints below it
BOT, SPLIT, TOP = -2.7, 4.5, 10.8+UP
FLOOR, ROOF = -1.5, 9.6+UP
FY, FI = -22.4, -20.9         # front face (HDMI socket side): outer, inner
IX, IY = 14.2, 19.5          # inner half width / length
R_OUT, R_IN = 3.3, 1.5       # vertical corner radii
CH_BOT, CH_TOP = 0.8, 1.2    # edge chamfers
PCB_BOT, PCB_TOP = 0.5, 2.1  # HDMI adapter board, measured: 28 x 29.5, holes 22 x 17, d 3.0
HDMI_Z = 2.325
X_BOT, X_TOP = 5.0+UP, 6.2+UP      # XIAO board; component side faces the roof
USB_Z = X_TOP + 1.6
CUT_X, CUT_Y = 5.0, 8.5       # corner cut off the adapter board (across, along); traces start ~1 mm past this
PX, PY = -14+CUT_X, 19.25-CUT_Y          # remaining board edges at the cut
NX, NY = PX-.4-1.2, PY+.4+1.4            # outer faces of the notch
PINS = ((11, 13), (11, -4), (-11, -4))
R_N = 2.0                                # outer radius at the notch corners
RIM_X = -15.1                            # low rim beside the board edge
CLR_R = 4.75                             # eave and rim stay outside this radius round the plug axis
PLUG_X, PLUG_Z = -17.0, 5.6              # power jack axis (MiSTer MBModel)
BAR_X, BAR_T = 8.2, .8                   # spring bar: half free length, thickness
LX = -10.7                               # outer face of the set-back side
CX, CY = -5.3, 2.0                       # XIAO turned 90 deg: USB-C through the +X wall
T_Y0, T_Y1 = -17.9, -11.9                # rigid front hook on the -X side
H_Y0, H_Y1 = 12.0, 17.5                  # rigid rear hook on the -X side
COLS = ((-11.7, -8.3), (12.3, 15.5))     # columns on the +X side, also carry keys and the bar
BARS = ((COLS[0][1], COLS[1][0]),)
SB_OUT, SB_T, SB_LIP = 13.8, 1.2, 14.9  # spring bar: outer face, thickness, lip
SB_TOP = 4.5
ROD_X, ROD_Z, ROD_END = SB_OUT-SB_T-.95, 3.3, 15.0   # lock: 1.75 mm filament behind the bar
# Button positions from Seeed's XIAO RP2040 v1.3 KiCad board / STEP model
BTN_X, BTN_Y = 4.064, .13    # BOOT at -X, RESET at +X
BTN_TOP = X_TOP + 1.65
BB_W, BB_GAP = 2.6, .6       # BOOT push button in the roof: half width, slot
BB_ROOT, BB_T = 6.0, .8      # where its tongue joins the roof (x), tongue thickness
BB_PLAY = .35                # free travel before the button is touched


def box(x0, x1, y0, y1, z0, z1):
    return M.cube((x1-x0, y1-y0, z1-z0)).translate((x0, y0, z0))


def prism(x0, x1, y0, y1, rl, rr, z0, z1, ch0=0., ch1=0.):
    """Rounded box, corner radius rl on the -X side and rr on +X, edge chamfers."""
    out = []
    for cx, cy, q in ((x0+rl, y0+rl, rl), (x0+rl, y1-rl, rl), (x1-rr, y0+rr, rr), (x1-rr, y1-rr, rr)):
        out += [cyl(cx, cy, z0, z0+.01, q-ch0), cyl(cx, cy, z0+ch0, z1-ch1, q),
                cyl(cx, cy, z1-.01, z1, q-ch1)]
    return M.batch_hull(out)


def outline(d, z0, z1, ch0=0., ch1=0.):
    return prism(LX-d, HX+d, FY-d, HY+d, R_N+d, R_OUT+d, z0, z1, ch0, ch1)


def place(s):
    """XIAO frame (USB towards -Y) -> case frame (USB towards +X)."""
    return s.rotate((0, 0, 90)).translate((CX, CY, 0))


def both(s):
    return s + s.mirror((1, 0, 0))


def cyl(x, y, z0, z1, r, r2=None):
    return M.cylinder(z1-z0, r, r if r2 is None else r2, 64).translate((x, y, z0))


def rrect(hx, hy, r):
    return C.square((2*(hx-r), 2*(hy-r)), True).offset(r, m3.JoinType.Round, 2, 64)


def slab(hx, hy, r, z0, z1):
    return M.extrude(rrect(hx, hy, r), z1-z0).translate((0, 0, z0))


def along_y(points, y0, y1):
    """Convex (x, z) profile extruded along Y."""
    return M.hull_points([(x, y, z) for x, z in points for y in (y0, y1)])


def hdmi(sx, sz, grow, y0, y1):
    """HDMI shell outline (wide side up), lengthwise along Y."""
    pts = [(6.95, 1.4), (6.95, -1.4), (5.725, -1.75), (4.75, -2.875)]
    pts = [(x*sx+grow, z*sz+(grow if z > 0 else -grow)) for x, z in pts]
    pts += [(-x, z) for x, z in pts]
    return along_y([(x, z+HDMI_Z) for x, z in pts], y0, y1)


def usb_hole(grow, y0, y1):
    a = [M.cylinder(y1-y0, 1.6+grow, 1.6+grow, 64).rotate((-90, 0, 0)).translate((x, y0, USB_Z))
         for x in (-2.95, 2.95)]
    return M.batch_hull(a)


def slot(x, y, r, z0, z1):
    return M.batch_hull([cyl(-x, y, z0, z1, r), cyl(x, y, z0, z1, r)])


KEYS = (13.9, -10.0)           # lid keys (at the columns) that stop lengthwise sliding
KEY_W, KEY_GAP = 2.8, .1


def rod(r, y0, y1):
    return M.cylinder(y1-y0, r, r, 32).rotate((-90, 0, 0)).translate((ROD_X, y0, ROD_Z))


def boot_button(g):
    """Outline of the roof tongue over the BOOT button, grown by g."""
    x, y, w = CX-BTN_Y, CY-BTN_X, BB_W+g
    return M.batch_hull([cyl(x, y, 0, 30, w), box(BB_ROOT-.1, BB_ROOT, y-w, y+w, 0, 30)])


def key(y, g=0.):
    """Key on the lid / its slot in the base wall (g = clearance per side), tapered tip."""
    h = KEY_W/2+g
    return M.hull_points([(x, y+q*w, z) for x in (13.5, 14.95+g) for q in (-1, 1)
                          for w, z in ((h, 5.2), (h, 3.0-g), (h-.4, 2.4-g))])


def base():
    ye = PY+.4                                   # end of the uncut board side
    s = outline(0, BOT, SPLIT, CH_BOT)
    s += prism(RIM_X, 0, -10.65, ye, 1.2, 1.2, BOT, 2.1, CH_BOT)      # shelf and rim at the board edge
    s -= M.cylinder(50, CLR_R, CLR_R, 96).rotate((-90, 0, 0)).translate((PLUG_X, -25, PLUG_Z))
    s -= box(-14.25, 0, -10.45, ye+1, .35, 9)
    s += prism(-12.3, 0, FI-.3, -9, 1.5, 1.5, BOT, 1.8, CH_BOT)       # low front side wall
    s -= box(-14.25, -9.4, -10.65, ye, .35, 9) + box(-20, -9.4, -10.65, ye, 2.1, 9) + box(-20, -9.3, FI, -10.6, 1.8, 9)
    s -= prism(-9.4, IX, FI, IY, .2, R_IN, FLOOR, 9)
    s -= prism(-13.3, 0, -9.4, ye-1.2, .8, .8, FLOOR, 9) + prism(-10.8, 0, -18.4, -9, .2, .2, FLOOR, 9)
    s -= prism(-9.4, 14.4, -11, 19.5, .8, .8, .2, 9)                  # room around the board
    # relief along the power plug
    s -= M.cylinder(50, 6.3, 6.3, 96).rotate((-90, 0, 0)).translate((PLUG_X, -25, PLUG_Z)) - box(-20, 0, -10.65, ye, -9, 9)
    for x, y in PINS:
        s += cyl(x, y, FLOOR-.2, PCB_BOT, 3.0) ^ box(-14.25, 20, -20, 20, -9, 9)
        s += cyl(x, y, PCB_BOT-.1, 1.5, 1.3) + cyl(x, y, 1.5, 2.2, 1.3, .8)
    s += cyl(-7.0, 12.5, FLOOR-.2, PCB_BOT, 1.5)                      # rest near the cut corner
    # HDMI board supports: rails under both long edges, end stops, ribs under the socket shell
    s += box(13.3, 14.6, -9.9, 18.5, FLOOR-.2, PCB_BOT)
    s += box(-14.1, -13.3, -9.0, ye-1.8, .2, PCB_BOT-.02)
    s += box(9, 12.7, -12.2, -10.43, FLOOR-.2, 2.1) + box(-10.95, -8.9, -11.75, -10.43, FLOOR-.2, 1.8)
    s += box(9, 12.5, 19.4, 19.8, FLOOR-.2, 2.1)
    for x in (-4, 0, 4):
        s += box(x-.4, x+.4, FI-.3, -12.5, FLOOR-.2, -1.25)
    for y in KEYS:
        s -= key(y, KEY_GAP)
    # HDMI openings, open towards the split line
    s -= hdmi(15/13.9, 5.3/4.45, .2, -24, -19)
    s -= box(-7.7, 7.7, -24, -19, HDMI_Z, SPLIT+1)
    s -= hdmi(1, 1, .2, 18, 22)
    s -= box(-7.3, 7.3, 18, 22, -1.4, SPLIT+1)
    # blind grooves: rigid hooks on -X, spring bars on +X
    s -= along_y([(-10.8, 1.23), (-11.45, .58), (-11.45, .1), (-10.8, -.55)], T_Y0-.15, T_Y1+.15)
    s -= along_y([(-9.3, 3.52), (-9.9, 2.92), (-9.9, 2.7), (-9.3, 2.1)], H_Y0-.15, H_Y1+.15)
    for y0, y1 in BARS:
        m = (y0+y1)/2
        s -= along_y([(14.3, 3.75), (15.0, 3.57), (15.0, 2.75), (14.3, 2.05)], m-3.2, m+3.2)
        # release hole: push the bar in with a pin
        s -= M.cylinder(3, .9, .9, 32).rotate((0, 90, 0)).translate((14, m, 3.15))
    s -= box(HX-.8, 17, 15.8, 18, SPLIT-.7, SPLIT+1)                  # pry notch
    s -= rod(.95, -24, -18) + rod(.6, 18, 22)                         # lock rod in / push-out hole
    return s


def lid():
    ye = PY+.4
    s = outline(0, SPLIT, TOP, 0, CH_TOP) - prism(-9.8, IX, FI, IY, .8, R_IN, SPLIT-1, ROOF)
    # shadow line along the seam
    s -= (outline(1, SPLIT-.1, SPLIT+.4) - outline(-.4, SPLIT-1, SPLIT+1)) - box(-20, -9, -19, ye, 0, 9)
    e = ROOF+.2
    # set-back side: skirt standing just above the board, gap for the GND wire joint
    s += box(LX, -9.8, -10.5, ye-.1, 2.3, 5) - box(-12, -9, 4.2, 7.3, 0, 4.2)
    # 45 deg eave over the exposed board strip
    s += (along_y([(LX+.1, 5.0), (LX+.1, 2.25), (-13.65, 2.25), (-13.65, 2.35)], -10.4, ye-.1)
          - box(LX, 0, 4.2, 7.3, 0, 4.2)
          - M.cylinder(50, CLR_R, CLR_R, 96).rotate((-90, 0, 0)).translate((PLUG_X, -25, PLUG_Z)))
    # front part of that side with a thick rigid hook
    s += box(LX, -9.6, FI+.1, -10.5, 1.95, 5)
    s += box(LX, -9.0, T_Y0, T_Y1, -.5, e)
    s += along_y([(LX+.2, 1.55), (LX, 1.35), (-11.35, .55), (-11.35, .25), (LX, -.4), (LX+.2, -.5)], T_Y0, T_Y1)
    # rigid rear hook on the same side
    s += box(-9.3, -7.8, H_Y0, H_Y1, 2.4, e) + box(-9.9, -9.1, H_Y0, H_Y1, 5, e)
    s += along_y([(-9.1, 3.65), (-9.3, 3.45), (-9.75, 3.0), (-9.75, 2.85), (-9.3, 2.4), (-9.1, 2.4)], H_Y0, H_Y1)
    # columns: hold the board down, carry the keys and the spring bars
    for (y0, y1), k in zip(COLS, KEYS[::-1]):
        s += box(11.3, SB_OUT, y0, y1, 2.2, e) + box(13.7, IX+.3, y0, y1, 5, e) + key(k)
        # crush ribs: take up the last play when the case is pressed shut
        for q in (-1, 1):
            s += M.hull_points([(x, k+q*w, z) for x, w in ((14.45, 1.3), (14.85, 1.3), (14.65, 1.56)) for z in (3.2, 4.45)])
    s -= rod(.95, -14, ROD_END) + rod(.6, 14, 18)
    for y0, y1 in BARS:
        m = (y0+y1)/2
        s += box(SB_OUT-SB_T, SB_OUT, y0-.1, y1+.1, 2.4, SB_TOP)
        s += along_y([(SB_OUT-.1, 3.80), (SB_OUT, 3.77), (SB_LIP, 3.48), (SB_LIP, 3.3),
                      (SB_OUT+.3, 2.4), (SB_OUT-.1, 2.4)], m-3, m+3)
        for q, y in ((1, y0), (-1, y1)):                              # rounded-off roots
            s += M.hull_points([(x, yy, z) for z in (2.4, SB_TOP) for x, yy in
                                ((SB_OUT-SB_T+.1, y-q*.1), (SB_OUT-SB_T+.1, y+q*.8), (SB_OUT-SB_T, y-q*.1))])
    # lips closing the gap between the lid and the HDMI shells
    s += box(-7.1, 7.1, 19.4, HY, 3.97, SPLIT+.1)
    s += box(-7.45, 7.45, FY, FI+.1, 4.15, SPLIT+.1)
    # gusseted ribs just above both HDMI shells: carry the cable's leverage into the end walls
    for x in (-5.5, -2.75, 0, 2.75, 5.5):
        for pts in ([(FI-.2, 4.15), (-14.9, 4.15), (FI-.2, 10.35)], [(19.7, 4.0), (16.0, 4.0), (19.7, 7.7)]):
            s += M.hull_points([(xx, y, z) for xx in (x-.4, x+.4) for y, z in pts])
    # XIAO cradle: ledges + side guides at the corners, rear stops, rear hook
    c = both(box(7.4, 10.1, -IY-.2, -17.9, X_TOP, e) + box(9.1, 10.1, -IY-.2, -17, X_BOT, e))
    c += both(box(7.1, 8.5, .3, 1.5, X_TOP, e) + box(BAR_X, 10.1, .3, 3.4, X_TOP, e) + box(9.1, 10.1, -.5, 3.4, X_BOT, e))
    # rear pillars: stop the board when a USB plug is pushed in
    board = slab(8.89+.08, 10.55+.08, 2.11, X_BOT-3, X_TOP).translate((0, -8.95, 0))
    c += both(box(BAR_X, 10.1, .6, 3.4, 3.7+UP, X_TOP+.1)) - board
    # horizontal spring bar between the pillars; its lip wedges the board against the ledges
    c += box(-BAR_X-.1, BAR_X+.1, 1.75, 1.75+BAR_T, 3.7+UP, 6.6+UP)
    c += both(M.hull_points([(x, y, z) for z in (3.7+UP, 6.6+UP) for x, y in
                             ((BAR_X+.1, 2.6), (BAR_X-.9, 2.6), (BAR_X+.1, 3.4))]))
    c += M.hull_points([(x, y, z+UP) for x in (-3, 3) for y, z in
                        ((1.85, 5.16), (1.75, 5.115), (1.15, 4.84), (1.15, 4.6), (1.75, 3.7), (1.85, 3.7))])
    s += place(c)
    cut = usb_hole(.2, -22, -19) + box(-6.3, 6.3, -18.2, 1.4, ROOF-.2, TOP-.6)  # LEDs glow through
    s -= place(cut)
    # BOOT push button: tongue cut into the roof, plunger below it (no RESET access)
    bx, by = CX-BTN_Y, CY-BTN_X
    s += boot_button(BB_GAP+.6) ^ box(-20, BB_ROOT+1, -20, 20, ROOF, TOP)   # full roof around it
    s -= (boot_button(BB_GAP) - boot_button(0)) ^ box(-20, BB_ROOT, -20, 20, ROOF-.05, TOP+1)
    s -= box(bx+2.2, BB_ROOT, by-BB_W, by+BB_W, ROOF-.05, TOP-BB_T)
    s += cyl(bx, by, BTN_TOP+BB_PLAY, TOP-.5, 1.3)
    s -= cyl(bx, by, TOP-.4, TOP+.01, 1.2, 1.9)                             # finger dimple
    return s


def mock_adapter():
    s = box(-14, 14, -10.25, 19.25, PCB_BOT, PCB_TOP) - box(-15, PX, PY, 20, 0, 3)
    for x in (-11, 11):
        for y in (13, -4):
            s -= cyl(x, y, 0, 3, 1.5)
    return (s + hdmi(15/13.9, 5.3/4.45, 0, -22.1, -10.7) + hdmi(1, 1, 0, 18.9, 31.6)
            + box(-7.1, 7.1, 18.1, 21.1, -1.175, 3.825))


def mock_xiao(t=1.2):
    """Outline and component heights from Seeed's board files."""
    s = slab(8.89, 10.55, 2.03, X_TOP-t, X_TOP).translate((0, -8.9, 0))
    s += usb_hole(0, -21.7, -12.2)
    s += box(-6.2, 6.2, -11.2, -1.4, X_TOP, X_TOP+2)                  # RF shield
    s += both(box(1.5, 6.7, -1.2, 1.5, X_TOP, X_TOP+1.25)             # buttons
              + cyl(BTN_X, BTN_Y, X_TOP, BTN_TOP, .8))
    s += box(-1.4, 1.4, -1.2, 1.5, X_TOP, X_TOP+1.1)                  # RGB LED
    s += both(box(5.1, 7.1, -19, -13.5, X_TOP, X_TOP+.6))             # LEDs, resistors
    s += both(box(6.8, 8.89, -17.5, -.4, X_TOP, X_TOP+.5))            # solder on the pads
    return place(s)


def write(parts, path):
    objs = items = ''
    for n, (name, s) in enumerate(parts, 1):
        k = s.to_mesh()
        v, t = np.asarray(k.vert_properties)[:, :3], np.asarray(k.tri_verts)
        with open(f'cec-turn-{name}.stl', 'wb') as f:
            f.write(b'\0'*80 + np.uint32(len(t)).tobytes())
            d = np.zeros(len(t), [('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
            d['v'] = v[t]
            f.write(d.tobytes())
        objs += (f'<object id="{n}" name="{name}" type="model"><mesh><vertices>'
                 + ''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>' % tuple(q) for q in v)
                 + '</vertices><triangles>'
                 + ''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(q) for q in t)
                 + '</triangles></mesh></object>')
        items += f'<item objectid="{n}" transform="1 0 0 0 1 0 0 0 1 {60+45*n} 128 0"/>'
    ns = 'http://schemas.openxmlformats.org/package/2006/'
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', f'<?xml version="1.0" encoding="UTF-8"?><Types xmlns="{ns}content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', f'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="{ns}relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', f'<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>{objs}</resources><build>{items}</build></model>')


if __name__ == '__main__':
    b, l = base(), lid()
    write([('base', b.translate((0, 0, -BOT))),
           ('lid', l.rotate((180, 0, 0)).translate((0, 0, TOP)))], 'cec-turn.3mf')
    for n, s in (('base', b), ('lid', l)):
        print(n, s.status(), 'bodies', len(s.decompose()), 'vol', round(s.volume()),
              [round(q, 2) for q in s.bounding_box()])
    a = mock_adapter()
    for n, p, q in (('base/lid', b, l), ('base/adapter', b, a), ('lid/adapter', l, a),
                    ('lid/xiao1.2', l, mock_xiao()), ('lid/xiao1.0', l, mock_xiao(1.0)),
                    ('base/xiao', b, mock_xiao()), ('adapter/xiao', a, mock_xiao())):
        i = p ^ q
        print(f'{n:13} overlap {i.volume():.3f} mm3', [round(c, 2) for c in i.bounding_box()] if i.volume() > 1e-3 else '')
    for x, y in PINS:
        v = (b ^ cyl(x, y, PCB_BOT, PCB_TOP, 1.5)).volume()
        assert v > 7, 'adapter pin missing'
    for dia in (9, 9.2, 9.5, 10, 11):
        plug = M.cylinder(45, dia/2, dia/2, 96).rotate((-90, 0, 0)).translate((PLUG_X, -24, PLUG_Z))
        print(f'long plug {dia} mm: lid gap {l.min_gap(plug, 9):.2f}, base gap {b.min_gap(plug, 9):.2f}, board overlap {(a ^ plug).volume():.1f} mm3')
    for n, yy in (('male', 20.2), ('female', FY+.7)):
        c = box(-6, 6, yy-.1, yy+.1, -5, 12)
        print('gap lid - HDMI', n, 'shell: %.2f mm' % ((l ^ c).bounding_box()[2]-(a ^ c).bounding_box()[5]))
    fil = rod(.875, FY, ROD_END-.2)
    print('lock rod: length %.0f mm, overlap base %.3f lid %.3f board %.3f xiao %.3f' % (ROD_END-.2-FY, *((fil ^ q).volume() for q in (b, l, a, mock_xiao()))))
    mid = l ^ box(SB_OUT-SB_T-.01, 15.5, -4, 8, 2.3, SB_TOP)
    print('with rod: bar pushed back', [(d, round((fil ^ mid.translate((-d, 0, 0))).volume(), 2)) for d in (.05, .1, .2)])
    print('with rod: lid lifted', [(d, round((fil ^ l.translate((0, 0, d))).volume(), 2)) for d in (.1, .2, .4)], 'rod against base', [(d, round((fil.translate((0, 0, d)) ^ b).volume(), 2)) for d in (.1, .2, .4)])
    # USB-C plug pushed in: force goes into the lid towards -X, above the seam
    for d in (.05, .1, .15, .2, .3):
        print('lid pushed', d, 'mm towards -X: contact %.2f mm3' % (b ^ l.translate((-d, 0, 0))).volume())
    for deg in (.5, 1, 2):
        q = l.translate((10.9, 0, -1.8)).rotate((0, -deg, 0)).translate((-10.9, 0, 1.8))
        print('lid tipping', deg, 'deg: latch contact %.2f mm3' % (b ^ q ^ box(12, 20, -8, 12, -5, 4.45)).volume())
    # lid lifted: each catch must collide with the base
    for n, R in (('rigid front', box(-20, -8, -19, -10.6, -5, 20)), ('rigid rear', box(-20, -7.5, 11.5, 18, -5, 20)),
                 ('bar', box(12.4, 20, BARS[0][0]+.9, BARS[0][1]-.9, -5, SB_TOP+.05))):
        print('catch', n, [round(((l ^ R).translate((0, 0, z)) ^ b).volume(), 2) for z in (0, .2, .4, .8)])
    for d in (.1, .2, .3, .5):
        print('slide +-', d, 'mm lengthwise: contact', [round((b ^ l.translate((0, q*d, 0))).volume(), 2) for q in (1, -1)])
    for d in (.1, .2, .4):
        print('slide +-', d, 'mm sideways: contact', [round((b ^ l.translate((q*d, 0, 0))).volume(), 2) for q in (1, -1)])
    # play of the HDMI board in the closed case, and what stops it
    for n, v in (('cable pull', (0, -1, 0)), ('cable push', (0, 1, 0)), ('up', (0, 0, 1)), ('down', (0, 0, -1)), ('left', (-1, 0, 0)), ('right', (1, 0, 0))):
        print('HDMI board', n, ' '.join('%.1f:%.1f' % (d, ((b+l) ^ a.translate(tuple(c*d for c in v))).volume()) for d in (.1, .2, .3, .5)))
    for n, deg in (('cable pushed up', -1.5), ('cable pushed down', 1.5)):
        h = a.translate((0, -4.5, -1.3)).rotate((deg, 0, 0)).translate((0, 4.5, 1.3))
        print(n, '1.5 deg: base %.1f, lid %.1f mm3' % ((h ^ b).volume(), (h ^ l).volume()))
    def beam(n, L, T, H, d):
        print('%s: free length %.1f, push-in deflection %.2f mm, strain %.1f %%, force %.0f N' % (n, L, d, 1200*d*T/L**2, 192*2500*H*T**3/12*d/L**3))
    tx, ty = CX-BTN_Y, CY-BTN_X
    print('lid bodies with button:', len(l.decompose()))
    tong = l ^ boot_button(.05) ^ box(-20, BB_ROOT, -20, 20, BTN_TOP, TOP+1)
    for tr in (.3, .35, .5, .7):         # tongue bending approximated as rotation about its root
        ang = np.degrees(np.arctan(tr/(BB_ROOT-tx)))
        q = tong.translate((-BB_ROOT, 0, -TOP)).rotate((0, -ang, 0)).translate((BB_ROOT, 0, TOP))
        x0 = mock_xiao()
        only = cyl(tx, ty, X_TOP, BTN_TOP+.01, .85)
        print('press %.2f mm: button %.3f, other XIAO parts %.3f mm3' % (tr, (q ^ x0 ^ only).volume(), (q ^ (x0-only)).volume()))
    Lb = BB_ROOT-tx
    print('BOOT tongue: strain %.1f %% at 0.7 mm, spring force %.1f N' % (150*BB_T*.7/Lb**2, 3*2500*2*BB_W*BB_T**3/12*.7/Lb**3))
    beam('XIAO bar', 2*BAR_X, BAR_T, 2.9, 1.6+.05-1.15)
    for y0, y1 in BARS:
        beam('case bar', y1-y0, SB_T, SB_TOP-2.4, SB_LIP-14.4)
    # assembly: rigid hooks in, then swing the +X side down (bar lips flex, so left out)
    lips = sum((box(SB_OUT+.01, 15, (y0+y1)/2-3.1, (y0+y1)/2+3.1, 2.3, 4.2) for y0, y1 in BARS), M())
    rest = l - lips
    p = np.array((-10.9, 0, 1.8))
    for deg in (15, 12, 9, 6, 4, 2, 1, 0):
        q = rest.translate(tuple(-p)).rotate((0, -deg, 0)).translate(tuple(p))
        best = (9e9,)
        for dx, dz in sorted(((x, z) for x in np.arange(-.2, 1.51, .1) for z in np.arange(0, 1.01, .1)), key=lambda c: abs(c[0])+c[1]):
            v = (q.translate((dx, 0, dz)) ^ (b + a)).volume()
            best = min(best, (v, dx, dz))
            if v < .005:
                break
        print('swing', deg, 'deg: overlap %.3f at dx %.1f dz %.1f' % best)
