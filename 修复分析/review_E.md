# 飞镖视觉载板 E 紧凑化改图（34×52mm）独立复核报告

- 复核人：review-e（独立复核）
- 时间：2026-12-21 05:10（Asia/Shanghai）
- 关联 Timeline：tree=tree-a95daf24d874da37；tasks=e-redesign/pcb-setup
- 范围：只读复核，**未修改被审文件、未 commit**。仅新增本报告文件。
- 说明：复核期间工作区有并行更新：`E_support/` 于 05:02 刷新（0402_map 139→137 行、overrides 仅 45 TP），`E_BOM.csv` 于 05:08 重建，`E_pcb/` 于 05:00–05:09 有 4L/6L 布线及 DRC 结果。本报告以 **05:10 当时可见状态**为准；E 的 `.kicad_sch`（04:58）与 `.net`（04:58，SHA `628893fb…`）自复核开始未被改动。

---

## 0. 结论（先看）

### 0.1 E 原理图/网表：通过，可冻结 E 网表

**没有发现电性/网表阻断项。** E 原理图与决策、`04b §2.2`、`E_support` 清单一致：

- **295 位号 / 139 网络 / 45 TP / 734 节点**；相对 9f88a7d 只删除 D5、D6、R108、R109 与 28 个 TP，无新增位号、无新增网络/节点；31 个网络的节点变化全部且仅为这些删除。
- **ERC 0 Errors / 0 Warnings**（E 目录报告 0/0；在独立副本上重跑 0/0）。
- 独立重导网表与 E `.net` **语义完全一致**（295/139/45、全部位号字段/节点/网络一致；仅 `source` 路径与 `date` 不同）。
- **45 TP** 集合与 `04b §2.2` 逐位号一致，网络也逐项匹配；全部为 `DartVision:TestPoint_Pad_D1.0mm_small`，MPN 已同步 `TestPoint_Pad_D1.0mm_small`，原网络未变；IF-04 / IMU-09 / SRV-04 / 补充单 TP79/TP80 覆盖成立。
- **137 个实际 0402 转换**（92 R + 45 C；R108/R109 已删）全部完成，MPN 全部换成对应 0402 料号且与 Value/封装一致；7 个 1µF 0603 电容保留；**C81=1µF/25V/0603、R93=4.7k/0402** 与 B-1 一致。
- 紧凑 PAD/J1 trim 只改 courtyard/名称，**焊盘、孔径、编号、J1 1–22 pin 映射和网络均未变**；PAD NPTH 保留；courtyard 完整包住 PTH+NPTH+0.3mm。
- `E_方案决策.md` 已记录 34×52 偏差、45 TP、删 4 件、7 个 1µF 0603 保留（含 C81 绝不降 0402）。

**建议：以 SHA-256 `628893fb0ccd10e3ab4bfe79ec5d7823cd4d432f579200d2b5240f42f7a08fc7` 冻结 E 网表，作为 34×52 最终布局的唯一电气基准。** 若要在冻结前清理下面“非电性文字字段”（23 个 Description 等），则必须重导网表并更新 SHA（电性 diff 应为 0）；否则可将文字清理作为投板前一次性收尾。

### 0.2 34×52 最终板/布局冻结：尚未就绪（不是 E 网表问题）

截至 05:09，`E_pcb` 的 34×52/295 件/45 TP/139 网口径正确，但**最终布局/布线/DRC 还不能冻结**：

- 4L 自动布线 pass1：399 未连接（起始 597）、52 个网络有走线；回导 DRC 有 **4 个 `copper_edge_clearance` error**（0.2618–0.2696mm < 0.30mm）。
- 6L 试验板 pass1：368 未连接、67 个网络有走线；回导 DRC 有 **3 个 `track_width` error**（0.10/0.12mm < 0.15mm，EN_SV）；且 6L 仅为可行性试验板，**正式 6 层叠层/阻抗/制板参数未冻结**。
- 二者仍有 199 `silk_overlap` + 199 `silk_over_copper` + 42 `silk_edge_clearance` 警告；PAD1/PAD3 的丝印/位号/文字越出板边（焊盘与 courtyard 仍在板内）。
- 4L 还是 6L/手工布线尚未定案；`修复分析/05_34x52_E_final.md` 尚未见到最终版。

上述为 PCB 布局阶段待办，不改变 E 网表；**不应为了等布线而回改 E 网表**。

---

## 1. 统计与一致性

### 1.1 基线口径确认

- 真实项目当前 HEAD 是 `51db6c1`（9f88a7d + 仅新增 `修复分析/E_方案决策.md`）；`9f88a7d` 是父提交，`git diff --stat 9f88a7d HEAD` 只有该决策文档，原理图/网表未变。
- 9f88a7d 受控网表 `原理图/飞镖视觉载板/飞镖视觉载板.net` SHA-256 `e376ae071537f48347299236390c8d5681cbe19afc35ad6667a2f414b3240de6`，**327 位号 / 139 网络 / 770 节点 / 73 TP**；与 `sch/baseline_E/baseline.net` 语义一致（仅 date/source 不同）。
- 该基线已含 B-1 最终值：**R93=4.7k、C81=1µF（CL10B105KA8NNNC，0603）**。`sch/飞镖视觉载板` 旧审阅版（SHA `16110b8b…`）的 C81=100nF、R93=47k 仅是历史版本，E 未以它为基线；本次比较用 9f88a7d。

### 1.2 E 网表结果

| 项目 | 9f88a7d | E | 结论 |
|---|---:|---:|---|
| 位号 | 327 | 295 | -32，正好是 4 件 + 28 TP |
| 网络 | 139 | 139 | 无增删 |
| 节点 | 770 | 734 | -36 = D5/D6/R108/R109 各 2 pin + 28 TP |
| TP | 73 | 45 | 73 = keep 45 + remove 28 |
| 网络名集合 | 139 | 139 | 完全一致，无新增/删除 |
| 新增节点 | — | 0 | 无 |

