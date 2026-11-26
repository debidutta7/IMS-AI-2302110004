import math
from cadquery import func as cf
from ocp_vscode import show  # optional: remove if not using ocp_vscode


def clutch_brick(length, width, height, stud_d, stud_h, spacing, cols=4, rows=2):
    part = cf.box(length, width, height)
    stud = cf.cylinder(d=stud_d, h=stud_h)

    x_offsets = [(i - (cols - 1) / 2) * spacing for i in range(cols)]
    y_offsets = [(j - (rows - 1) / 2) * spacing for j in range(rows)]

    for x in x_offsets:
        for y in y_offsets:
            part = part + stud.moved(x=x, y=y, z=height)

    return part


L, W, H = 31.6, 15.8, 9.6
stud_d, stud_h, spacing = 4.8, 1.7, 8.0
cols, rows = 4, 2

brick = clutch_brick(L, W, H, stud_d, stud_h, spacing, cols=cols, rows=rows)

num_studs = cols * rows
stud_vol = math.pi * (stud_d / 2) ** 2 * stud_h
expected = L * W * H + num_studs * stud_vol

assert brick.isValid()
assert abs(brick.Volume() - expected) < 0.5

print("Valid:", brick.isValid(), "| Volume:", round(brick.Volume(), 2))
brick.exportStl("brick_2x4.stl")
show(brick)