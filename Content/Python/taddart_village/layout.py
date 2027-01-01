"""Village blockout as plain data, in Unreal units (cm). +X climbs the slope, Z is up.

No Unreal import here: build.py turns this data into actors.
"""
import random
from collections import namedtuple

Box = namedtuple("Box", "name center size material folder")
Peak = namedtuple("Peak", "name base diameter height")

SEED = 1907
LEVELS = 5            # inhabited terraces above the valley floor
DEPTH = 2200          # terrace depth along X
RISE = 240            # height between terraces
HALF_WIDTH = 4600
STREET_HALF = 250     # central street, kept clear
STEP_RISE, STEP_RUN = 20, 35
WALL = 60             # rammed-earth wall thickness
DOOR_W, DOOR_H = 110, 220
PISE = ("PiseOchre", "PiseRed", "PisePale")


def _box(name, x0, x1, y0, y1, z0, z1, material, folder):
    return Box(name, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
               (x1 - x0, y1 - y0, z1 - z0), material, folder)


def _wall(name, axis, fixed, span, z0, height, openings, material, folder, thick=WALL):
    """Wall along `axis`, split into boxes around (start, end, bottom, top) openings."""
    out = []

    def piece(a, b, lo, hi):
        if b - a > 0 and hi - lo > 0:
            label = f"{name}_{len(out)}"
            if axis == "x":
                out.append(_box(label, a, b, fixed, fixed + thick, z0 + lo, z0 + hi, material, folder))
            else:
                out.append(_box(label, fixed, fixed + thick, a, b, z0 + lo, z0 + hi, material, folder))

    cursor = span[0]
    for a, b, lo, hi in sorted(openings):
        piece(cursor, a, 0, height)
        piece(a, b, 0, lo)
        piece(a, b, hi, height)
        cursor = b
    piece(cursor, span[1], 0, height)
    return out


