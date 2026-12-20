# 06 34×54 / 6 层 floorplan 与自动布线现状（最终状态：转人工版图）

- **最终状态（2026-12-21）**：Lead 在 34×54 之后又批准了**最后一次 40×60/6L
  自动尝试**；结果仍 >100 未连接（461），按 Lead 指令立即停止自动路径。
  不再放大、不再自动重排；Lead 将以人工版图/放宽授权收口。
  **当前没有任何 0 unconnected / 0 DRC error 的可投板板，任何版本均不得标为
  可投板。** 交接见 `E_pcb/LAYOUT_HANDOFF.md` 与
  `/home/lou/文档/RV1103载板_工作区/layout_handoff/`。
- 日期：2026-12-21
- 最终 E 网表：`/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板_E/飞镖视觉载板.net`
  SHA-256 **`f1c95ff45d2aef45bc828381986f4127761003b2be2c5ccea54941976757c729`**
  （295 件 / 139 网 / 45 TP / ERC 0/0；C81=1µF/0603、R93=4.7k/0402；描述字段已按
  review-e 同步）。**不是**旧 f4e82e/628893fb/16110b8b。
- 目标：lead 批准的 A 方案——**34×54、6 层、真 floorplan**，目标 0 unconnected/0 DRC
  error；不得再放大/改回 4L/改网表。
- 结论（截至本报告）：**未达到**。34×54 6L 已固化叠层并可建板（基线 DRC 0），
  但 6L 自动布线仍 495 未连接；真 floorplan 的固定接口/THT 阴影/风扇环约束在
  34×54 下互相冲突，未能得到 baseline DRC 0 的真 floorplan。详见下文。

## 1. 最终叠层（已固化到 KiCad setup/stackup，board 可回读 6 层）

- 34×54、1.6mm；F.Cu / In1.Cu / In2.Cu / In3.Cu / In4.Cu / B.Cu。
- 外层 1oz=0.035mm（F/B）；内层 0.5oz=0.018mm（In1–In4）。
- 介质：prepreg 0.2104 / core 0.30 / prepreg 0.4372 / core 0.30 / prepreg 0.2104 mm；
  FR4 εr=4.3、tanδ=0.02；铜+介质=1.600mm。
- 用途：F.Cu 信号/GND 铺铜；**In1.Cu 完整 GND 平面**；In2.Cu 电源/地/信号；
  In3/In4 信号；B.Cu 信号/GND 铺铜。SPI/UART 低速，暂不强制受控阻抗；
  正式制板参数待板厂回签。
- 制板规则：过孔 0.6/0.3、线宽≥0.15、间距≥0.15；B+/BAT_SW/5V/V_SERVO 等
  大电流路径按 2A/5A 加宽/铺铜；功率/热焊盘按实际电流复核。
- 实现：`board_builder.py` 已支持 `--layers 6`（`STACKUP_6L_1O6`、In3/In4）、
  `--battery-pad-courtyard compact`、`--exclude-refs` 等；本次 E 网表已是最终
  footprint，最终板直接由 E 网表建板。

## 2. 34×52 / 34×54 自动布线数据（供决策）

| 方案 | placement | 层 | In1 GND | 1 pass 未连接 | 备注 |
|---|---|---|---:|---:|---|
| 34×52 原面积优先 | 295 件、front 207/back 88 | 4 | 否 | 399 | 52/139 网；4 edge error |
| 34×52 原 + GND 铺铜 | 同上 | 4 | 是(In1+F/B) | 340 | GND 基本解决；8 个铺铜孤岛 |
| 34×52 侧平衡 | 148/146 | 4 | 否 | 517 | 11 网 |
| 34×52 连通性 target2/5 | 120/174、195/99 | 4 | 否 | 506 / 508 | 12 网 |
| 34×54 v1 (gap .18, tw2) | 112/183 | 4 | 是(In1) | 496 | 11 网 |
| 34×54 v2 (gap .15, tw5) | 153/141 | 4 | 是(In1) | 491 | 12 网 |
| **34×54 v1 6L** | 112/183 | **6** | 是(In1) | **495** | 12/139 网；420 tracks/52 vias；回导 DRC 179 error |
| 34×54 原 6L（更早，无 In1 面） | 34×52 原 placement | 6 | 否 | 368 | 1 pass；3 track_width error |