- 删除位号：`D5, D6, R108, R109` + `TP8, TP9, TP11, TP13, TP14, TP15, TP16, TP17, TP20, TP23, TP24, TP25, TP26, TP31, TP32, TP33, TP34, TP46, TP50, TP51, TP55, TP60, TP64, TP68, TP88, TP89, TP90, TP91`；与 `E_support/remove_tp.txt` 完全一致。
- 新增位号：无。
- 网络节点变化仅 31 个网络且全为删除：
  - `3V3_CORE`: -R108.2, -R109.2, -TP68.1
  - `GND`: -D5.2, -D6.2
  - `UART2_TX_PORT`: -D5.1, -R109.1
  - `UART2_RX_PORT`: -D6.1, -R108.1
  - 其余 27 个网络各仅失去 1 个 TP：`5V_BUCK`(TP9)、`5V_IND`(TP31)、`CHG_EN`(TP23)、`Net-(C32-Pad1)`(TP20)、`Net-(Q6-G)`(TP32)、`Net-(Q7-D)`(TP33)、`Net-(Q10-D)`(TP34)、`Net-(Q13-D)`(TP13)、`Net-(Q13-G)`(TP15)、`Net-(Q14-D)`(TP14)、`Net-(Q30-B)`(TP64)、`Net-(R44-Pad2)`(TP46)、`Net-(U1-MID)`(TP26)、`Net-(U1-NTC)`(TP25)、`Net-(U1-VCC)`(TP24)、`Net-(U3-VFB)`(TP17)、`Net-(U4-INA+)`(TP50)、`Net-(U4-INB-)`(TP51)、`Net-(U5-1Y)`(TP60)、`Net-(U5-2B)`(TP55)、`PWM_CONN1..4`(TP88..91)、`SV_BUCK`(TP11)、`USB_EN`(TP8)、`VFB_5V`(TP16)。
  - 未发现任何保留位号增加节点或改变网络。
- 网表：`295 comps / 139 nets / 734 nodes / 45 TP`；另有 17 个 `unconnected-*` 单点网络（与基线相同，非新增）。
- ERC：E 目录 `飞镖视觉载板_ERC.txt`（04:58:55）为 **0 Errors / 0 Warnings**；独立副本 `/usr/bin/kicad-cli sch erc` 于 05:01:45 复跑 **0/0**（默认 4 项忽略检查：单次全局标签、四线交汇、SPICE、封装过滤）。

### 1.3 独立重导网表

- 在 `/tmp/e_review/E_copy`（E 目录的完整副本）用 `/usr/bin/kicad-cli sch export netlist` 重导，结果 295/139/45；与 E `.net` 逐位号（Value/Footprint/全部 fields）及逐网络节点比较 **完全一致**。
- 原始文件 SHA 不同仅因 `source` 路径与 `date`；独立导出 SHA `9e6933be…`，E `.net` SHA `628893fb…`。语义比较为 True。
- E `.kicad_sch` SHA-256：`dc6a99670234ee7d11cffcc36ea9d0225b0c719067c1905eecd12cebabf3ca7c`；E `.net` SHA-256：`628893fb0ccd10e3ab4bfe79ec5d7823cd4d432f579200d2b5240f42f7a08fc7`。

---

## 2. 45 TP 清单、属性、覆盖

- E 的 45 个 TP 集合 = `E_support/keep_tp.txt` = `04b §2.2` 表（逐位号集合相等，均已核对）；基线的 73 TP 正好是 keep 45 ∪ remove 28，无重叠。
- `.kicad_sch` 中 45 个 TP 实例全部满足：`Value = TP`、`Footprint = DartVision:TestPoint_Pad_D1.0mm_small`、`MPN = TestPoint_Pad_D1.0mm_small`（坏项 0 个）；`.net` 中 45 个 TP 的 `footprint` 与 `MPN` 也全部为 small（45/45）。
- 45 个 TP 的原网络未变：逐 TP 与 9f88a7d 比对，无网络差异。
- 网络映射与 `04b §2.2` 逐项一致：

| 组 | 位号（网络） |
|---|---|
| 电源/电池/状态 10 | TP1(B+)、TP2(BAT_SW)、TP10(5V_CORE)、TP12(V_SERVO)、TP18(GND/B−)、TP19(CHG_VIN/VBUS)、TP21(CHG_ACOK)、TP22(CHG_STAT)、TP27(BM)、TP47(ADC_BAT) |
| PWM 4 | TP84(PWM_S1)、TP85(PWM_S2)、TP86(PWM_S3)、TP87(PWM_S4) |
| IMU 10 | TP69(3V3_IMU)、TP70(SPI_SCLK)、TP71(SPI_MOSI)、TP72(SPI_MISO)、TP73(BMI_CS1)、TP74(BMI_CS2)、TP75(ADXL_CS)、TP76(BMI_INT_A)、TP77(BMI_INT_B)、TP78(ADXL_INT1) |
| 4LED 5 | TP36(Net-(LED1-A))、TP37(Net-(LED3-A))、TP38(Net-(U7-LED3))、TP39(Net-(U7-TEST))、TP41(Net-(LED1-K)) |
| cutoff/模式 14 | TP3(AO_GATE)、TP4(AO_SRC)、TP5(BAT_N)、TP6(USB_N)、TP7(OFF_N)、TP52(CUT_UV_N)、TP53(CUT_GOOD_N)、TP56(TRIP)、TP57(ARM_SET_N)、TP61(FB)、TP62(ALLOW)、TP63(V_CUT)、TP65(CUT_RC)、TP66(CUT_R_N) |
| UART 2 | TP79(UART2_TX)、TP80(UART2_RX) |

