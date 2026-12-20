# E_support — E 方案原理图/BOM/库支持文件（最终交接）

- 更新：2026-12-21
- **最终 E 网表**：`/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板_E/飞镖视觉载板.net`
  SHA-256 **`f1c95ff45d2aef45bc828381986f4127761003b2be2c5ccea54941976757c729`**
  （295 位号 / 139 网络 / 45 TP / ERC 0/0；C81=1µF/25V 0603；R93=4.7k 0402；
  描述字段已按 review-e 同步）。
- 0402/清单的改前基线（仅用于生成差异清单）：
  `/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板_fix2/飞镖视觉载板.net`
  SHA-256 `f3dc074932eccc14b1467f8d2426bde607093665d010bd346ca7132e1082cd5b`
  （327 件、B-1：C81=1µF、R93=4.7k）。
- 旧 `16110b8b`（B-1 前）、`e376ae07`/`628893fb`（E 中途版本）均不是最终基准。
- 最终方案：**34×54、6 层（F/In1 GND/In2 电源+地+信号/In3 信号/In4 信号/B）**；
  Lead 已选择 **B：人工版图布局**。**当前没有 0 unconnected/0 DRC error 的可投板
  板，任何版本不得标为可投板。** 交接见
  `/home/lou/文档/RV1103载板_工作区/E_pcb/LAYOUT_HANDOFF.md` 与
  `/home/lou/文档/RV1103载板_工作区/layout_handoff/`。
- 本目录只提供支持文件；未修改真实项目/已提交 9f88a7d、未改网表/封装/位号/值、
  未 commit。
- 复现：`cd 工作区/pcbgen && python3 e_plan.py --map-netlist <改前327基准>`
  （本目录清单/封装不随 E 网表已完成的改动而变；仅记录差异）。

## 1. 位号清单

| 文件 | 内容 | 数量 |
|---|---|---:|
| `keep_tp.txt` | 保留的 45 个 TP（`DartVision:TestPoint_Pad_D1.0mm_small`） | 45 |
| `remove_tp.txt` | 删除的 28 个 TP | 28 |
| `exclude_refs.txt` | D5、D6、R108、R109 + 28 删除 TP（历史对照/建板排除清单；最终 E 网表已不含这些位号） | 32 |
| `0402_map.csv` | `ref,old_footprint,new_footprint`；0603 R/C→0402 的位号 | 137（92 R + 45 C） |
| `keep_0603_caps.txt` | 1µF（C33/C39/C44/C56/C70/C76）+ C81 保留 0603 | 7 |
| `e_overrides.json` | 最终 E 网表只剩 45 个 TP→small 的 overrides（0402 已在 E 网表示成）；仅用于旧网表对照 | 45 |
| `e_plan_summary.json` | 最终 E SHA、改前基线 SHA、清单/0402 数/装箱校验 | — |

### 1.1 保留 0603 的 7 个电容

- **C33、C39、C44、C56、C70、C76、C81** = 1µF/25V 0603，全部保留 0603；
  C81 是 Q1 软启动安全关键电容（B-1：1µF/25V 0603），不得改 0402。
- 其余 0603 R/C 转 0402：92 个电阻 + 45 个电容 = **137 个**；
  R108/R109 已随 E 方案删除，故比基线 94 个 R 少 2 个。
- 基线 fix2 网表中 C81=1µF、R93=4.7k；旧 16110b8b 的 C81=100nF/R93=47k 不作数。

## 2. 支持 footprint（已在 E 副本 `DartVision.pretty`；与 E_support 文件逐字节一致）

| 文件 | footprint 标识 | 说明 |
|---|---|---|
| `BATT_PAD_MAIN_2xPTH_compact.kicad_mod` | `DartVision:BATT_PAD_MAIN_2xPTH_compact` | 主电池 PAD；courtyard=全部 PTH+NPTH 外框+0.3mm（93.93 mm²）；焊盘/孔不变 |
| `BATT_PAD_BM_1xPTH_compact.kicad_mod` | `DartVision:BATT_PAD_BM_1xPTH_compact` | BM PAD（20.07 mm²；3.60×5.60）；焊盘/孔不变 |
| `PicoMini_2x11_P2.54_Row17.78mm_trim.kicad_mod` | `DartVision:PicoMini_2x11_P2.54_Row17.78mm_trim` | J1 两排排母 courtyard，行焊盘边距 0.2mm（114.91 mm²）；其余不变 |

- 已用 pcbnew 10.0.9 回读验证，FPID 与文件名一致。
- `DartVision:TestPoint_Pad_D1.0mm_small` 已在 E 副本库中。

## 3. 当前状态

- 最终 E 网表 f1c95ff4 已由 schematic-drafter 交付；34×54/6L 自动布线/floorplan
  未能达到 0 unconnected/0 DRC error（6L v1 1 pass 495 未连接、179 error；
  真 floorplan 在 34×54 下 baseline DRC 冲突）。无任何可投板版本。
- 14 个电源网和 125 个信号的 fanout/电源分区/GND/电源铺铜仍未由人工完成；
  版图工程师优先事项见 `E_pcb/LAYOUT_HANDOFF.md`。
- BOM/MPN/TP Value 文字可能仍待 bom-builder 同步；MPN 不在 KiCad 网表中。
- 本目录已包含在 `layout_handoff/E_support/` 交接包中。
