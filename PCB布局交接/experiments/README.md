# E_pcb experiments (routing feasibility evidence; NOT final deliverables)

Final benchmark: E netlist SHA f1c95ff4… (295/139/45TP), 34×54 target, 6-layer fallback approved.

- 34x54_6L_v1: 6-layer formal stackup, v1 placement (gap 0.18, target tw=2), In1 GND plane, Freerouting 1 pass.
  Result: 420 tracks/52 vias, 12/139 nets, 495 unconnected, DRC 179 errors (179 errors before GND/power pours).
- 34x54_v1/v2: 4-layer v1/v2 placements + In1 GND plane; 496/491 unconnected.
- 34x52_balanced: 4L, 517 unconnected.
- 34x52_target2/target5: 4L, 506/508 unconnected.
- 34x52 original (E_pcb root, 4L): 399 unconnected; + In1/F/B GND pours: 340 unconnected (GND solved). 
These are process evidence, not fabricable.