- 覆盖结论：
  - **IF-04**：VBUS→TP19（CHG_VIN，04b 的 VBUS 映射说明成立；同时保留 TP6 USB_N，04b 的说明一致）、5V_CORE→TP10、V_SERVO→TP12、B+/BM/B−→TP1/TP27/TP18、BAT_SW/ADC→TP2/TP47、GND→TP18、4 PWM→TP84–87、充电状态→TP21/22、IMU→TP69–78、4LED→TP36/37/38/39/41、cutoff 关键节点→TP3–7/52/53/56/57/61–63/65/66。**满足 04b 的 IF-04 最低集合。**
  - **IMU-09**：CS1/CS2→TP73/TP74、SCLK/MOSI/MISO→TP70/71/72、BMI088 INT_A/B→TP76/77、ADXL375 INT1→TP78、3V3_IMU→TP69、GND→TP18。**满足。**
  - **SRV-04**：每路 PWM→TP84–87。**满足**（连接器侧 TP88–91 被删，按 04b 视为冗余，连接器针脚可直接探）。
  - **补充单 TP79/TP80**：保留，TP79=UART2_TX、TP80=UART2_RX（SoC 侧）。
- 已知/已接受取舍：TP50/51/55/60/64、TP13–15、TP68（3V3_CORE）、TP88–91 被删；深度失效/连接器侧可探性下降；部分 TP 可能位于核心板投影下。均在 04b/决策中记录，非本次新发现。

---

## 3. 0402 转换与保留 0603

### 3.1 清单与数量

- 9f88a7d 共有 **146 个 0603 R/C**（94 个 `R_0603` + 52 个 `C_0603`）。
- E 实际：**137 个转换 = 92 R + 45 C**；删除 R108/R109（2 个 R）；保留 7 个 1µF 0603 电容（52−7=45 C）。
- `E_support/0402_map.csv` 在复核开始时为 139 行（含 R108/R109）；**05:02 已更新为 137 行（92 R + 45 C），不再含 R108/R109**，与 E 网表完全一致；`e_overrides.json` 现仅 45 个 TP→small。`E_support/README.md` 同步改为 137/7。
- 逐位号核对：E 中 137 个 0402 R/C 与 map 的 137 个 ref 集合相等；每个 map 旧封装=基线 0603，新封装=E 的 0402；**0 个漏转、0 个多转**。
- 其他 0603 器件未动：FB1（0603 电感）、LED1–LED4（0603 LED）。1206 电阻 R63/R66/R69/R72（270Ω）和 1206/0805/1210 电容本来就不是 0603，未转 0402。

### 3.2 Footprint / MPN / Value

- Footprint：92 个 `R_0603_1608Metric → R_0402_1005Metric`；45 个 `C_0603_1608Metric → C_0402_1005Metric`。
- MPN：137 个全部改为 0402 料号，**0 个保留 0603 MPN、0 个 0402/0603 错配**：
  - 电阻：74 个 `RC0402FR-07…`（Yageo 1% 0402）+ 18 个 `RT0402BRD07…`（Yageo 0.1% 0402）。
  - 电容：37 个 `CL05B104KB5NNNC`(100nF 50V X7R 0402) + 4 个 `CL05B102KB5NNNC`(1nF 50V) + 2 个 `CL05B103KB5NNNC`(10nF 50V) + 1 个 `CL05C221JB5NNNC`(220pF 50V C0G) + 1 个 `CL05C470JB5NNNC`(47pF 50V C0G)。
  - 逐一核对 Value→MPN 映射：无同一 Value 对应矛盾料号，无同一 MPN 对应多个 Value；10k 同时存在 1% (RC0402FR-0710KL) 与 0.1% (RT0402BRD0710K0L) 属基线精度区分，正确。
- 代表性料号已外部核对（非全部逐料查库存）：RC0402FR-074K7L（Yageo 4.7k 1% 1/16W 0402）、CL05B104KB5NNNC（Samsung 100nF 50V X7R 0402）、CL05C221JB5NNNC（220pF 50V C0G 0402）、Yageo RT 系列 0402 0.1% 均真实存在；其余 RT0402BRD… 均符合该系列命名且阻值在 1Ω–1.5MΩ 范围内。**结论：未发现假料号/错配；但 LCSC 采购码仍待补（见 §5）。**
- **Value 未变**：所有 295 个保留位号相对 9f88a7d 的 Value 逐一相同（含 R93=4.7k、C81=1uF）。

### 3.3 7 个 0603 保留电容 / C81 / R93

| 位号 | E Value | E Footprint | E MPN | 结论 |
|---|---|---|---|---|
| C33 C39 C44 C56 C70 C76 C81 | 1uF | `C_0603_1608Metric` | `CL10B105KA8NNNC`（0603 X7R 25V 1µF） | 7 个全部保留 0603；E 中 0603 电容仅此 7 个 |
| R93 | 4.7k | `R_0402_1005Metric` | `RC0402FR-074K7L`（1%） | 值保持 4.7k，转 0402 |
| C81 网络 | AO_GATE–B+ | | | 25V 额定对 B+ 最高 8.4V 约 3× 余量；保留 0603 符合 B-1/决策 |

- C81 说明字段：`1uF 25V X7R 0603 Q1 gate-source soft-start; with R93=4.7k…`，与 B-1 一致；C81 未降 0402。
- R93 0402 功耗粗算：最坏 (8.4V−~0.6V)/4.7k≈1.66mA，P≈13mW，远低于 0402 62.5mW；无降额问题。
- 7 个 1µF 电容的 MPN 均为 `CL10B105KA8NNNC`（25V X7R 0603），未误换 0402 或低压料号。

---

## 4. 紧凑封装与符号/焊盘一致性

### 4.1 Footprint 实测（pcbnew 10.0.9 回读）

