# 05 34×52mm E 方案最终结果（板/放置/布线/DRC/导出）

> **后续（2026-12-21）**：34×52 4L 自动布线不足以 0 未连接；lead 先后批准
> 34×54、6 层与真 floorplan。自动工具仍未能达到 0/0，最终选择 **B：人工版图
> 布局**。本文件保留为 34×52 历史阶段结果；当前状态与交接见
> `06_34x54_6L_floorplan_status.md`、`E_pcb/LAYOUT_HANDOFF.md` 和
> `工作区/layout_handoff/`。**无任何可投板版本。**

- 日期：2026-12-21
- 决策：lead 选定 **34×52mm E 方案**（30×50 单板已证明不可行，接受最小放宽）。
- **最终 E 网表**：`/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板_E/飞镖视觉载板.net`
  SHA-256 **`628893fb0ccd10e3ab4bfe79ec5d7823cd4d432f579200d2b5240f42f7a08fc7`**
  （295 位号 / 139 网络 / 45 TP / ERC 0/0；schematic-drafter 交付；仅 TP MPN
  字段由旧名改 small，网络/封装/值无变化）。
- 改前基准（仅用于对照/生成 0402 清单，不是最终板来源）：
  `/home/lou/文档/RV1103载板/原理图/飞镖视觉载板/飞镖视觉载板.net`
  SHA-256 `e376ae071537f48347299236390c8d5681cbe19afc35ad6667a2f414b3240de6`
  （B-1：R93=4.7k、C81=1µF/0603）。
- 旧 `16110b8b…` 网表为 B-1 修正前版本（R93=47k、C81=100nF），**不是最终
  依据**；仅保留其 4 层布线可行性过程文件在 `E_pcb/feasibility_old_16110b8b/`。
- 最终板基于**最终 E 网表直接建板**，没有使用 footprint overrides /
  exclude_refs / 临时 J1/PAD 变体；3 个 compact/trim footprint 已在 E 副本库中。

## 1. 交付物

### 1.1 Support（原理图/BOM/库同步）

`/home/lou/文档/RV1103载板_工作区/E_support/`：

- `keep_tp.txt`（45）、`remove_tp.txt`（28）、`exclude_refs.txt`（D5/D6/R108/R109
  + 28 TP，共 32；最终 E 网表已删）
- `0402_map.csv`：**137 行**（92 R + 45 C）；R108/R109 已删；
  **C33/C39/C44/C56/C70/C76 + C81 共 7 个 1µF/25V 电容全部保留 0603**
- `keep_0603_caps.txt`、`e_overrides.json`（最终 E 网表只剩 45 个 TP→small；
  0402 已在 E 网表完成）、`e_plan_summary.json`
- `BATT_PAD_MAIN_2xPTH_compact.kicad_mod`（courtyard 93.93 mm²）
- `BATT_PAD_BM_1xPTH_compact.kicad_mod`（20.07 mm²）
- `PicoMini_2x11_P2.54_Row17.78mm_trim.kicad_mod`（J1 两排、行边距 0.2mm、
  114.91 mm²）
- `README.md`：清单/封装/口径/同步说明

E 副本 `DartVision.pretty` 中这三个 footprint 与 E_support 文件逐字节一致。
E 网表已含 295 位号/45 TP；BOM/TP Value/MPN 文字尚待 bom-builder 统一
（MPN 不在网表中，本板以网表值/封装为准）。

### 1.2 最终板/放置/布线（`_工作区/E_pcb/`）

| 文件 | 说明 |
|---|---|
| `dartvision_34x52_E.kicad_pcb` | **最终 E 板，4 层**；由最终 E 网表直接建板 + 4 层 SES 回导 |
| `dartvision_34x52_E_baseline.kicad_pcb` | 回导前基线 |
| `dartvision_34x52_E.dsn/.ses` | 4 层 DSN / SES（73,360 B） |
| `drc_baseline.json` / `drc_routed.json` | 基线 / 回导后 DRC |
| `exports_final_4L/` | Gerber 12 个、钻孔 1 个、position.csv、导出日志 |
| `placement_E.csv`、`e_plan.json`、`e_report.json` | 放置与机读汇总（SHA/面积/DRC/布线/导出） |
| `dartvision_34x52_E_6L.*`、`drc_routed_6L.json`、`freeroute_6L_pass1.log` | 6 层可行性试验（无正式 6L 叠层，仅供评估） |
| `feasibility_old_16110b8b/` | 旧网表过程文件（非最终） |
| `README.md` | 文件说明/复现命令 |

## 2. 34×52 E 面积与放置

