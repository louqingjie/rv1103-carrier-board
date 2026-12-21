#!/usr/bin/env python3
"""Build the Pico Mini + 2x11 pin-header 3D assembly STEP used by J1.

Source geometry
---------------
* Pico: official `开工资料/01_Luckfox_Pico_Mini/Luckfox_Pico_Mini.step`
  (origin at the Pico board top; measured board body z = -1.0 .. 0.0 mm).
* Pin headers: KiCad's standard `PinHeader_1x11_P2.54mm_Vertical.step`
  (plastic z = 0 .. 2.54 mm, short pins 3 mm, long pins 6 mm).

Assembly stack (measured, carrier top = 0)
------------------------------------------
* J1 PinSocket (PPTC111LFBN-RC) top: 8.51 mm.
* Header plastic: 8.51 .. 11.05 mm, resting on the socket top.
* Headers are rotated 180 deg so the SHORT pin side faces the Pico;
  the LONG pins go down into the J1 female sockets.
* Pico board body: 11.05 .. 12.05 mm (1.0 mm board thickness).
* Short-pin tips end at 14.05 mm, i.e. 2.0 mm above the Pico board top.

KiCad's STEP exporter lifts 3D models by the board thickness of the helper
board (1.6 mm here).  The helper board is only a container for the three
models; `--no-board-body` keeps its PCB out of the result, and SHIFT below
removes that lift so the exported model Z values can be used directly as
KiCad 3D-model Z values above the carrier board top.

This is a 3D assembly reference only.  The official Luckfox package contains
STEP / DWG / schematic PDF / pinout, not a Pico KiCad PCB source; this script
also does not create one.  It writes no BOM/netlist data.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

import pcbnew

PROJECT_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = PROJECT_DIR.parent.parent
PICO_STEP = (
    REPO_ROOT / "开工资料" / "01_Luckfox_Pico_Mini" / "Luckfox_Pico_Mini.step"
)
MODEL_ROOT = Path(
    os.environ.get("KICAD10_3DMODEL_DIR", "/usr/share/kicad/3dmodels")
)
HEADER_STEP = (
    MODEL_ROOT
    / "Connector_PinHeader_2.54mm.3dshapes"
    / "PinHeader_1x11_P2.54mm_Vertical.step"
)
OUTPUT = PROJECT_DIR / "3d" / "Luckfox_Pico_Mini_2x11_PinHeader.step"

# In the carrier's J1-local frame (Type-C end toward the long board edge).
SHIFT = 1.60        # KiCad helper-board STEP lift
SOCKET_TOP = 8.51   # PPTC111LFBN-RC
HEADER_PLASTIC = 2.54
PICO_BOARD_THICK = 1.00

PICO_Z = SOCKET_TOP + HEADER_PLASTIC + PICO_BOARD_THICK  # 12.05
HEADER_Z = SOCKET_TOP + HEADER_PLASTIC                    # 11.05


def build_assembly() -> Path:
    for path in (PICO_STEP, HEADER_STEP):
        if not path.exists():
            raise FileNotFoundError(path)

    board = pcbnew.BOARD()
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference("REF**")
    fp.Reference().SetVisible(False)
    fp.SetPosition(pcbnew.VECTOR2I(0, 0))

    placements = (
        # Pico model: origin is at the board top.  Offsets are chosen from the
        # measured hole centres in the official STEP (rows at local x 1.5992 /
        # 19.3792 mm = +/-8.89 mm about the J1 centre; columns at local y
        # -1.3925 .. -26.7925 mm = 2.54 mm pitch) so the 22 header pins pass
        # through the 22 Pico holes exactly.  The Pico board right edge then
        # lands within 0.003 mm of the carrier's right long edge.
        (PICO_STEP, (-10.4892, 14.0925, PICO_Z - SHIFT), (0, 0, 0)),
        # Two 1x11 strips, 17.78 mm apart.  Rotating 180 deg about Y flips Z:
        # the short pin side points up toward the Pico, long pins point down.
        (HEADER_STEP, (-8.89, 12.70, HEADER_Z - SHIFT), (0, 180, 0)),
        (HEADER_STEP, (8.89, 12.70, HEADER_Z - SHIFT), (0, 180, 0)),
    )
    for filename, offset, rotation in placements:
        model = pcbnew.FP_3DMODEL()
        model.m_Filename = str(filename)
        model.m_Offset = pcbnew.VECTOR3D(*offset)
        model.m_Rotation = pcbnew.VECTOR3D(*rotation)
        model.m_Scale = pcbnew.VECTOR3D(1, 1, 1)
        fp.Add3DModel(model)
    board.Add(fp)

    # Helper outline; excluded with --no-board-body.
    outline = pcbnew.PCB_SHAPE(board)
    outline.SetShape(pcbnew.SHAPE_T_RECT)
    outline.SetStart(pcbnew.VECTOR2I(0, 0))
    outline.SetEnd(pcbnew.VECTOR2I(1_000_000, 1_000_000))
    outline.SetLayer(pcbnew.Edge_Cuts)
    board.Add(outline)

    with tempfile.TemporaryDirectory(prefix="pico_asm_") as tmp:
        helper = Path(tmp) / "Pico_Assembly_Helper.kicad_pcb"
        pcbnew.SaveBoard(str(helper), board)
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "export",
                "step",
                "--no-board-body",
                "--force",
                "-o",
                str(OUTPUT),
                str(helper),
            ],
            check=True,
        )

    return OUTPUT


if __name__ == "__main__":
    out = build_assembly()
    print(f"Wrote {out} ({out.stat().st_size / 1_000_000:.1f} MB)")
    print(
        "Stack: Pico body "
        f"{SOCKET_TOP + HEADER_PLASTIC:.2f} .. {PICO_Z:.2f} mm, "
        f"header plastic {SOCKET_TOP:.2f} .. {HEADER_Z:.2f} mm; "
        "short pins up, long pins down."
    )