| Footprint | 焊盘/孔 | Courtyard | 结论 |
|---|---|---|---|
| `BATT_PAD_MAIN_2xPTH_compact`（PAD1/PAD2） | 2×PTH 1/2（4.5mm 盘 / 2.2mm 孔，±3.81mm）+ 2×NPTH 1.5mm（±3.81,+3.8）；与旧版完全相同 | 12.72×7.40（93.93mm²）；包住全部 PTH+NPTH 外框+0.3mm；旧 164.74mm² | 焊盘/孔未变；NPTH 保留；courtyard 未切焊盘 |
| `BATT_PAD_BM_1xPTH_compact`（PAD3） | 1×PTH 1（3.0mm 盘 / 1.5mm 孔）+ 1×NPTH 1.0mm（0,+3.0）；与旧版相同 | 3.60×5.60（20.07mm²）；包住 PTH+NPTH+0.3mm；旧 29.89mm² | 同上 |
| `PicoMini_2x11_P2.54_Row17.78mm_trim`（J1） | **22×PTH**，编号 1–22；2.54mm 间距、±8.89mm 两排、1.7mm 盘/1.0mm 孔；位置/尺寸/钻孔与旧版逐一相同 | 两排各约 2.10×27.50mm，合计 114.91mm²（含线宽外框 27.59×19.92）；行边距 0.2mm（盘外 9.74→9.94；y 13.55→13.75）；旧整块 640.41mm² | 焊盘未变；courtyard 仅裁剪 |
| `TestPoint_Pad_D1.0mm_small`（45 TP） | 1×SMD 1.0mm 焊盘，1 pin | 1.29×1.29（1.416mm²） | 1 pin 对 1 pad |

- 三份新 footprint 已在 E 副本 `DartVision.pretty` 中（04:57），`DartVision` 库在 fp-lib-table 中已存在；`E_support` 的三份文件与 E 副本仅 UUID 不同，几何内容一致（README 的“逐字节一致”表述不准确，属文档小瑕疵）。
- J1/PAD 的 `Value`/`Reference`/丝印未改；仅 courtyard（及 footprint 名/UUID）变化。J1 trim 的两排 courtyard 允许中间区域放低矮件，符合 04b/决策；核心板投影下低矮约束由布局策略负责。

### 4.2 符号引脚 ↔ 封装 pad / 网络

- 用 E 网表 295 个位号的全部节点对 `E_pcb` 板（由 E 网表建板）逐一核对：
  - 网表 pin 在 footprint 中缺失：**0**。
  - 编号 pad 涉及网络与网表不一致：仅 J8 的 2 个 `MP` 固定焊盘（无网络，额外 pad，属既有的 “J8 MP 建议接 GND/固定铜皮” 未关闭项，非 E 新增）。
  - 额外编号 pad：仅 J8 的 `MP`×2；SW3 的 4 个焊盘复用 1/2 编号（既有无源件特性）；无其他异常。
  - 空编号 pad 共 9 个 = PAD1 2×NPTH + PAD2 2×NPTH + PAD3 1×NPTH + D8 2×paste-only + U19 2×paste-only，均为既有/封装固定焊盘（J8 的 MP 是编号 “MP”，SW3 是 1/1/2/2 复用编号），不影响网表。
- PAD1/PAD2：符号 `DartVision:BATT_PAD_MAIN` 有 pin 1、2，**两 pin 同网**（PAD1 的 pin1 与 pin2 均=B+；PAD2 的 pin1 与 pin2 均=GND），footprint pad 1/2 同网一致；PAD3：符号 pin 1，footprint pad 1=BM。
- J1：22 个 pin ↔ 22 个 pad，pin 1–22 网络与基线完全相同（1=5V_CORE、2=GND、3=3V3_CORE、4=UART2_TX、5=UART2_RX、6=BMI_CS1、7=SPI_SCLK、8=SPI_MOSI、9=SPI_MISO、10=BMI_CS2、11=ADXL_CS、12=BMI_INT_A、13=BMI_INT_B、14=PWM_S1、15=ADXL_INT1、16=PWM_S2、17=PWM_S3、18=PWM_S4、19=ADC_BAT、20=NC、21=GND、22=NC）。
- TP：1 pin ↔ 1 pad，网络未变。

---

## 5. 决策、BOM 与文档一致性

### 5.1 决策文件

`修复分析/E_方案决策.md`（commit 51db6c1）已记录：

- 34×52 相对 30×50 的 **书面偏差**（宽 +4、长 +2）、以及“不是已满足 30×50、需用户确认”的风险；
- 45 TP、删 28 TP；删 D5/D6/R108/R109；7 个 1µF/25V 0603（C33/C39/C44/C56/C70/C76/C81）保留，C81 绝不降 0402；C81=1µF/25V、R93=4.7k；紧凑 PAD、J1 trim、TP small；
- UART TX/RX 失去外部 ESD/上拉、Pin4 5V 保护保留的已知取舍；4 层可能不足、需 6 层/手工的风险。
- 结论：决策记录符合要求。

### 5.2 BOM 当前状态（复核期间已重建）

- `E` 目录 `飞镖视觉载板_BOM.csv` 于 **05:08 重建**，SHA-256 `d6fe727636d9829661a710786ef8ae0122ef769a8c9b55c11f3a1d5af55011f2`。
- 与 E 网表逐位号核对：**295 refs（唯一 295）、92 数据行、Qty 合计 296（J1 Qty=2）、45 TP、0 行字段不一致（Value/MPN/Footprint/Manufacturer 全部匹配）、无 D5/D6/R108/R109/删除 TP**。
- 关键行：C33/C39/C44/C56/C70/C76/C81 → 1uF / CL10B105KA8NNNC / `C_0603_1608Metric` / Qty 7 / LCSC C29936；R93 → 4.7k / RC0402FR-074K7L / `R_0402_1005Metric`（并入 R20/R59/R60/R61/R84/R89/R93/R94/R95 组，Qty 9）；TP 组 Qty 45、small；J1 Qty 2；DNP=D4/C79。
- BOM 的 Description/Rating 未再出现 0402 行写 0603 的旧文字。
- **BOM 待办**：LCSC 待核 **56 行 / 185 位号**；其中 **136 个新转 0402 的 R/C 位号**无 LCSC 码（仅 DNP 的 C79 有 LCSC=DNP）；R93 所在 4.7k 组也为“待核（采购前补）”。基线待核为 36 行/67 位号，0402 转换后扩大；采购前必须补齐或由采购映射，不能当作已可采购。

### 5.3 原理图字段不一致（非电性）