- 组件：**295**（294 + J1）；45 TP；137 个 0402 化 R/C；7 个 1µF+C81 保持 0603。
- 面积（含 1µF/C81 保持 0603）：bbox **2650.69 mm²**；真实多边形+THT 下界
  **2544.57 mm²**；34×52 可用面积 2×(33.4×51.4)=**3433.52 mm²**（bbox 利用率
  约 77.2%）。
- 放置：gap 0.1mm、板边 0.3mm、双面、核心板下低矮区、THT 焊盘对侧避让、
  J1 固定；**294/294 全部放下，34×52 即可，不需要 34×54**。
- 1µF/C81 保留 0603 增加约 17.8 mm² bbox，仍在 34×52 内。
- TP 分布（最终放置）：45 TP 中 **43 个在正面、2 个在背面**；正面仅 **TP18**
  位于核心板投影下（GND），其余正面 TP 在核心板外；TP 可探性总体可接受，
  但 TP18 需在装核心板前测或后续挪出。被删的 28 个 TP 包括 TP50/51、TP55/60、
  TP64、TP13–15 等深度节点。

## 3. 最终板基线 DRC

- 板：**4 层**、34×52、1.6mm、4L 1oz/0.5oz 叠层；**295 footprints**
  （front 207 / back 88）；139 网 / 736 焊盘网络节点；2 个无网络焊盘
  （J8.MP ×2）。
- **基线 DRC：0 error**，491 warning（silk_overlap/silk_over_copper 各 199、
  lib_footprint_issues 51、silk_edge_clearance 42）；连接性未连接 **597**
  （DRC 报告 499 为上限）。
- 2 个 footprint 的 bbox 略超出板框（PAD1 后侧、PAD3 前侧；是丝印/文本/外框
  级别，PAD 铜与孔实际距板边 ≥0.65mm，基线 DRC 无边距 error）；投板前需整理
  丝印/文档层或板框让位。

## 4. 4 层 Freerouting / SES / DRC / 导出

- Freerouting 2.6.0，1 pass，4 线程，optimizer off；pass 230.47s，总 stage
  276.92s；SES 73,360 B。
- SES 回导最终 E 板：
  - **807 tracks / 68 vias / 1310.39 mm**；**52/139 网**有走线；
  - 未连接 **399**（起始 597）；连接性用 pcbnew 复核；
  - **回导后 DRC：4 error**（全部 `copper_edge_clearance`，实际
    0.2618–0.2696mm < 0.30mm；涉及 SPI_SCLK 过孔、Net-(U3-VBST) 两段）；
    491 warning 同基线；0 other errors。
- **SES 来源说明**：4 层 SES 是在最终 E 网表到位前，用 B-1 项目网表
  `e376ae07` + E overrides/excludes 建出的等价可行性板（295 件、相同网络/
  封装/几何）跑出的；最终 E 网表到位后，已把该 SES 导入最终 E 板并用最终
  板重新跑基线 DRC/回导 DRC 验证（基线 0 error、导入后数据一致）。
  这符合 lead“旧 SES 若网名/封装一致可复用，但需用新 board 验证”的口径。
- 导出：`exports_final_4L/` 含 **12 个 Gerber**（F/B、In1/In2、Mask、Paste、
  Silk、Edge、job）、**1 个钻孔**、**position.csv**，导出 rc=0。
- **结论：放置 OK；4 层自动布线未完成（399 未连接），不可投板。**

## 5. 6 层可行性试验（同一最终 E 板扩展）

- 用最终 E 板经 pcbnew 扩为 6 层（F/In1/In2/In3/In4/B），重新导 DSN，Freerouting
  1 pass：**456.91s**，SES 86,761 B；回导后 **1016 tracks / 97 vias /
  1900.94 mm**，**67/139 网**有走线，未连接 **368**（比 4 层少 31）。
- 6 层回导 DRC：**3 error（track_width）** + 491 warning；0 short/间距 error；
  未连接 368。
- 6 层板是由 4 层板扩展而来，**没有正式 6 层叠层/阻抗/制板参数**，只作为
  “加层是否有帮助”的试验，不能直接投板。若 lead 选 6 层，需要重新冻结
  叠层、阻抗、过孔/线宽规则后再制板。
- **判断**：6 层只把未连接从 399 降到 368（约 8%），没有解决主要问题；
  主要瓶颈不是层数，见 §6。

## 6. 主要瓶颈（未连接网络分布）

回导未连接按网络统计（4 层 / 6 层）：

