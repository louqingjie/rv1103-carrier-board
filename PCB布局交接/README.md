# layout_handoff — 34×54 / 40×60 6L E 方案人工版图交接包

Status: **NO 0-unconnected / 0-DRC-error fab-ready board.** The final automatic
40x60/6L attempt (Lead-approved one-time try) still had 461 unconnected and
261 DRC errors; automatic path stopped per Lead. Do not fabricate; do not
commit; do not modify the E netlist or real project. See
reports/LAYOUT_HANDOFF.md and reports/06_34x54_6L_floorplan_status.md.

Final benchmark: E netlist SHA f1c95ff45d2aef45bc828381986f4127761003b2be2c5ccea54941976757c729
(295 parts / 139 nets / 45 TP / ERC 0/0; C81=1uF/25V 0603; R93=4.7k 0402).

Contents:
- E_netlist/  final E netlist (+ README with SHA)
- E_BOM/      E BOM snapshot (+ note BOM/MPN text sync may be pending)
- E_support/  keep/remove/exclude, 0402_map (137), keep_0603_caps, compact/trim
              footprints, e_overrides, README
- best_board/40x60_6L_floorplan/  final auto-attempt baseline (6L, 40x60, 28
              anchors, baseline DRC 0 error, 588 unconnected) + routed version
              (461 unconnected, 261 DRC errors) + DSN/SES/placement/DRC/logs
- best_board/34x54_6L_v1/   prior 34x54 baseline (0 error/588 unconnected) +
              1-pass routed (495 unconnected, 179 errors)
- best_board/comparison_34x52_4L/  historical 34x52 4L (399 unconnected)
- reports/    LAYOUT_HANDOFF.md, 06_34x54_6L_floorplan_status.md,
              05_34x52_E_final.md (historic), 04b..., e_report.json
- experiments/ all routing/floorplan evidence (40x60, 34x54, 34x52)
- MANIFEST.sha256  checksums
Layers: 6L F/In1 GND/In2 power+GND+signal/In3 signal/In4 signal/B, 1.6 mm,
outer 1oz / inner 0.5oz. Human layout may use 34x54/6L or an explicitly
authorized larger area/HDI.