- **23 个 0402 R/C 的 `Description` 仍写 0603**：C61、C62、C66、C67、C68、C69、C71、C72、C73、C74、C75、C77、C78、C79、C80、R24、R25、R36、R37、R93、R104、R113、R114。
- **R93 的 Description 仍写 `C81=470nF`**（且写 0603），与 B-1 最终 C81=1µF 不一致；C81 的 Description 正常。
- BOM 已按正确文字重建；不一致只在 `.kicad_sch` / E `.net` 的 Description 字段。若在冻结前修正，需重导网表，SHA 会变；建议与图面文字一起一次性收尾。
- 其余字段：Value/Footprint/MPN/Manufacturer 均与 BOM 一致；无缺失 MPN。

### 5.4 图面/文档旧说明

- `.kicad_sch` 内**没有** `30×50 待决` 或 `327` 的文字说明（仅有 23 条文本：分区标题、符号说明等）。
- 但 6 条分区标题仍列已删 TP：
  - `CUTOFF_U5`：TP55/56/60/61（应只剩 TP56/61）
  - `ADC`：TP46/47（应 TP47）
  - `CUTOFF_UV`：TP50~53,63（应 TP52/53/63）
  - `CORE`：TP68/70/71/72/79/80（应 TP69/70/71/72/79/80）
  - `PWM_CONN`：TP88..91（应 TP84–87 或删除该句）
  - `CHARGER_STATUS`：TP21~23（应 TP21/22）
- E 目录 `原理图说明.md`（04:43，SHA `ea7d5c7a…`）仍是 327/30×50 旧说明：开头仍写“30×50 与 327 件冲突待用户决策，PCB 布局未开始”，§1.1 仍列 327 位号/旧 SHA。
- `飞镖视觉载板.pdf` 与 `_预览-1.png` 仍是 04:43 的旧导出（E 改图 04:58 之后未重导）；应等 D-13/文字收尾后重导，并同步说明/需求单/补充单/04b 中的 30×50 待决表述为“34×52 E 决策（偏差待用户确认）”。
- `04b_pcb_30x50_final.md` 仍保留旧计数：“146 个 0603 R/C 全部→0402”“6 个 1µF 保留”，与最终 E（137 个转换、7 个保留）不一致；§2.4 的 front/back 157/138 也与当前 E_pcb 207/88（295 总数）不同。建议在 04b 加 E2 口径注记或引用决策文件，不要把 146/6/157/138 当作最终值。
- 补充需求单 §2/§4.1 仍把 D5/D6 ESD、R108/R109 4.7k 上拉写成“已定方案”的一部分；04b 与决策称“补充单明确 ESD/上拉按空间和成本评审”，该表述实际来自 `审阅记录/逐区审阅/core.md` 对补充单的转述，补充单正文并未明确“可评审取消”。这是**偏差追溯文档不一致**：建议在补充单/决策中补充“E 方案删除 D5/D6/R108/R109 的偏差及用户授权”，否则后续审计会认为误删。
- `DartVision.kicad_sym` 的默认 Footprint 仍是旧值：`BATT_PAD_MAIN`→`BATT_PAD_MAIN_2xPTH`、`BATT_PAD_BM`→`BATT_PAD_BM_1xPTH`、`CORE22`→`PicoMini_…`（非 `_trim`）。本板实例均已 override，不影响网表/板；但库默认值未同步，建议更新以免下次复用出错。
- `E_support/README.md` 小瑕疵：“MPN 不在 KiCad 网表中”不成立（MPN 在网表 fields 中，已逐位号核对）；三份 footprint 与 E 副本 UUID 不同，非逐字节一致。不影响结论。
- 既有未关闭项（非 E 引入，继续挂账）：J8 的 MP 固定焊盘未接 GND/铜皮（现为空网）；U17 的 5V 口 ESD 残余；J8/J9/PAD/3D/线束/首件；15V/OVP 等样机项；详见需求单/补充单。E 未改变这些电路。

---

## 6. 34×52 板与 04b E 口径

- `E_pcb/dartvision_34x52_E.kicad_pcb`（05:00）：**34×52mm、4 层、295 footprints、45 TP、139 网（+1 空网）、736 引脚**；front 207 / back 88；C81=1µF/0603、R93=4.7k/0402；J1 trim 22 pins；PAD1/2/3 compact；无 D5/D6/R108/R109；与 E 网表、04b 的 E 口径（295/139/45 TP/34×52）一致。
- 与 04b §2.4 的旧放置（front 157/back 138）不同属布局策略差异，非口径冲突；最终报告需刷新。
- 独立 DRC（05:09 对当前 4L 板副本）与 `drc_routed.json` 一致：**495 违规 = 199 silk_overlap + 199 silk_over_copper + 42 silk_edge_clearance + 51 lib_footprint_issues + 4 copper_edge_clearance（error）**；**399 未连接**。51 个 lib 警告是因为在 `/tmp` 运行 DRC 时没有带 `DartVision` 的 fp-lib-table（板内 TP/J1/PAD 引用该库），不是封装缺失。
- 6L 试验板（05:08）：1016 tracks / 97 vias / 368 未连接；`drc_routed_6L.json`（05:09）：494 违规 = 同上 silk/lib 类 + **3 track_width error**（EN_SV，0.10/0.12mm < 0.15mm 约束）。6L 叠层未冻结，仅可行性。
- PAD1/PAD3 丝印越板边：PAD1 在背面、放置 (5.2,10.37) 90°，其丝印/位号包络 x≈−0.375（焊盘/courtyard 仍在 x≥0.305）；PAD3 在正面、放置 (2.15,33.01)，丝印 x≈−0.125（courtyard x≥0.305）。焊盘/孔/courtyard 均在板内，仅丝印/文字越出；需移入或裁切。
- 结论：34×52 E 口径正确；**最终板/布局未达冻结条件**（4L 399 未连接 + 4 edge 错误，6L 368 未连接 + 3 width 错误，silk 警告，6L 叠层/层数未定）。这是后续 PCB 任务，不是 E 网表问题。

