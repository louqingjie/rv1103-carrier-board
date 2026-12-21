#!/usr/bin/env python3
"""Build the Luckfox Pico Mini + 2x11 pin headers + 2x1x11 female sockets STEP.

Models:
  * Pico + male headers: archived Luckfox_Pico_Mini_2x11_PinHeader.step
  * Female sockets: KiCad PinSocket_1x11_P2.54mm_Vertical.step
The model origin is the J1 socket centre on the carrier top (z=0).
Stack matches the archived 30x60 design: socket top 8.51mm, header plastic
8.51..11.05mm, Pico board 11.05..12.05mm, short pin tips 14.05mm.
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

import pcbnew

HERE = Path(__file__).resolve().parent
PICO_HEADER_STEP = HERE / "Luckfox_Pico_Mini_2x11_PinHeader.step"
SOCKET_STEP = Path(
    "/usr/share/kicad/3dmodels/Connector_PinSocket_2.54mm.3dshapes/"
    "PinSocket_1x11_P2.54mm_Vertical.step"
)
OUT_NO_BOARD = HERE / "Luckfox_Pico_Mini_2x11_PinHeader_Socket_Assembly.step"
OUT_REF_BOARD = HERE / "Luckfox_Pico_Mini_2x11_PinHeader_Socket_30x60_Ref.step"
SHIFT = 1.6  # KiCad STEP exporter's board-thickness lift when --no-board-body


def make_board(with_reference_slab: bool) -> pcbnew.BOARD:
    board = pcbnew.BOARD()
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference("REF**")
    fp.Reference().SetVisible(False)
    fp.SetPosition(pcbnew.VECTOR2I(0, 0))

    # The archived Pico+headers STEP origin is J1 socket centre.
    models = [
        (PICO_HEADER_STEP, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)),
        (SOCKET_STEP, (-8.89, 12.70, 0.0), (0.0, 0.0, 0.0)),
        (SOCKET_STEP, (8.89, 12.70, 0.0), (0.0, 0.0, 0.0)),
    ]
    for filename, (x, y, z), (_rx, _ry, _rz) in models:
        model = pcbnew.FP_3DMODEL()
        model.m_Filename = str(filename)
        model.m_Offset = pcbnew.VECTOR3D(x, y, z - (0.0 if with_reference_slab else SHIFT))
        model.m_Rotation = pcbnew.VECTOR3D(_rx, _ry, _rz)
        model.m_Scale = pcbnew.VECTOR3D(1, 1, 1)
        fp.Add3DModel(model)
    board.Add(fp)

    # Reference 30x60 carrier slab, 1.6mm thick, top at z=0.
    outline = pcbnew.PCB_SHAPE(board)
    outline.SetShape(pcbnew.SHAPE_T_RECT)
    outline.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(-15), pcbnew.FromMM(-30)))
    outline.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(15), pcbnew.FromMM(30)))
    outline.SetLayer(pcbnew.Edge_Cuts)
    board.Add(outline)
    return board


def export(board: pcbnew.BOARD, out: Path, no_board_body: bool) -> None:
    with tempfile.TemporaryDirectory(prefix="pico_socket_") as tmp:
        helper = Path(tmp) / "Pico_Socket_Helper.kicad_pcb"
        pcbnew.SaveBoard(str(helper), board)
        cmd = ["kicad-cli", "pcb", "export", "step", "--force", "-o", str(out)]
        if no_board_body:
            cmd.insert(4, "--no-board-body")
        cmd.append(str(helper))
        subprocess.run(cmd, check=True)


def main() -> None:
    for path in (PICO_HEADER_STEP, SOCKET_STEP):
        if not path.exists():
            raise FileNotFoundError(path)
    export(make_board(False), OUT_NO_BOARD, True)
    export(make_board(True), OUT_REF_BOARD, False)
    for p in (OUT_NO_BOARD, OUT_REF_BOARD):
        print(f"Wrote {p} ({p.stat().st_size/1_000_000:.1f} MB)")


if __name__ == "__main__":
    main()
