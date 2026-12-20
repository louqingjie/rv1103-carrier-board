# 飞镖视觉载板修复分析索引

本目录保存 2026-12-21 电气修复、E 紧凑化改图、二轮复审与布局可行性证据。**E 电气设计（34×54、6 层 fallback）已提交到本仓库；最终 PCB 未完成**：34×54/6L 与最后尝试 40×60/6L 的自动布线均无法达到 0 未连接，需要人工版图、放宽面积或 HDI。

## 当前生效设计（E）

- 电气：**295 位号 / 139 网络 / 45 TP / 19 IC**；E 网表 SHA `f1c95ff45d2aef45bc828381986f4127761003b2be2c5ccea54941976757c729`；ERC 0/0。
- BOM：**92 数据行 / 295 位号 / Qty 296**；133 项校验通过；DNP=D4/C79；LCSC 待核 56 行/185 位号。
- 关键取舍：删除 D5/D6/R108/R109 与 28 个 TP；137 个 0603 R/C→0402；7 个 1µF/25V 0603 保留（C33/C39/C44/C56/C70/C76/C81，C81 不降 0402）；R93=4.7kΩ/0402；PAD1–3 紧凑封装、J1 courtyard 裁剪；TP 用 small。
- 尺寸/叠层：E 设计为 **34×54mm、6 层 fallback**（F.Cu / In1 GND / In2 电源+地/必要时信号 / In3 信号 / In4 信号 / B.Cu）；最后自动尝试放宽到 **40×60/6L**（仍失败）。两者均为对 30×50 与“推荐 4 层”的书面偏差，需用户确认；自动路径已停止。
- 依据：`E_方案决策.md`（含尺寸/叠层更新提交 `0b21031`、`f4c75fc`）、`05_34x52_E_final.md`（34×52 历史）、`review_E.md`、`review2_*.md`、`04b_pcb_30x50_final.md`。

## 布局阻塞

- 34×52 保留 295 件/45TP/7 个 1µF 时无法留出 gap≥0.15mm 走线通道；34×54 可放全但 4 层自动布线 1 pass 仍 491–496 未连接（仅 11–12 网）。
- 6 层、In1 完整 GND、34×54 v1 1 pass：**495 未连接（仅 12/139 网）**，回导 DRC **179 error**；GND/信号/电源均大量未完成。
- 40×60/6L 真 floorplan（295 件全放、基线 DRC 0）后，6L 1 pass 仍 **461 未连接（12/139 网）**、回导 **261 DRC error**；自动路径停止，转人工版图。
- 真正 floorplan 试验（34×54、6 层、fanout 环）：25 个固定锚点 + fanout 环放不下；折中后基线 DRC 仍冲突（U8/PAD2、U7/RV1、J4–J7 排母在 34mm 宽方向互相重叠等）。证据见 `E_pcb/experiments/34x54_6L_floorplan_notes.md` 与 `E_pcb/LAYOUT_HANDOFF.md`（已归档到 `PCB布局交接/`）。
- 结论：当前自动工具/约束下无法达到 0 unconnected/0 DRC error；需要人工版图工程师，或经用户明确授权后放宽面积/采用 HDI/更高层数。**当前没有可投板板**。

## 文件

| 文件 | 内容 |
|---|---|
| `00_master_plan.md` | 三路修复合并计划（327 基线历史） |
| `01_power.md` | 电源/OVP/反馈/VLIM 修复分析 |
| `02_safety.md` | SW1、cutoff FMEA/风险接受、C63/C80、Q1 软启动、U6 EN_SV、BOM 额定 |
| `03_interface_bom.md` | 电池直焊 PAD、J8 UART、J9 触发、BOM 纠错、IMU/PWM 防护 |
| `04_pcb_tooling.md` | 网表→PCB→DSN→Freerouting→DRC 工具链与 30×50 评估 |
| `04b_pcb_30x50_final.md` | 30×50 最终评估与 E/stack 备选（历史） |
| `05_34x52_E_final.md` | 34×52 E 板/放置/4L/6L 试验（历史；最终尺寸已更新为 34×54/6L） |
| `E_方案决策.md` | 30×50→34×52→34×54、6 层 fallback、40×60 最后尝试失败的 Lead 书面偏差记录 |
| `review2_interface.md` / `review2_global.md` / `review2_power_safety.md` / `review2_power_safety_addendum.md` | 327 电气版三路独立复审 + B-1 定向复核 |
| `review_E.md` | E 改图独立复核（295/139/45TP、0402、C81/R93、紧凑封装；E 网表可冻结） |
| `06_34x54_6L_floorplan_status.md` | 34×54/6L 与 40×60/6L 最终 floorplan/自动布线现状（461 未连接/261 DRC error；自动路径停止、转人工版图） |
| `PCB布局交接/` | 人工版图交接包（47MB/140 文件；含 40×60/6L 与 34×54/6L 最佳基线/DSN/SES/DRC/placement、E 网表/BOM/support、全部实验与失败证据、MANIFEST、FINAL_STATUS） |

## 未关闭（摘）

- 用户确认 34×54/6L（及最后尝试 40×60/6L）偏差；6 层制板成本/叠层/阻抗评审。
- 人工版图在 34×54/6L 或用户授权更大面积/HDI 下完成最终布线/DRC/丝印/独立版图复审；当前不可投板。
- B-1 软启动/关断样机、I-1 OVP fail-dangerous 风险接受、I-2 R12 峰值、I-4 Q2 4V、cutoff EOL/FI、BAT/USB 互锁、U17 ESD、D-13 图面、LCSC 采购、3D/首件等。
- E PDF/PNG/文档与真实项目复制（本目录为分析证据；项目文档已同步 E 版）。

## 说明

- 报告为修复/复审证据，不替代甲方签核、EOL/FI、3D/装配、板厂叠层回签或采购确认。
- 文中“工作副本/fix2”等历史路径为编制过程记录；当前项目以 `原理图/飞镖视觉载板/` 与根目录文档为准。