def _house(name, x, y, depth, width, z, storeys, material):
    """Flat-roofed house; the door faces down the slope (-X)."""
    f = f"Village/{name}"
    x1, y1, h = x + depth, y + width, 300 * storeys
    mid = y + width / 2
    door = (mid - DOOR_W / 2, mid + DOOR_W / 2, 0, DOOR_H)
    upper = []
    if storeys > 1:
        upper = [(y + width * k - 30, y + width * k + 30, 400, 490) for k in (0.22, 0.78)]
    side = [(x + depth / 2 - 25, x + depth / 2 + 25, 160, 220)]
    out = _wall(f"{name}_Front", "y", x, (y, y1), z, h, [door] + upper, material, f)
    out += _wall(f"{name}_Back", "y", x1 - WALL, (y, y1), z, h, [], material, f)
    out += _wall(f"{name}_Left", "x", y, (x + WALL, x1 - WALL), z, h, side, material, f)
    out += _wall(f"{name}_Right", "x", y1 - WALL, (x + WALL, x1 - WALL), z, h, [], material, f)
    out.append(_box(f"{name}_Lintel", x - 6, x + WALL + 6, door[0] - 25, door[1] + 25,
                    z + DOOR_H, z + DOOR_H + 18, "Wood", f))
    top = z + h
    out.append(_box(f"{name}_Roof", x, x1, y, y1, top, top + 30, material, f))
    for n, (a, b, c, d) in enumerate(((x, x1, y, y + 30), (x, x1, y1 - 30, y1),
                                      (x, x + 30, y + 30, y1 - 30), (x1 - 30, x1, y + 30, y1 - 30))):
        out.append(_box(f"{name}_Parapet_{n}", a, b, c, d, top + 30, top + 90, material, f))
    for n in range(int(width // 130)):
        by = y + 70 + n * 130
        out.append(_box(f"{name}_Beam_{n}", x - 35, x, by, by + 16, top - 24, top - 8, "Wood", f))
    return out


def _kasbah(x, y, size, z):
    """Fortified courtyard with four corner towers, the goal of the climb."""
    f, out, m = "Village/Kasbah", [], "PiseRed"
    gate = (y + size / 2 - 90, y + size / 2 + 90, 0, 300)
    out += _wall("Kasbah_Front", "y", x, (y, y + size), z, 600, [gate], m, f, 90)
    out += _wall("Kasbah_Back", "y", x + size - 90, (y, y + size), z, 600, [], m, f, 90)
    out += _wall("Kasbah_Left", "x", y, (x + 90, x + size - 90), z, 600, [], m, f, 90)
    out += _wall("Kasbah_Right", "x", y + size - 90, (x + 90, x + size - 90), z, 600, [], m, f, 90)
    out.append(_box("Kasbah_Lintel", x - 8, x + 98, gate[0] - 40, gate[1] + 40, z + 300, z + 330, "Wood", f))
    t = 380
    for n, (tx, ty) in enumerate(((x - 60, y - 60), (x - 60, y + size + 60 - t),
                                  (x + size + 60 - t, y - 60), (x + size + 60 - t, y + size + 60 - t))):
        # Three shrinking stages suggest the batter of real rammed-earth towers.
        for s, (inset, lo, hi) in enumerate(((0, 0, 450), (18, 450, 850), (36, 850, 1150))):
            out.append(_box(f"Kasbah_Tower{n}_{s}", tx + inset, tx + t - inset, ty + inset, ty + t - inset,
                            z + lo, z + hi, m, f))
        for c, (cx, cy) in enumerate(((36, 36), (t - 106, 36), (36, t - 106), (t - 106, t - 106))):
            out.append(_box(f"Kasbah_Tower{n}_Merlon{c}", tx + cx, tx + cx + 70, ty + cy, ty + cy + 70,
                            z + 1150, z + 1230, m, f))
    return out


def player_start():
    return (-1700, 0, 110)


def route():
    """Centre line from the player start to the kasbah courtyard: (x, y)."""
    return [(x, 0) for x in range(-1700, (LEVELS - 1) * DEPTH + 1400, 10)]


def boxes():
    rng = random.Random(SEED)
    out = [_box("Valley", -40000, 40000, -40000, 40000, -100, 0, "Ground", "Terrain")]
    for k in range(1, LEVELS + 1):
        x0, z = (k - 1) * DEPTH, k * RISE
        x1 = x0 + DEPTH + (1600 if k == LEVELS else 0)
        out.append(_box(f"Terrace{k}_Stone", x0, x1, -HALF_WIDTH, HALF_WIDTH, 0, z - 10, "Stone", "Terrain"))
        out.append(_box(f"Terrace{k}_Earth", x0, x1, -HALF_WIDTH, HALF_WIDTH, z - 10, z, "Ground", "Terrain"))
        steps = RISE // STEP_RISE
        for s in range(steps - 1):      # the terrace edge is the last step
            sx = x0 - (steps - 1 - s) * STEP_RUN
            out.append(_box(f"Stair{k}_{s}", sx, x0, -STREET_HALF + 30, STREET_HALF - 30,
                            z - RISE + s * STEP_RISE, z - RISE + (s + 1) * STEP_RISE, "Stone", "Terrain/Stairs"))
        if k == LEVELS:
            continue
        for side in (-1, 1):
            edge, n = STREET_HALF + 120, 0
            while True:
                width = rng.randrange(680, 1000, 20)
                if edge + width > HALF_WIDTH - 150:
                    break
                y = edge if side > 0 else -edge - width
                out += _house(f"House{k}{'R' if side > 0 else 'L'}{n}", x0 + 480 + rng.randrange(0, 160, 20), y,
                              rng.randrange(620, 900, 20), width, z, 2 if rng.random() < 0.35 else 1, rng.choice(PISE))
                edge += width + rng.choice((0, 180, 220))
                n += 1
    out += _kasbah((LEVELS - 1) * DEPTH + 900, -900, 1800, LEVELS * RISE)
    # Irrigated plots either side of the arrival path.
    for side in (-1, 1):
        for i in range(3):
            for j in range(4):
                y0 = 500 + j * 950
                ya, yb = (y0, y0 + 850) if side > 0 else (-y0 - 850, -y0)
                px = -2900 + i * 800
                out.append(_box(f"Plot_{'R' if side > 0 else 'L'}{i}{j}", px, px + 700, ya, yb, 0, 12, "Crops", "Fields"))
    return out


def peaks():
    return [Peak("Peak0", (38000, -9000, -200), 42000, 17000), Peak("Peak1", (36000, 16000, -200), 36000, 13500),
            Peak("Peak2", (22000, -32000, -200), 34000, 11500), Peak("Peak3", (14000, 34000, -200), 32000, 10500),
            Peak("Peak4", (-12000, -35000, -200), 30000, 7000), Peak("Peak5", (-16000, 35000, -200), 30000, 7500)]
