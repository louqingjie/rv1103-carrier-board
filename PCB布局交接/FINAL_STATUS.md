# 布局交接包最终状态（Lead 签核）

- 本包由 pcb-tooling 生成，作为 **人工版图交接**；**没有任何 0 unconnected / 0 DRC error 的可投板版本**，不得直接投板。
- E 电气设计已提交到本仓库（`7224c9e`）：295 位号/139 网络/45 TP、E 网表 `f1c95ff4…`、E BOM `d6fe7276…`（92 行/295 位号/Qty 296，133 项校验通过，TP MPN/Value 已同步 small）。
- `E_BOM/README.txt` 中“BOM/MPN/TP Value 可能待同步”为打包时保守注记；实际包内 E_BOM 与最终 E BOM 同 SHA，已完成同步。
- 最终尺寸/叠层：**34×54mm、6 层**（F/In1 GND/In2 电源+地/In3/In4 信号/B）；相对 30×50 与“推荐 4 层”均为书面偏差，需用户确认；不得再放大。
- 当前最佳基线 6L v1：基线 DRC 0 error；6L 自动 1 pass 后 **495 未连接、179 DRC error**；真 floorplan 的接口/THT/fanout 约束在 34×54 下冲突。需人工版图工程师在 34×54/6L 内完成，或由用户授权放宽面积/HDI/更高层数。
- 交接包 `MANIFEST.sha256` 对应包内原始文件；本 `FINAL_STATUS.md` 为 Lead 追加，不在 MANIFEST 中。