- 所有 placement 基线 DRC 均为 0 error（自动布线前）。
- 6L v1 回导 DRC：clearance 120、hole_clearance 52、annular_width 4、
  copper_edge_clearance 3；未连接 495；GND 163（因只有 In1 平面，F/B 铺铜未加），
  其余 BAT_SW 13、V_CUT 11、B+ 11、5V_CORE 6、AO_GATE 6、UART_5V 5、ADXL_CS 5、
  USB_N 5、CUT_R_N/CUT_RC/OFF_N 5、V_SERVO 5、ADC_BAT 4、BMI_CS1/2 4 等。
- 6L v1 的 Freerouting 只完成 12/139 网；即使 6 层，自动布线器仍无法展开。
- 所有证据在 `E_pcb/experiments/`。

## 3. 真 floorplan 尝试（34×54、gap 0.18、固定接口/IMU/电源锚点）

固定锚点候选（`e_floorplan.py`）：
- 前：U8/U9（核心板下、U9 邻 U8）、J8（UART，靠边）、U7（4LED）、SW3（靠边）；
  U17/F1 靠 J8、U19 靠 U7（可选）。
- 后：PAD1/PAD2/PAD3、J4–J7（舵机座）、J9（触发）、SW1、RV1、U1/Q1/U2/U3/U6
  （电源）、U16 靠 J4–J7。
- J1 固定在 (17,11.8)，核心板投影 x2.93–31.07、y1.3–22.3，正面核心板下只放低矮件。
- 所有固定件带 fanout 环（U8/U9 0.7、U7 0.4、连接器/PAD 0.3 等）。

装箱结果（bbox MaxRects，gap 0.18、板边 0.3）：
1. 25 个固定锚点 + 环 → 最好仍 38 件未放（U8/U9 等已固定，剩余 270 件）；
   U16/U17/F1/U19 再加更差。
2. 21 个锚点（接口/IMU + U1/Q1/U2/U3/U6），环只保留 U8/U9=0.7、U7=0.4，
   连接器/PAD/电源环=0 → **294+J1 全部放下**（front 167/back 128）。
   但基线 DRC **10 error**：
   - U8 BMI_CS2 焊盘与 PAD2 PTH 焊盘桥接/短路（PAD2 在背面，THT 贯穿正面）；
   - U7 焊盘与 RV1 PTH 短路、PTH 在 U7 courtyard 内；
   - J4–J7 四个排母以 rot90 放在 34mm 底边时 courtyard 相互重叠，J4 的 PTH 焊盘
     越出板边；
   - 其余为上述的短路/桥接分类。
3. 把 J4–J7 转 rot0 放下边可消除互相重叠，但其 THT 焊盘投影会与 SW1（背）、
   J8/SW3（前）冲突；而 J9/RV1 也在右边缘产生 THT 投影，需要继续移动多个
   接口/开关，属于完整的版图重排，自动锚点+装箱无法一次满足。
4. 结论：在 34×54、全部接口在板边、IMU 靠 J1、电源分区和 fanout 环的约束下，
   当前自动 floorplan **没有 baseline DRC 0 的解**；要么放宽固定锚点/环/gap，
   要么由版图工程师逐件处理 THT 投影与连接器朝向。

## 4. 当前判断