---

## 7. 关键风险逐项核查（用户点名项）

| 检查项 | 结论 | 证据 |
|---|---|---|
| 删除 D5/D6/R108/R109 是否影响 UART Pin4 5V/防反灌 | **不影响**。J8.4=UART_5V；5V_CORE→F1→UART_5V_IN→U17(LM66100)→UART_5V→J8.4；D8/C69/C70/C71、R106/R107 均保留，相关网络节点未变。被删的是 TX/RX 连接器侧 ESD（D5/D6）与 4.7k 上拉（R108/R109）。 | E 网表节点；U17/F1/D8/C69–C71/R106/R107 全部存在；`UART2_TX/RX`、`UART2_TX/RX_PORT` 除删除节点外不变 |
| 是否误删必须防护 | **未发现误删 MUST 防护**。U17/F1/D8/C69–C71、U12–U15/R110–R112/C67/C68、U16/R63/R66/R69/R72/C72–C75、J9/C65/C66、所有电源/充电/OVP/cutoff/Q1/Q2/U6/SW1 均保留；D4/C79 DNP 保留。D5/D6/R108/R109 属 04b 的可选 UART 防护。 | 逐个保留位号存在性+网络对比；决策文件 |
| 0402 MPN 是否真实/错误 | 137 个全部换 0402 系列料号；Value↔MPN 一一对应无矛盾；0 个残留 0603 MPN；代表性料号外部可查（RC0402FR-074K7L、CL05B104KB5NNNC、CL05C221JB5NNNC、Yageo RT 0402 0.1%）。**未逐一核实全部料号的生命周期/库存**；LCSC 136 个 0402 位号待核。 | §3；BOM 行 |
| TP 数量/覆盖 | 45 个，与 04b §2.2 逐位号一致；IF-04/IMU-09/SRV-04/TP79/TP80 覆盖成立。深度诊断 TP（TP50/51/55/60/64/TP13–15/TP68/TP88–91）已删，属决策接受的取舍。 | §2；需求单 IF-04/IMU-09/SRV-04 原文 |
| C81 降额 | C81 保留 0603 X7R **25V/1µF**（CL10B105KA8NNNC），B+ 最高 8.4V → 约 3× 电压余量；未降 0402。R93 4.7k 0402 1% 功耗约 13mW（<62.5mW），可接受。 | §3.3；C81 Description/MPN |
| 紧凑 PAD 焊盘/孔是否合理 | 主 PAD：4.5mm 盘/2.2mm 孔、7.62mm 间距、2×1.5mm NPTH 应力释放；BM：3.0mm 盘/1.5mm 孔、1.0mm NPTH；与旧版焊盘/孔完全一致，仅 courtyard 收紧；孔/盘/间距满足≥5A 主回路（主 PAD）与 ≤50mA BM。 | pcbnew 回读；§4 |
| J1 trim 是否改变焊盘 | **没有改变**：22 个 PTH 焊盘、编号 1–22、位置/尺寸/1.0mm 钻孔与旧版完全一致；仅 courtyard 改为两排（114.91mm²，0.2mm 行边距）。 | pcbnew 回读；§4.1 |

---

## 8. 按严重度发现清单

### A. 阻断（E 网表/电性）

- **无。**

### B. 阻断“最终 34×52 板/布局冻结”（不阻断 E 网表）

1. 4L 布线 pass1 仍有 **399 未连接**；回导 DRC **4 个 `copper_edge_clearance` error**（SPI_SCLK 过孔 0.2696mm、U3-VBST 走线 0.2618mm，约束 0.30mm）。
2. 6L 可行性 pass1 仍有 **368 未连接**；3 个 `track_width` error（EN_SV 0.10/0.12mm < 0.15mm）；6L 正式叠层未冻结。
3. 4L/6L 均有 199 silk_overlap、199 silk_over_copper、42 silk_edge_clearance 警告；PAD1/PAD3 丝印/位号越板边（0.125–0.375mm）。
4. 6L/4L 选择与最终布线策略未定；`05_34x52_E_final.md` 尚未见。**结论：34×52 布局可继续推进，但最终板冻结前必须清掉以上项。**

### C. 重要（不阻断 E 网表，投板/文档/BOM 前收尾）

1. `.kicad_sch`/`.net` 的 23 个 0402 位号 Description 仍写 0603；R93 Description 仍写 C81=470nF；清理会改变网表 SHA。
2. 6 条分区标题仍列已删 TP（§5.4）。
3. E 目录 `原理图说明.md` 仍为 327/30×50 旧说明；PDF/PNG 仍为改图前导出（04:43）。
4. `04b` 旧计数（146/6、157/138）与最终 E（137/7、当前 207/88）不一致；补充单仍把 D5/D6/R108/R109 列为已定，偏差追溯不完整。
5. BOM LCSC 待核 56 行/185 位号，其中 136 个新 0402 R/C 无 LCSC 码（R93 组也待核）；采购前必须补齐。
6. `DartVision.kicad_sym` 默认 Footprint 仍为旧封装名（本板实例正确 override）。

### D. 低/说明

1. 51 个 `lib_footprint_issues` 是临时 DRC 环境缺 DartVision fp-lib-table 所致；最终 DRC 应在项目内带库运行。
2. `E_support/README.md` 的“MPN 不在 KiCad 网表中”不准确；三份 footprint 与 E 副本 UUID 不同（几何一致）。
3. J8 MP 固定焊盘未接 GND/铜皮（既有未关闭项，非 E 引入）。
4. 04b §2.4 的 front/back 157/138 与当前 207/88 不同，属布局策略变化，需在最终报告刷新。

---

## 9. 待办（按建议顺序）

