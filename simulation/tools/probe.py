# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Report the authored STL frames without changing or repairing the meshes."""

from __future__ import annotations

import argparse
from pathlib import Path

import trimesh


def probe(path: Path) -> dict[str, object]:
    """Load one STL with ordinary vertex processing and return its readings."""

    mesh = trimesh.load_mesh(path, process=True)
    return {
        "name": path.name,
        "minimum": mesh.bounds[0],
        "maximum": mesh.bounds[1],
        "volume": float(mesh.volume),
        "watertight": bool(mesh.is_watertight),
        "bodies": len(mesh.split(only_watertight=False)),
    }


def vector(values: object) -> str:
    return "(" + ", ".join(f"{value:.3f}" for value in values) + ")"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "directory",
        nargs="?",
        type=Path,
        default=Path(__file__).parents[2] / "CAD Files",
    )
    args = parser.parse_args()

    print("| STL | minimum mm | maximum mm | volume mm³ | watertight | bodies |")
    print("| --- | --- | --- | ---: | :---: | ---: |")
    for path in sorted(args.directory.glob("*.stl")):
        reading = probe(path)
        print(
            f"| {reading['name']} | {vector(reading['minimum'])} | "
            f"{vector(reading['maximum'])} | {reading['volume']:.3f} | "
            f"{'yes' if reading['watertight'] else 'no'} | {reading['bodies']} |"
        )


if __name__ == "__main__":
    main()
