# LAYOUT_HANDOFF — 34×54 / 40×60 6L E 方案人工版图交接

- 日期：2026-12-21
- 结论：**当前没有 0 unconnected / 0 DRC error 的可投板板；任何版本均不得标为
  “可投板/可制造冻结”。** 自动布线器（Freerouting 2.6）在 34×54 与最后批准的
  40×60/6L 尝试中均无法收敛（40×60 仍 461 未连接、仅 12/139 网）。Lead 已确认
  **停止自动路径**；本包供人工版图工程师接手。**不改 E 网表/封装/位号/值，
  不 commit，不覆盖真实项目**。
- 最终基准：**E 网表 SHA-256
  `f1c95ff45d2aef45bc828381986f4127761003b2be2c5ccea54941976757c729`**
  （295 件 / 139 网 / 45 TP / ERC 0/0；C81=1µF/25V 0603；R93=4.7k 0402）。
  位置：`sch/飞镖视觉载板_E/飞镖视觉载板.net`。
- 历史网表 `16110b8b`（B-1 前）和 `628893fb`（描述同步前）**不是**交接基准。
- 自动尝试尺寸：34×54（原边界）与 40×60（Lead 最后批准的一次尝试）；
  层数：**6 层**。人工版图可在 **34×54/6L** 或 Lead/用户授权的更大面积/HDI 下完成；
  本包不再授权自动放大，自动路径已结束。

## 0. 40×60/6L 最后自动尝试（已结束）

- 40×60、6 层正式叠层、真 floorplan（28 个固定锚点 + fanout 环、gap 0.4mm、
  非固定 IC 环 0.2mm）：294+J1 **全部放入**（front 179/back 116）；基线
  DRC **0 error**、479 warning，连接性 597 未连接（加 In1 GND 后初始 588；
  DRC 报 499 上限）。
- **6L Freerouting 1 pass**（In1 完整 GND）：**533 tracks / 81 vias /
  1537.55mm；仅 12/139 网有走线；未连接 461**；回导 DRC **261 error**
  （clearance 169、hole_clearance 81、annular_width 8、copper_edge 3）+
  479 warning。未连接以 GND 163 为主，BAT_SW 7、AO_GATE 6、LED1-K 5、
  ADXL_CS 5、CUT_RC 5、Q24-D 5、USB_N 5、CUT_R_N 5、UART_5V 5、OFF_N 5 等。
- 40×60 证据：`experiments/40x60_6L_floorplan/`（clean 基线板/placement/DSN/
  DRC、routed board/SES/routed DRC/route 日志）。
- **>100 未连接，按 Lead 指令立即停止；不再放大、不再自动重排。** 人工版图可
  优先采用 40×60（空间更足，40×60/6L），或按原边界 34×54/6L；两套证据均在
  交接包。

## 1. 叠层与制板约定（已固化在 board 的 setup/stackup）

板上可回读 6 层：F.Cu / In1.Cu / In2.Cu / In3.Cu / In4.Cu / B.Cu。

| 项目 | 值 |
|---|---|
| 板厚 | 1.6 mm |
| 外层铜 | 1 oz = 0.035 mm（F.Cu / B.Cu） |
| 内层铜 | 0.5 oz = 0.018 mm（In1–In4） |
| 介质 | prepreg 0.2104 / core 0.30 / prepreg 0.4372 / core 0.30 / prepreg 0.2104 mm |
| 材料 | FR4，εr=4.3，tanδ=0.02；建议 Tg≥150 |
| 层用途 | F.Cu 信号/GND 铺铜；**In1.Cu 完整 GND 平面**；In2.Cu 电源/地/信号；In3.Cu 信号；In4.Cu 信号；B.Cu 信号/GND 铺铜 |
| 过孔 | 优先 0.6/0.3 mm 通孔；当前禁止微孔/HDI（未批准） |
| 线宽/间距 | ≥0.15 mm；HighCurrent class 0.20 mm（U1 QFN-18 0.4mm pitch 的物理下限） |
| 大电流 | B+ / BAT_SW / 5V_CORE / V_SERVO 等按 2A/5A 路径加宽、铺铜、过孔阵列；热焊盘/热过孔按实际电流复核 |
| 阻抗 | SPI/UART 为低速，暂不强制受控阻抗；若板厂要求 50Ω 需按最终叠层回签 |