1. **冻结 E 网表**：以 SHA-256 `628893fb…` 作为 34×52 唯一电气基准；后续若改文字字段（Description/图面标题），必须重导并逐网复核（电性 diff 必须为 0），同步更新 SHA/报告/E_pcb build report。
2. **BOM/采购**：补齐 56 行/185 位号 LCSC 码（优先 136 个 0402 R/C，含 R93 4.7k 0402、R106/R107 33Ω 等）；核对 0402 料号生命周期/库存；保留 C81 1µF/25V 0603（C29936）。
3. **文档/图面**：更新 `原理图说明.md`、需求单/补充单、04b 的 30×50 待决与 146/6 表述为 34×52 E 决策（标注偏差待用户确认）；补充 D5/D6/R108/R109 取消的偏差记录；修正 6 条分区标题 TP 列表；重导 PDF/PNG（建议 D-13/文字收尾后）。
4. **库**：同步 DartVision 符号默认 Footprint 到 compact/trim；更新 E_support README 的小错误。
5. **布局/冻结**：确定 4L 还是 6L/手工；完成剩余 399/368 个连接；清除 4 个 edge clearance/3 个 track_width error 与 silk 警告；移入/裁切 PAD1/PAD3 越边丝印；在带 DartVision fp-lib-table 的项目中做最终 DRC；输出 `05_34x52_E_final.md`。
6. **样机/3D（既有）**：J8/J9/PAD/SW1 3D 与插拔、线束、电池应力释放、J8 首件 XH1.25 兼容性、U17 ESD 首测、C81/R93 软启动实测、cutoff EOL/FI、3–5 台 FI 等（详见需求单附录 F / 补充单 §4.2）。

---

## 10. 复现命令（只读/临时副本）

```bash
# E 网表哈希
sha256sum "/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板_E/飞镖视觉载板.net"
# 基线（9f88a7d 受控网表）
cd "/home/lou/文档/RV1103载板"
git show 9f88a7d:"原理图/飞镖视觉载板/飞镖视觉载板.net" | sha256sum

# 独立 ERC（在 /tmp 副本）
cp -a "/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板_E/." /tmp/e_review/E_copy/
cd /tmp/e_review/E_copy
/usr/bin/kicad-cli sch erc -o /tmp/e_review/erc_independent.txt "飞镖视觉载板.kicad_sch"
/usr/bin/kicad-cli sch export netlist -o /tmp/e_review/net_independent.net "飞镖视觉载板.kicad_sch"
# 语义比较 E.net vs net_independent.net（295/139/45，字段/节点一致）

# 板级独立 DRC（在 /tmp 副本）
mkdir -p /tmp/e_review/board
cp "/home/lou/文档/RV1103载板_工作区/E_pcb/dartvision_34x52_E.kicad_pcb" \
   "/home/lou/文档/RV1103载板_工作区/E_pcb/dartvision_34x52_E.kicad_pro" /tmp/e_review/board/
cd /tmp/e_review/board
/usr/bin/kicad-cli pcb drc --format json --severity-all -o /tmp/e_review/drc_independent.json dartvision_34x52_E.kicad_pcb
# 结果：495 violations（含 4 copper_edge_clearance error）、399 unconnected
```