| 网络 | 4L 未连接 | 6L 未连接 |
|---|---:|---:|
| GND | 67 | 60 |
| BAT_SW | 20 | 20 |
| 5V_CORE | 20 | 18 |
| V_CUT | 14 | 14 |
| V_SERVO | 14 | 11 |
| B+ | 14 | 14 |
| 3V3_IMU | 13 | 12 |
| 5V_IND | 7 | 6 |
| 其他（USB_N/CHG_VIN/ALLOW/OFF_N/UART_5V/BMI_CS 等） | 约 220 | 约 213 |

- 未连接绝大多数是 **GND/电源/大电流/多引脚网络**；DSN 中没有平面/铺铜，
  这些网络被 Freerouting 当作普通信号线逐段绕，GND 尤其无法完成。
- 其次是 **0402 密排 + QFN-18（0.4mm pitch）/WSON/SC70/SOIC 的扇出**；
  4 层 52 网、6 层 67 网完成，自动布线器仍只完成一部分。
- 4 层 DRC 的 4 个边缘间距 error 与 6 层的 3 个 track_width error 属于布线
  清理项，不是放置/网表错误。
- **结论**：不应再靠加层解决；应改为 GND/电源平面+铜皮/缝合过孔，电源网络
  手工/半自动布线，再让自动布线只处理信号网络；同时优化 QFN/连接器扇出。
  这需要电源完整性/热/载流（2A/5A）设计，不是本轮自动布线能完成的。

## 7. 仍存在风险

1. **0402 装配/返修**：137 个 0603 R/C 改 0402；另有 7 个 1µF/C81 保持 0603。
   0402 对首件、返修、探针与焊接工艺有要求；需工艺确认。
2. **紧凑电池 PAD**：courtyard 只比全部 PTH/NPTH 焊盘外沿多 0.3mm
   （12.72×7.40 / 3.60×5.60），导线应力释放空间明显小于原 15×11；需按
   5A/2S 线径、焊点拉力、热/应力释放做首件验证；PAD1 后侧/PAD3 前侧的外框/
   丝印略超板框需整理。
3. **TP 可探性**：45 TP（原 73）；TP18 在核心板投影下；被删 TP50/51/55/60/64、
   TP13–15 等深度节点，后续调试/失效分析能力下降；必要时需飞线或改版。
4. **C81/R93 BOM 一致性**：C81=1µF/25V/0603 已保留 0603；R93=4.7k/0402
   （B-1）；E 网表中值正确，但 BOM/MPN/TP Value 文字尚未全部统一，需
   bom-builder 处理；MPN 不能由网表验证。
5. **自动布线未完成/DRC 残留**：4 层/6 层均不可投板；GND/电源平面、手工
   电源布线、边缘/track_width 清理未做。
6. **6 层无正式叠层**：若选 6 层需重新制板参数/阻抗/成本评审。
7. **板级 DRC warning**：silk_overlap/silk_over_copper/lib_footprint_issues
   等 491 条未清理（基线一致）；不影响电气但影响制造/丝印。
8. 最终 E 网表/原理图由 schematic-drafter 交付；本板值/封装已按该网表，
   但 E_support 的清单/BOM 文字同步、BOM/MPN 与后续原理图改动需保持同一
   SHA 基线；若网表再变，必须重建并重跑 DRC/布线。

## 8. 建议与下一步

- **放置/基线板可接受**：34×52 E 方案 295 件全部放下，基线 DRC 0 error；
  不需要 34×54，更不允许再放大。
- **投板前必须**：
  1. 按 4 层或（经批准的）6 层完成电源/GND 平面与手工关键走线、DRC 清理；
  2. 统一 BOM/MPN/TP Value 与 E 网表 628893fb，确认 C81/R93/7 个 0603 电容；
  3. 首件验证 0402、紧凑电池 PAD 应力/载流、TP 可探性（TP18）与 PAD 丝印；
  4. 清理 491 条 warning 与 4/3 个布线 error。
- 自动布线结果仅作为“34×52 需要手工/平面设计”的证据；**当前板不可投板**。
  若需要，下一步可专门做 GND/电源平面与信号分层布线方案（不再靠 Freerouting
  全自动）。

## 9. 关键证据

- `E_pcb/e_report.json`：机读 SHA/面积/DRC/布线/导出
- `E_pcb/build_report.json`：295 件、0 override、0 exclude、DSN 139 网/736 引脚
- `E_pcb/drc_baseline.json`、`drc_routed.json`、`drc_routed_6L.json`
- `E_pcb/route_4L_pass1.out`、`freeroute_4L_pass1.log`、`route_6L_pass1.out`、
  `freeroute_6L_pass1.log`
- `E_pcb/exports_final_4L/`
- `E_support/`（清单与 3 个 footprint）
