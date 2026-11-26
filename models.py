from dataclasses import dataclass
from cadquery import func as cf


@dataclass
class CellSpec:
    r_cell: float
    h_cell: float


def make_cell(spec: CellSpec):
    return cf.cylinder(d=2 * spec.r_cell, h=spec.h_cell)


def tray(
    spec: CellSpec,
    n: int = 3,
    clearance: float = 0.3,
    wall: float = 4.0,
    thickness: float = 6.0,
    depth: float = 3.0,
    mount_hole_d: float = 0.0,
    mount_inset: float = 4.0,
):
    pocket_r = spec.r_cell + clearance
    pitch = 2 * pocket_r + wall
    length = n * pitch + wall
    width = 2 * pocket_r + 2 * wall

    plate = cf.box(length, width, thickness)
    pocket = cf.cylinder(d=2 * pocket_r, h=depth + 1).moved(z=thickness - depth)

    for i in range(n):
        plate = plate - pocket.moved(x=(i - (n - 1) / 2) * pitch)

    if mount_hole_d > 0:
        # Place mounting holes on left and right ends along y = 0
        x_hole = length / 2 - mount_inset
        hole = cf.cylinder(d=mount_hole_d, h=thickness + 2)
        plate = plate - hole.moved(x=-x_hole) - hole.moved(x=x_hole)

    return plate


cells = {
    "18650": CellSpec(9.0, 65.0),
    "21700": CellSpec(10.5, 70.0),
    "4680": CellSpec(23.0, 80.0),
}

if __name__ == "__main__":
    # 1. Baseline check (matches expected volumes: 9013.8, 11052.2, 35690.2 mm^3)
    for name, spec in cells.items():
        t_base = tray(spec)
        assert t_base.isValid()
        print("BASE", name, t_base.isValid(), round(t_base.Volume(), 1))

    # 2. Upgraded variant with two 3.2 mm mounting holes mirrored left & right
    for name, spec in cells.items():
        t = tray(spec, mount_hole_d=3.2, mount_inset=3.5)
        assert t.isValid()
        assert t.Volume() > 0
        print("HOLE", name, t.isValid(), round(t.Volume(), 1))
        t.exportStl(f"tray_{name}.stl")