外部料号代表核对（web_search 结果，非逐料）：
- [RC0402FR-074K7L — DigiKey](https://www.digikey.sg/en/products/detail/yageo/RC0402FR-074K7L/2827563)
- [CL05B104KB5NNNC — TME](https://www.tme.eu/cn/zh/details/cl05b104kb5nnnc/mlcc-smd-dian-rong-qi/samsung/)
- [CL05C221JB5NNNC — ickey](https://www.ickey.cn/brand/samsung-020101-5622-250.html)
- [Yageo RT Series — DigiKey](https://www.digikey.no/en/product-highlight/y/yageo/rt-series-thin-film-chip-resistors)

---

## 11. 最终判定

- **E 网表/原理图：可冻结**（电性无阻断；ERC 0/0；独立重导一致；与决策/04b §2.2/ E_support 清单一致）。冻结 SHA-256：`628893fb0ccd10e3ab4bfe79ec5d7823cd4d432f579200d2b5240f42f7a08fc7`。
- **可进入 34×52 最终布局**；**但 34×52 最终板/布局目前不能冻结**：4L 399 未连接 + 4 个 edge clearance error，6L 368 未连接 + 3 个 track width error，6L 叠层未定，silk 未清。
- 投板前收尾：BOM LCSC（136 个 0402 R/C）、原理图 Description、6 条分区标题、原理图说明/PDF/PNG、04b/补充单偏差记录、库默认封装；这些不改变电性，但影响文档/BOM 可追溯性和采购。
- 未发现需要改位号/网络才能冻结 E 网表的问题；若后续为文字字段修改网表，须重导并确认电性 diff=0、更新 SHA。

---

## 12. 追加复核（05:21 文字清理后）

- 复核时间：2026-12-21 05:25（Asia/Shanghai）；只读复核，未改被审文件。
- 新文件 SHA-256：
  - E `.kicad_sch` `809a020a0361b7a31a9d8f84c7fc8ac62076a094f2f891d35d8267e3504ea0ee`
  - E `.net` **`f1c95ff45d2aef45bc828381986f4127761003b2be2c5ccea54941976757c729`**（与 Lead 提供一致）
  - E `_ERC.txt` `42c96be41592be81562482fcce42842f28a262f05b6b2c01a6516278e2e723ec`（05:21:15，0 Errors / 0 Warnings）
  - E BOM 仍为 `d6fe727636d9829661a710786ef8ae0122ef769a8c9b55c11f3a1d5af55011f2`（内容未变）

### 12.1 结论

- **指定的文字清理已关闭**：23 个 0402 位号 Description 的 `0603→0402`、R93 的 `0603→0402` 与 `C81=470nF→1uF`、6 条分区标题删去已删 TP，均逐项核实通过；`.kicad_sch` 中已无 0402 位号写 0603、无 470nF、无已删 TP 引用。
- **新 E 网表仍可冻结，可进入 34×52 最终布局**：新旧网表比较，**只有 23 个位号的 Description 字段变化**；295 位号 / 139 网络 / 734 节点 / 45 TP、全部 Value、Footprint、MPN、网络节点均未变；ERC 0/0；独立副本重导网表语义一致（`net_new_independent` 与 `E_new.net` 逐位号/逐网络相同；原始 SHA 仅因 source/date 不同）。
- 34×52 布局可继续使用新 SHA `f1c95ff…`；`E_pcb` 板由旧 `628893fb` 建板，但两者**电性等价**（仅 Description 字段不同），**不需要为此次文字修改重做布局/布线/板**。只需更新元数据中的 SHA 引用（见 12.2）。
- **最终 34×52 板/布局冻结仍未就绪**：与 §6/§11 相同——4L 399 未连接 + 4 个 edge clearance error；6L 368 未连接 + 3 个 track width error；silk 警告与 PAD 越边丝印；6L 叠层未冻结。此次文字清理不改变该状态。

### 12.2 仍未关闭/需同步的非电性项（不阻断新网表冻结）

1. **旧 SHA/旧原理图 SHA 引用仍留在多个文件**（需更新为 `f1c95ff…` / `809a020a…` / ERC `42c96be4…`、05:21:15）：
   - `E_support/README.md`（628893fb，4 处）、`E_support/e_plan_summary.json`（2 处）；
   - `E_pcb/README.md`、`E_pcb/e_report.json`、`E_pcb/e_plan.json`（2 处）；
   - `docs_E/飞镖视觉载板_需求单.md`、`docs_E/核心IC选型.md`、`docs_E/3V3_IMU电源核算.md`、`docs_E/原理图说明.md`（仍写 `628893fb…`、`dc6a9967…`、ERC 04:58:55）。
   - 建议：若正式宣布冻结 `f1c95ff…`，同步这些引用；并把 `E_pcb` 的报告注明“建板时为 628893fb，05:21 仅 23 个 Description 字段变化，电性等价”，避免审计时误以为板与网表不一致。不需要重建板。
2. **E 工作副本的 `原理图说明.md` 仍是旧 327/30×50（04:43）**，`飞镖视觉载板.pdf` / `_预览-1.png` 仍是 04:43 旧导出；`docs_E/原理图说明.md` 虽已更新为 E 版，但未同步进 `sch/飞镖视觉载板_E/`。冻结交付包前应替换说明并从 05:21 原理图重导 PDF/PNG（不影响电性/布局）。
3. **BOM 校验计数不一致（小）**：`bom_E/verify_report.txt` 实际为 **133 passed / 0 failed**（`grep -c '^PASS'`=133，文件尾亦为 133），而 `docs_E` 与 Lead 消息写“132 项”。请统一为 133（或说明 132 的口径）。
4. **`docs_E` 中少量表述已过时**：`原理图说明.md` §2 仍写“分区标题仍为 327 修复版文字”（6 条已修正，其余 D-13 重排仍待做）；多处仍写“`review_E` 待 review-e / 尚未生成”（现已生成并追加本 addendum）。可在下一轮文档同步时一并更新。
5. **真实项目文档仍未同步**：真实项目 `修复分析/04b_pcb_30x50_final.md` 仍是 146/6、157/138 旧计数；真实项目补充需求单正文仍按旧 327 口径列 D5/D6/R108/R109（`docs_E/飞镖视觉载板_补充需求单.md` 已补 E 偏差记录）。若最终交付以 `docs_E` 为准，需明确替换/同步真实项目文档。
6. **仍保留的既有项**：LCSC 待核 56 行/185 位号（136 个 0402 R/C；采购前补）；`DartVision.kicad_sym` 默认 Footprint 仍为旧封装名（本板实例 override 正确）；J8 MP 固定焊盘未接 GND/铜皮（既有）；U17 ESD/样机/3D 等（既有）。

### 12.3 逐项验证结果

| 检查 | 结果 |
|---|---|
| 23 个 0402 位号 Description `0603→0402` | **通过**（新旧网表 diff 仅这些 Description；0402 位号中仍含 0603 的为 0） |
| R93 Description `0603→0402` 且 `C81=470nF→1uF` | **通过**（新旧 diff 显示 470nF 已无） |
| 6 条分区标题删已删 TP | **通过**（CUTOFF_U5 现 TP56/61、ADC 现 TP47、CUTOFF_UV 现 TP52/53/63、CORE 现 TP69/70/71/72/79/80、PWM_CONN 现 TP84..87、CHARGER_STATUS 现 TP21/22；全部 23 条文本扫描无已删 TP 引用） |
| 仍有 0603 的 Description | 仅 4 个保留的 1µF 0603 电容（C39/C70/C76/C81 等）——正确 |
| 网络/Value/Footprint/MPN 是否变化 | **无变化**（新旧网表仅 23 个位号 Description 字段不同；网络节点完全相等） |
| 新网表计数/ERC | 295 位号 / 139 网络 / 734 节点 / 45 TP；ERC 0/0（E 报告 05:21:15；独立副本 05:23:03 重跑 0/0） |
| 独立重导网表 | 与 E `.net` 语义完全一致（295/139/734/45；comps/nets equal） |
| BOM 与新网表 | 内容未变（`d6fe7276…`）；295 refs、0 字段不一致；`bom_E` 校验 133 PASS / 0 FAIL（文档写 132） |
| 新 E 网表冻结/进入 34×52 布局 | **可以**（新 SHA `f1c95ff…`；电性等价于 628893fb） |
| 34×52 最终板冻结 | **仍不可以**（4L/6L 布线/DRC/silk 未清，同 §6/§11） |

**追加判定**：文字清理完成，指定非电性发现关闭；新 E 网表 `f1c95ff45d2aef45bc828381986f4127761003b2be2c5ccea54941976757c729` 可冻结并作为 34×52 最终布局基准。剩余事项仅是将 `E_support`/`E_pcb`/`docs_E` 中的旧 SHA/旧 PDF/旧说明同步更新，以及既有的 LCSC、库默认封装和 PCB 布线/DRC 收尾；**不需要再改 E 网表电性，也不应再为这些文字项重复全量复审**。
