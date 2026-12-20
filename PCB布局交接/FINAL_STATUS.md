# 布局交接包最终状态（Lead 签核）

- 本包由 pcb-tooling 生成，作为 **人工版图交接**；**没有任何 0 unconnected / 0 DRC error 的可投板版本**，不得直接投板。
- E 电气设计已提交到本仓库（`7224c9e`）：295 位号/139 网络/45 TP、E 网表 `f1c95ff4…`、E BOM `d6fe7276…`（92 行/295 位号/Qty 296，133 项校验通过，TP MPN/Value 已同步 small）。
- 最终自动尝试记录：
  - 34×54/6L v1：基线 DRC 0，6L 1 pass 495 未连接/12 网/179 DRC error。
  - 40×60/6L 真 floorplan：295 件全放、基线 DRC 0；6L 1 pass 461 未连接/12 网/261 DRC error。
  - Freerouting 2.6 无法收敛；自动路径已停止，不再放大/自动迭代。
- 当前最佳基线：40×60/6L（`best_board/40x60_6L_floorplan/`）与 34×54/6L（`best_board/34x54_6L_v1/`）；均仅基线 DRC 0，routed 版本不可投板。
- 人工版图需在 34×54/6L 或经用户授权更大面积/HDI 下完成；30×50、34×54、6 层、40×60 偏差均需用户确认。
- 交接包 `MANIFEST.sha256` 对应包内原始文件；本 `FINAL_STATUS.md` 为 Lead 追加，不在 MANIFEST 中。