- **自动工具无法在 34×54 + 6 层 + 本 E 网表下达到 0 unconnected**：
  - 不固定锚点的 6L v1 基线 DRC 0，但 1 pass 495 未连接；
  - 6L 原 placement 无 In1 平面 1 pass 368 未连接；
  - 真 floorplan 在 gap 0.18 + fanout 环 + 全部接口约束下装不下/DRC 冲突，
    能放下的 21 锚点版本 baseline DRC 10 error；
  - Freerouting 只完成约 12/139 网，主要不是层数，而是 0402/QFN 扇出、
    双面 THT 投影、固定接口布局与 34×54 面积/通道的综合冲突。
- 可行的最小变更（需 lead 决策）：
  1. **放宽面积/工艺**（例如 40×60 或更大；或 HDI/微孔/更多层）——才有可能同时
     满足可制造性+扇出+自动布线；当前不允许。
  2. **交给人工版图工程师**在 34×54 内完成 floorplan+布线；自动脚本提供约束清单、
     E 网表、叠层和已有实验板。
  3. **明确放宽约束**（允许 gap 0.15、允许部分接口不在板边/改变安装面、
     取消 fanout 环、J4–J7 跨两面等），我可以继续迭代 baseline DRC 0 的折中
     floorplan；但仍不能保证自动布线到 0。

## 5. 文件与证据

- 最终 E 网表：`sch/飞镖视觉载板_E/飞镖视觉载板.net`（SHA f1c95ff4…）
- 叠层实现：`pcbgen/board_builder.py`（STACKUP_6L_1O6）；`--layers 6`
- 34×54/6L 证据：`E_pcb/experiments/34x54_6L_v1/`（board/DSN/SES/DRC/route 输出）；
  `E_pcb/experiments/34x54_6L_floorplan21/`、`34x54_6L_floorplan_notes.md`
- 34×52/34×54 4L 实验：`E_pcb/experiments/34x52_*`、`34x54_v1/v2`
- 当前根目录 `E_pcb/dartvision_34x52_E.*` 是上一阶段 34×52 4 层部分布线版，
  不是本报告的最终候选；最终 34×54 6L 仍需 lead 决策/版图工程师。
- 本报告为最终失败/交接状态报告；自动工具未达到 0/0，人工版图交接包已生成。

## 6. 警告/限制

- 未修改真实项目/已提交 9f88a7d；仅写 E_support/E_pcb/工具目录/报告目录。
- BP 说明：`e_floorplan.py` 的“固定锚点”仅计算锚点矩形与 THT 投影为包络障碍；
  固定件之间的 THT 贯穿冲突需 DRC/人工检查，本报告已用 DRC 列出。
- 6L v1 未加 F/B GND 铺铜、电源铜皮/宽线；加铺铜只能改善 GND/部分电源，
  不能把 495 未连接降到 0。
- 自动布线结果不是可投板版图；独立版图复审前不得入库。

## 7. 40×60/6L 最后自动尝试（已停止）

- Lead 最后批准 40×60/6L 再做一次；真 floorplan（28 固定锚点、gap 0.4mm、
  fanout 环）：294+J1 全部放入（front 179/back 116），基线 DRC **0 error**、
  479 warning，连接性 597（加 In1 GND 后初始 588；DRC 499 上限）。
- 6L Freerouting 1 pass（In1 GND）：533 tracks / 81 vias / 1537.55mm；
  **12/139 网**；**未连接 461**；回导 DRC **261 error**（clearance 169、
  hole_clearance 81、annular_width 8、copper_edge 3）+479 warning。GND 163 未连，
  BAT_SW 7、AO_GATE 6、LED1-K 5、ADXL_CS 5、CUT_RC 5、Q24-D 5、USB_N 5、
  CUT_R_N 5、UART_5V 5、OFF_N 5 等。
- **>100 未连接，按指令立即停止**；不再放大、不再自动迭代；证据归档于
  `E_pcb/experiments/40x60_6L_floorplan/`（clean 基线/placement/DSN/DRC、
  routed board/SES/routed DRC/route 日志）。
- 40×60 结果证明自动工具（Freerouting 2.6）在该设计上无法收敛；后续交人工版图
  （34×54/6L 或 Lead/用户授权的更大面积/HDI）。