- 制板前必须让板厂回签叠层/阻抗/铜厚/孔铜；当前没有做 DRC 清理与热/压降/
  载流最终核算。
- In1 完整 GND 平面后可用布线层为 F/In2/In3/In4/B；F/B 及 In2 还需做
  GND/电源铺铜/缝合。当前所有实验板**未完成** F/B GND 铺铜与电源铜皮/宽线
  （仅个别 GND 铺铜实验）。

## 2. 当前最佳板/placement/DRC

**40×60 最佳基线（最后自动尝试；尚未人工布线）**：
- `experiments/40x60_6L_floorplan/dartvision_40x60_6L.kicad_pcb`（clean 基线，
  6L 正式叠层 + In1 GND 平面；基线 DRC 0 error、479 warning、连接性 588）。
- placement：`experiments/40x60_6L_floorplan/placement_floorplan.csv`；
  同 placement 的 1 pass 回导版 `..._routed.kicad_pcb`：461 未连接、261 error。
- 40×60 真 floorplan 的锚点/环/装箱：`.../floorplan.json`、`.../build.log`、
  `.../route.out`、`.../drc_baseline.json`、`.../drc_routed.json`。

**34×54 6L 基线（前一阶段；若选择原边界可使用）**：
- `experiments/34x54_6L_v1/dartvision_34x54_6L_v1_baseline.kicad_pcb`
- 它由最终 E 网表 + 34×54 + 6 层正式叠层 + v1 placement 建板，并加 In1 完整
  GND 平面；**基线 DRC 0 error，498 warning，连接性未连接 588**（DRC 报 499 上限）。
- 295 footprints（front 112 / back 183）、139 网 / 736 焊盘；C81=1µF/0603、
  R93=4.7k/0402；值/封装来自最终 E 网表；未加 footprint overrides/exclude。
- placement：`experiments/34x54_6L_v1/placement.csv`（tw2、gap 0.18；34×54；
  由原 v1 placement 提供）。
- DSN：`..._v1.dsn`；当前 In1 GND 平面在该 v1 基线中；**未加 F/B GND 铺铜**。

**同一 v1 placement 跑过 6L Freerouting 1 pass 的结果**：
- `experiments/34x54_6L_v1/dartvision_34x54_6L_v1.kicad_pcb`（回导后）
- 420 tracks / 52 vias / 927.91mm；仅 12/139 网有走线；**未连接 495**；
  回导 DRC **179 error**（clearance 120、hole_clearance 52、annular 4、
  edge 3）+ 498 warning；GND 163 未连（F/B 铺铜未加），信号/电源也大量未连。
- 不可投板；仅作为“自动布线失败”的证据。

**对照：34×52 4L 当前根目录板**（`dartvision_34x52_E.*`）：
- 基线 DRC 0 error，回导后 399 未连接、4 个 edge error；4 层 34×52，已加
  In1 GND 平面 / F/B GND 铺铜实验后 340 未连接（GND 基本解决；仍不可投板）。
- 不是最终尺寸/层数，仅作历史与“GND 平面可解 GND”的对照。

**34×54 4L v1/v2**：496 / 491 未连接（1 pass）；已归档，不再采用。

## 3. 已尝试方案与失败原因（完整证据在 `experiments/`）

1. **34×52 面积优先**：4L 1 pass = 399 未连接（52/139 网）；加 In1/F/B GND 铺铜
   = 340（GND 基本解决），4 edge error。
