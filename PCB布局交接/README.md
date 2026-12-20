# layout_handoff — 34×54 / 6L E 方案人工版图交接包

Status: **NO 0-unconnected / 0-DRC-error fab-ready board**. Lead selected B
(human layout). Do not fabricate; do not commit; do not modify the E netlist or
the real project without Lead/review. See reports/LAYOUT_HANDOFF.md and
reports/06_34x54_6L_floorplan_status.md for full evidence and constraints.

Contents:
- E_netlist/  final E netlist SHA f1c95ff4… (+ README)
- E_BOM/      E BOM snapshot (+ note that BOM text sync may be pending)
- E_support/  keep/remove/exclude lists, 0402_map (137), keep_0603_caps,
              3 compact/trim .kicad_mod, e_overrides, README
- best_board/34x54_6L_v1/  6L, 34x54, In1 GND plane, baseline DRC 0 error
              (588 unconnected) + 1-pass routed version (495 unconnected,
              179 DRC errors; not fab-ready)
- best_board/comparison_34x52_4L/  previous 34x52 4L 399-unconnected version
- reports/    LAYOUT_HANDOFF.md, 06_34x54_6L_floorplan_status.md,
              05_34x52_E_final.md (historic), 04b_pcb_30x50_final.md (historic)
- experiments/ all E_pcb routing/floorplan experiments (25 MB)
- MANIFEST.sha256  checksums
Final geometry: 34×54 mm, 6 layers F/In1 GND/In2 power+GND+signal/In3 signal/
In4 signal/B, 1.6 mm, outer 1oz / inner 0.5oz.
