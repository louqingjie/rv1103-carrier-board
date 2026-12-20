# 34×54 6L floorplan attempt notes

- Full fixed anchors (16 interface/IMU + 9 power/UART/LED = 25) at gap 0.18:
  - with fanout rings (U8/U9 0.7, U7 0.4, connectors/PADs 0.3): best maxside/tw0 = 232/294 placed (38 unplaced);
  - connectors/PADs rings 0: 270/294 placed (0 unplaced with zero rings for power anchors? measured: full 25 with all rings 0 => all fit);
  - fixing U16/U17/F1/U19 as well with zero rings => 5 unplaced; U16/U17 only => 1 unplaced.
- 21 fixed anchors (core + U1/Q1/U2/U3/U6, rings only U8/U9/U7, connectors/PADs/power rings 0) fits all 294+J1 at gap 0.18 (front 167/back 128), baseline DRC 10 errors:
  * U8 BMI pad vs PAD2 PTH (through-hole shadow)
  * U7 pads vs RV1 PTH
  * J4–J7 courtyards overlap (4× 8.7 mm wide rot90 headers don't fit in 34 mm row)
  * J4 PTH pad outside board edge
- Rotating J4–J7 to rot0 resolves overlap but their THT shadows conflict with SW1/J8/SW3 fixed positions; resolving needs a full manual floorplan (and may force moving J9/RV1 etc.).
- Valid 34×54 6L v1 (no true fixed floorplan) baseline DRC 0; 6L 1 pass 495 unconnected (see 34x54_6L_v1).