2. **34×52 重排**：侧平衡 517；连通性 target2/5 = 506/508。且 gap≥0.15 装不下
   （gap0.15 放 273/294，0.2 放 233/294）。
3. **34×54 4L**：v1（gap0.18、tw2，111/183）496；v2（gap0.15、tw5，153/141）491。
4. **34×54 6L v1**：495 未连接；12/139 网；见上。
5. **真 floorplan（e_floorplan.py，34×54/gap0.18）**：
   - 25 个固定锚点（接口/IMU/电源）+ fanout 环：最好仍 38 件未放；
     若固定 U16/U17/F1/U19 则更差；即使连接器/PAD 环=0，仍 5 件未放。
   - 21 个锚点（接口/IMU + U1/Q1/U2/U3/U6，环只保留 U8/U9/U7）可放满
     294+J1（front 167/back 128），但基线 DRC **10 error**：
     U8 与 PAD2 PTH 短路/桥接、U7 与 RV1 PTH 冲突、J4–J7 四个 8.7mm 宽排母
     在 34mm 底边 rot90 互相 courtyard 重叠、J4 pad 越板边；把 J4–J7 转 rot0
     又会与 SW1/J8/SW3 的 THT 投影冲突。**自动锚点+装箱无法同时满足接口/
     THT 投影/fanout 环/IMU/电源分区。**
   - 详见 `experiments/34x54_6L_floorplan_notes.md` 与 `34x54_6L_floorplan21/`。
6. **为什么自动布线不行**：Freerouting 在 34×54 6L 只完成约 12/139 网；
   4L 原板最好也只 52/139 网；加 In1 GND 面后可用层减少。瓶颈不是层数，
   而是 295 件/736 焊盘、0402/QFN 扇出、双面 THT 投影、34×54 面积与
   无通道/逃逸环的综合约束。更多 passes 也未能改善；真 floorplan 又装不下。

## 4. 剩余未连接/DRC 统计（6L v1 1 pass）

- 未连接 495（GND 163；BAT_SW 13；V_CUT 11；B+ 11；5V_CORE 6；AO_GATE 6；
  UART_5V 5；ADXL_CS 5；USB_N 5；CUT_R_N/CUT_RC/OFF_N 5；V_SERVO 5；
  ADC_BAT 4；BMI_CS1/2 4；其余信号网各 1–4）。
- 回导 DRC：179 error = clearance 120 + hole_clearance 52 + annular_width 4 +
  copper_edge_clearance 3；warning 498（silk/lib 类为主）。
- 6L v1 基线（未布线）：DRC 0 error、498 warning、连接性 588 未连接。
- 4L 34×52 回导：399 未连接、4 edge error、491 warning。
- **没有 0/0 的版本；无 any-fab-ready。**

## 5. 给人工版图工程师的优先事项（按顺序）

1. **先重排 floorplan，再布线**：
   - 固定接口/可操作性：J4–J7 舵机座、J8 UART、J9 触发、PAD1–3、SW1、SW3、
     RV1 靠板边/可操作；J1 固定在 (17,11.8)，核心板投影 x2.93–31.07、
     y1.3–22.3；正面核心板下只放低矮件。
   - **J4–J7 注意**：四个 2.54mm 3P 垂直排母（courtyard 3.6×8.7mm）在 34mm
     底边 rot90 放不下四个；用 rot0 或分边布置，并同时检查其 THT 投影对
     正/背 SMD 的占用；避免与 SW1/J8/SW3 冲突。
   - IMU：U8（LGA-16）/U9（LGA-14）紧邻并靠 J1，优先放在正面核心板下，
     远离功率/电感/大电流；U9 紧跟 U8（当前 v1 里 U9 不满足，需人工调整）。
   - 功率分区：PAD1/PAD2→Q1/BAT_SW→U1/U2/U3→J4–J7 短宽主路径；
     U19 靠 U7/4LED；U11/U18 靠 5V_CORE；U10 靠 V_SERVO；U17/F1 靠 J8；
     U16 靠 J4–J7；J9 靠 5V_CORE；去耦紧贴 IC。
   - 注意 THT 贯穿投影：PAD1/2/3、J4–J7、J9、RV1、J1 的 PTH/NPTH 会在两面
     占位；固定 SMD/连接器前先核对两面对侧冲突。
