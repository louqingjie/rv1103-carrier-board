# E_pcb experiments (routing feasibility evidence; NOT final deliverables)

Final benchmark: E netlist SHA f1c95ff4… (295/139/45TP), 34×54 target, 6-layer fallback approved.

- 34x54_6L_v1: 6-layer formal stackup, v1 placement (gap 0.18, target tw=2), In1 GND plane, Freerouting 1 pass.
  Result: 420 tracks/52 vias, 12/139 nets, 495 unconnected, DRC 179 errors (179 errors before GND/power pours).
- 34x54_v1/v2: 4-layer v1/v2 placements + In1 GND plane; 496/491 unconnected.
- 34x52_balanced: 4L, 517 unconnected.
- 34x52_target2/target5: 4L, 506/508 unconnected.
- 34x52 original (E_pcb root, 4L): 399 unconnected; + In1/F/B GND pours: 340 unconnected (GND solved). 
These are process evidence, not fabricable.

## 40x60 6L floorplan (final auto attempt, 2026-12-21)
- 40x60, 6L formal stackup, true floorplan with 28 fixed anchors + fanout rings, gap 0.4mm, all 295 placed, baseline DRC 0 error / 479 warning / connectivity 588 (DRC 499 cap).
- Freerouting 1 pass: 533 tracks / 81 vias / 1537.55 mm; only 12/139 nets routed; 461 unconnected (starting 588); routed DRC 261 errors (clearance 169, hole_clearance 81, annular 8, edge 3) + 479 warning.
- >100 unconnected, so per Lead instruction stopped automatic iteration; handoff to human layout.
- Files: experiments/40x60_6L_floorplan/.