2. **Fanout/逃逸环**：
   - U1 QFN-18（2×3mm，0.4mm pitch）优先扇出；U8/U9 LGA-16/LGA-14；
     0402 群不要 0.1mm 紧排，至少留扇出/走线通道；当前 0.6/0.3 通孔，
     不要依赖微孔/HDI（未批准）。C81/R93 等关键件保留 0603/0402 封装不变。
   - 可在 34×54 内移动位号（不改网表/封装/值/位号），但需记录并重跑 DRC。
3. **平面/铺铜**：
   - In1 完整 GND 平面；F/B GND 铺铜 + 缝合过孔；In2 电源/地/信号分区；
     电源铜皮/宽线；B+/BAT_SW/5V_CORE/V_SERVO 2A/5A 路径、过孔阵列、热焊盘。
   - 先加平面/铜皮并重填，再信号布线；GND 焊盘通过铺铜+缝合孔连接，避免
     仅靠 In1 平面而 SMD GND 焊盘无扇出。
4. **布线/DRC**：
   - 目标 0 unconnected、0 DRC error；清理 edge/track_width/clearance/
     hole_clearance/annular；silk/lib warning 可列残余但不得有未连接/短路/
     间距错误。
   - 当前 6L v1 DSN/SES 可直接参考网络的拥塞点，但不要复用其 179 error 的布线。
5. **不再放大尺寸/加层/改回 4L/改网表/删件**；34×54、6L 是 lead 批准的边界。

## 6. 文件清单与证据（本目录 `E_pcb/`）

- `LAYOUT_HANDOFF.md`（本文件）
- `experiments/40x60_6L_floorplan/`：**40×60 最后自动尝试** clean 基线/
  placement/DSN/基线 DRC、routed board/SES/routed DRC/route 日志/floorplan.json。
- `experiments/34x54_6L_v1/`：**最佳 6L 基线**board/DSN/placement/DRC、v1 布线
  board/SES/route/Drc/日志、基线 build_report。
- `experiments/34x54_6L_floorplan21/`：floorplan 尝试 placement/board/DRC；
  `experiments/34x54_6L_floorplan_notes.md`：锚点/装箱/DRC 失败摘要。
- `experiments/34x54_v1/`、`34x54_v2/`：34×54 4L v1/v2。
- `experiments/34x52_*`：34×52 历史的 original/balanced/target2/target5、
  GND 铺铜实验、根目录 4L 板。
- `experiments/README.md`：各实验说明。
- `E_support/`：keep_tp/remove_tp/exclude_refs/0402_map/keep_0603_caps/
  3 个 compact/trim footprint/e_overrides/README。
- `../修复分析/06_34x54_6L_floorplan_status.md`：阶段报告（与本文一致）。
- `../修复分析/05_34x52_E_final.md`：34×52 历史方案（已被 34×54/6L 取代，仅对照）。

## 7. 交接包

`/home/lou/文档/RV1103载板_工作区/layout_handoff/` 包含 E 网表/E BOM/叠层/约束/
最佳板文件（40×60 与 34×54）/支持文件/报告/实验证据；见其 `README.md` 与
`MANIFEST.sha256`。

## 8. 最终状态

- **无 0 unconnected / 0 DRC error 的可投板板；不得将任何版本标为可投板。**
- 未改 E 网表/真实项目/已提交 9f88a7d；未 commit。
- **最后自动路径（40×60/6L）已结束，不再放大/自动重排。** 后续由人工版图工程师
  在 34×54/6L 或 Lead/用户授权的更大面积/HDI 下完成 floorplan+布线；独立版图
  复审通过后才可由 Lead 复制入库。
