# 飞镖视觉载板修复后全设计电气一致性与回归复审（第二轮）

- 审阅角色：独立复审员（未参与修复实施；不读取/复用 schpatch 结论作为证据）
- 审阅日期：2026-12-21（Asia/Shanghai）
- 基线：`703700a`（真实项目 `原理图/飞镖视觉载板/飞镖视觉载板.net`，与 `sch/飞镖视觉载板_phase0/` 的网表逐节点一致；`baseline/baseline.net` 与 703700a 网表仅 `(source ...)` 路径不同，连通性相同）
- 工作副本：`/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板/`
- 参考：`00_master_plan.md`、`01_power.md`、`02_safety.md`、`03_interface_bom.md`、`04_pcb_tooling.md`（03:33 新出，见 §0.3）、第一轮 `逐区审阅/` 20 份、需求单与补充需求单
- 方法：`kicad-cli` 10.0.9 独立复跑 ERC、独立重导网表；Python 解析新旧网表与 `.kicad_sch`；逐网/逐节点比较；自定义符号/封装、引脚定义、网表字段、BOM 候选三方交叉核对；外部数据手册核对关键新 IC。
- 只读声明：未修改工作副本、真实项目、需求文件或库；仅写入本报告；未 commit。所有临时运行在 `/tmp/rv2/`。

---

## 0. 结论（先给结论）

### 0.1 三句话结论

1. **电气一致性复审通过：未发现新的电气阻断。** 当前工作副本为 **327 位号 / 139 网络 / 73 TP**；相对 124 网络基线 **新增 43、删除 5** 位号；**新增 31、删除 16、改节点 24** 个网全部可由主计划解释；没有旧信号网被错误并入 GND/电源；独立 ERC **0 Errors / 0 Warnings**；独立重导网表与工作副本网表逐字段逐节点一致。另有两个**非网表错误的重要缺口**需处理：J8 Pin4 5V 的 ESD 钳位（D8 Vcl≈14V）高于 U17 LM66100 的 6V 绝对最大；TP36/37/41 的 Description 仍把混合 A/K 节点写成“anode/common cathode”。详见 §7.2。
2. **电气网表可以冻结作为 layout 基线；但“现在签发正式原理图冻结版”不可以。** 当前工作副本内的 **BOM.csv / PDF / 预览 PNG / 原理图说明.md 仍是修复前版本**；**D-13 20 区图面未整理**（新增件集中放在 A2 右侧临时列，部分超出图框）；需求单未同步新阈值/口径；BAT 档 USB 物理互锁（PWR-03 结构 MUST）未做，02 报告明确“未完成前不得签核/量产”。
3. **进入 layout 还有一个独立的非电气前置决策：30×50 与 327 件不相容。** 03:33 产出的 `04_pcb_tooling.md` 用实际网表/实际封装评估，A/B/C/D 四种场景均放不进 30×50（A 场景严格下界 3101.12 mm² > 3000 mm²；最激进 D 场景最小可行板仍约 1740 mm²）。若 Lead 决定放宽板尺寸并保留 327 位号，当前网表（SHA-256 `16110b8b...`）可作为冻结基线；若决定在 30×50 下削减位号/改封装，则会改变网表，必须先改图再冻结。

### 0.2 冻结建议（供 Lead 决策）

| 问题 | 建议 |
|---|---|
| 电气设计是否可签“无阻断”？ | **可以**。但残留项见 §7.2，需样机验证或书面风险接受，不等于“全部高优先级已关闭” |
| 能否冻结**电气网表**进入 layout？ | **有条件可以**。条件：Lead 确认 30×50/结构/位号决策；接受/安排 §7.2 中的残余项（含 J8.4 ESD/U17 首测或加固、5V_CORE/5V_SERVO 环路验证等）；固定网表 SHA |
| 能否现在签发**正式原理图冻结版/投板**？ | **不建议**。必须先完成：BOM 替换（候选已存在，见 §8.2）、PDF/PNG/说明重导、需求/偏差/风险接受落盘、D-13 重排、BAT/USB 互锁与 3D/装配、ERC 忽略项处理 |
| 现在直接进 30×50 layout？ | **不建议**。`04` 报告已证明 327 件在 30×50 无合法放置；先做尺寸/结构/位号决策，避免 layout 返工 |

### 0.3 严重度发现（区分电气 / 非电气）

| 级别 | 分类 | 发现 | 影响 |
|---|---|---|---|
| 高 | 发布控制（非电气） | 工作副本 BOM/PDF/PNG/说明仍是修复前版本；BOM 仍含 J2/J3、Q20/R82/R14、旧 U11/TL431、旧 SW1 SK-23D02、C61=100nF、R12=54.9k 等 | 若按工作副本现状发布/装配，会装错件、缺新件；**当前工作副本不能作为发布版** |
| 高 | 布局可行性（非电气） | `04_pcb_tooling.md`：327 件在 30×50 下 A/B/C/D 均不可行；最激进 D 场景最小约 1740 mm² | 30×50 MUST 与当前 327 位号方案冲突；Lead 必须决策放宽/削减/改结构；可能反过来改变网表 |
| 高 | 结构安全（非电气） | PWR-03/02 §7.2：BAT 档物理阻止 USB 插入的互锁/挡盖未做；02 报告明确“不可接受，未完成不得签核/量产” | 不阻塞电气网表冻结，但阻塞正式签核/量产；会影响结构/连接器布局 |
| 中 | 需求/文档不一致 | 需求单仍是：U11/U10 为 TL431×2、U10 6.3–6.4V；设计为 U11 比较器+REF3025、U10 6.54V；J1 仍写 PPTC101；BAT-11“默认贴装”；PWR-05 仍强制“最高档≤6.000V”；5V_CORE 0–60°C 口径未写入；J8 由 XH1.25 改为 Molex PicoBlade 未记录 | 正式签核前必须更新需求/补充需求/选型/说明或记录偏差；不是网表电气错误 |
| 中 | 样机/验证残余 | 5V_SERVO C29 470µF 环路、5V_CORE 101µF/有效 66–83µF 环路、cutoff 单点风险接受与 EOL、cutoff-uv 迟滞 0.07V（目标 0.2–0.3V）、5V_CORE 全温 ±3%、D4 DNP 后 ADC 故障无钳位、U1 MP2672A 数据手册/库存、5V/3A 叠加触发 0.48A 预算 | 不阻塞电气网表；需正式接受记录、样机判据和 EOL/FI；详见 §6/§7.2 |
| 中高 | 接口 ESD 鲁棒性（非网表错误） | J8.4 的 5V 输出：F1 在 U17 VIN 侧，不能限制连接器侧 ESD；UART_5V 上 D8 PESD5V0S1BL 的 Vcl≈14V@12A（IEC 61000-4-2 可到 ±30kV），高于 U17 LM66100 的 VOUT/CE 绝对最大 6V（HBM ±2kV、CDM ±500V）；外部 ESD 从 J8.4 进入时 U17 可能承受 >6V 瞬态 | 不是连线错误，是方案/验证缺口；需样机 IEC 61000-4-2 首测、监测 U17 VOUT/CE；若超标加串联阻抗/更低钳位 TVS/更高耐压理想二极管，或书面接受（§7.2-16） |
| 中 | 测试点文本（非电气） | TP36/37/41 的 Description 仍不准确：TP36 网络为 U7.2/LED1.A/LED2.K，却写“LED1/2 anode”；TP37 为 U7.3/LED3.A/LED4.K，却写“LED3/4 anode”；TP41 为 R40.1/LED1.K/LED2.A/LED3.K/LED4.A，却写“common cathode”。TP38 正确。BOM 候选 TP map 仅写“TP36 U7.2 LED1/2…”未给 A/K；03 B-11 未完全关闭 | 不影响网表/功能；需改 3 个 Description 并同步 BOM TP 表/说明，否则测试点说明会误导（§7.2-17） |
| 低 | ERC 卫生 | 打开默认 4 个忽略项：新增 J8/J9 两个 footprint_filter warning；14 个 four-way junction 与基线完全相同（无新增）；无 single_global_label / SPICE 问题 | 非电气；建议改用专用符号或处理过滤规则；four-way 可作为遗留项记录/逐步清理 |
| 低 | 偏差/清理 | U17 的 ST/NC 按 03 报告应接 GND，实际 U17.4/U17.5 悬空（按数据手册 NC 可悬空、ST 为开漏输出；功能可接受）；U17.5 加 NC 标志；U17.4 为 NC 类型无标志 | 不是功能错误；需在 BOM/说明中固定“ST/NC 悬空”，或接 GND 并处理 ERC/重导 |
| 低 | 图面/描述 | 新增件在 20 区外临时列（x≈558.8/580.39，最右 593.09 > 常规图框）；PWM_CONN 标题写“R64/67/70/73 10k”（实为 100k）；部分区标题计数/器件名未更新；U6_OE 网实际名是 `Net-(Q24-D)`；RV1 描述仍写“production calibration required ±1%”；Q1/Q2 符号仍叫 AO4407A；J8/J9 用通用 Conn 符号 | D-13/图面/文档待办；不影响网表电气性 |
| 低 | 采购 | 新 BOM 候选仍有 36 行/67 位号 LCSC=待核（含 U1/U2/U3/U8/U9 等） | 采购前置项；不属电气错误 |

---

## 1. 审阅版本、时间戳与并发说明

审阅期间工作副本在 **03:12:45–03:12:52** 发生过一次并发更新（`飞镖视觉载板.kicad_sch`、`.net`、ERC、`DartVision.kicad_sym`、HX25418 封装；`work_scripts/REPORT.md` 为 03:07 版本）。本报告以 **03:12:52** 状态为准，并在 03:14 用该状态独立重导网表/复跑 ERC；之后到报告落盘前工作副本的 sch/net 未再变化。

| 文件 | 大小/时间 | SHA-256 / 说明 |
|---|---|---|
| `sch/飞镖视觉载板/飞镖视觉载板.kicad_sch` | 1,191,607 B / 03:12:45 | `ac73e950d103190bc09bc26798ee81de6025bce2c40df3d825f11cfceece8c56` |
| `sch/飞镖视觉载板/飞镖视觉载板.net` | 520,188 B / 03:12:52 | `16110b8b4bb06ca44c3153da82faf1b76ee03fcf41740302b7268cb64de1e51d` |
| `sch/飞镖视觉载板/飞镖视觉载板_ERC.txt` | 03:12:52 | 0 Errors / 0 Warnings |
| `sch/飞镖视觉载板/DartVision.kicad_sym` | 03:12 | `15505f06...`（与 `工作区/libs/SHA256SUMS.txt` 一致） |
| `sch/飞镖视觉载板/DartVision.pretty/HX25418-3A_1x03_P2.54mm_Vertical.kicad_mod` | 03:12:35 | `b06b3365...`（与 libs 一致） |
| 基线网表 `703700a`（真实项目 .net） | 443,354 B / 12-20 20:24 | 与 `sch/飞镖视觉载板_phase0/*.net` md5 相同；与 `baseline/baseline.net` 仅 source 路径不同 |
| 工作副本旧 BOM | 27,890 B / 12-20 20:27 | `b079868e...`；与 703700a BOM md5 相同（修复前） |
| 工作副本旧 PDF / PNG / 说明 | PDF 00:39 / PNG 20:24 / 说明 00:38 | 三者均与 703700a 基线 md5 相同（修复前） |
| **外部候选新 BOM** `工作区/bom/飞镖视觉载板_BOM.csv` | 24,871 B / 03:36:49 | `5dcc9427...`；94 数据行 / 327 位号 / Qty 合计 328；未复制进工作副本 |
| `04_pcb_tooling.md`（外部报告，03:33） | 50,446 B | `a1368ed2...`；其 30×50 结论未由本报告独立复算，作为并行证据引用 |

**独立复跑证据**：

- ERC：复制工作副本到 `/tmp/rv2/erc_orig`，`kicad-cli sch erc --severity-all` → **0 Errors / 0 Warnings**；`.kicad_pro` 的 `erc_exclusions` 为空。
- 网表重导：`kicad-cli sch export netlist --format kicadsexpr` 到 `/tmp`；与工作副本 `.net` 比较：327 comps/139 nets、全部 ref、全部网络名、全部节点、Value/Footprint/Description/字段 **零差异**。
- 库：工作副本的 6 个新/改库文件 SHA-256 与 `工作区/libs/SHA256SUMS.txt` 全部一致；旧的 XT30PW-M / SW_2P3T 占位封装已从工作副本删除（但旧符号仍留在 `DartVision.kicad_sym` 未使用，见 §7.3）。
- `04` 报告使用的是同一网表 SHA `16110b8b...`，与本报告一致。

---

## 2. 器件/网络统计与唯一性

| 指标 | 基线 703700a | 修复后 | 结论 |
|---|---:|---:|---|
| 位号数（非电源/非 PWR_FLAG） | 289 | **327** | 289+43−5=327 |
| 网络数 | 124 | **139** | 124+31−16=139 |
| 网表节点数 | 663 | **770** | 与 04 报告一致 |
| TP 数 | 73 | **73** | 集合完全不变；TP95–98 仍缺；无新增 TP |
| 新增位号 | — | **43** | 见 §3 |
| 删除位号 | — | **5** | J2/J3/Q20/R14/R82 |
| DNP 位号 | 0 | **2**（D4、C79） | 与计划一致；D4 旧 BOM 为 DNP=N（待替换） |
| unconnected 网 | 12 | **17** | 删 4（J3.1/J3.3/SW1.7/SW1.8）+ 新增 9（见 §4.4）；ERC 0/0 |
| no_connect 标志 | 12 | **16** | 删 4 + 新增 8（J9.3、SW1.5/6、U13–U16.6、U17.5）；U17.4 是 NC 引脚类型、无标志 |
| 全局 label 实例/唯一名 | 79 / — | **154 / 59** | 无只出现一次；无本地 label |
| 重复位号 | 0 | **0** | — |
| J1 语义 | 1 位号/Qty=2 | **1 位号/Qty=2** | 网表只有 J1 一个 ref；BOM 候选保留 Qty=2；物理件 328 |

- 327 位号已覆盖全部新器件；`PAD1/2/3` 为非采购 PCB 特征；`J1` 仍是 1 个位号（两排 1×11 排母，BOM Qty=2），因此 BOM 物理件数为 **328**。旧 BOM 已是 J1 Qty=2；新 BOM 候选验证 `sum(Qty)=328`。
- 新 BOM 候选独立核对：94 数据行、327 refs、无缺/多/重、`Qty==展开数`（J1=2 例外）、全部 327 位号的 Value/MPN/Manufacturer/Footprint/DNP 与当前网表**零差异**；旧字符串 `J2/J3/Q20/R14/R82/BZT52C1V8/XAL4020-332ME/PPTC101LFBN/SK-23D02` 均不出现。

---

## 3. 新增 43 / 删除 5 位号及属性核对

### 3.1 删除（5）

| 位号 | 原值/封装 | 网络影响 | 计划依据 |
|---|---|---|---|
| J2 | XT30PW-M / DartVision:XT30PW-M | B+ 去 J2.1；GND 去 J2.2 | 补充单 §1；03 §1 |
| J3 | BAL 3P / PinHeader_1x03 | BM 去 J3.2（改 PAD3）；unconnected J3.1/J3.3 删除 | 同上 |
| Q20 | AO3401A / SOT-23 | 5V_CORE 去 Q20.2；旧 Q20-G/Q20-D 删除 | 01 §1.2（改比较器直接驱动） |
| R82 | 2.2k / 0603 | 5V_CORE 去 R82.1；GND 去 R82.2 | 同上 |
| R14 | 10k / 0603 | 5V_BUCK 去 R14.1；GND 去 R14.2 | 01 §1.6（删除 5V_BUCK 遗留泄放） |

### 3.2 新增（43）——属性核对

下表为网表字段（Value / Footprint / MPN / Manufacturer），全部与计划及新 BOM 候选一致；Description 均已在网表中更新，关键偏差另列。

| 组 | 位号 | Value | Footprint | MPN / Manufacturer | 说明 |
|---|---|---|---|---|---|
| 触发 J9 | C65 | 10uF | C_0805_2012Metric | CL21B106KOQNNNE / Samsung | 10uF 16V X7R |
| 触发 J9 | C66 | 100nF | C_0603_1608Metric | CL10B104KB8NNNC / Samsung | 100nF 50V |
| OR/IMU | C67 | 100nF | C_0603_1608Metric | CL10B104KB8NNNC / Samsung | U12 VCC |
| IMU | C68 | 100nF | C_0603_1608Metric | CL10B104KB8NNNC / Samsung | BMI088 VDDIO |
| UART | C69 | 100nF | C_0603_1608Metric | CL10B104KB8NNNC / Samsung | UART_5V_IN |
| UART | C70 | 1uF | C_0603_1608Metric | CL10B105KA8NNNC / Samsung | UART_5V 输出 25V |
| UART | C71 | 100nF | C_0603_1608Metric | CL10B104KB8NNNC / Samsung | UART_5V 输出 |
| PWM | C72–C75 | 100nF | C_0603_1608Metric | CL10B104KB8NNNC / Samsung | 四路 V_SERVO 本地 |
| 5V_IND | C76 | 1uF | C_0603_1608Metric | CL10B105KA8NNNC / Samsung | LDO 输入 |
| OVP/U5/Q1 | C77, C78, C80, C81 | 100nF | C_0603_1608Metric | CL10B104KB8NNNC / Samsung | U11 VCC、U18 VIN、U5 去耦、Q1 G-S |
| 5V_CORE | C79 | 47pF | C_0603_1608Metric | CL10C470JB8NNNC / Samsung | 跨 R12；**DNP** |
| UART ESD | D5, D6 | ESD 5V | D_SOD-882 | PESD5V0F1BL,315 / Nexperia | TX/RX 连接器侧 |
| UART ESD | D8 | ESD 5V | D_SOD-882 | PESD5V0S1BL,315 / Nexperia | Pin4 5V 输出 |
| UART 5V | F1 | PTC 0.25A | Fuse_1206_3216Metric | 1206L025YR / Littelfuse | 0.25A hold / 0.5A trip / 16V |
| UART | J8 | UART DBG | Molex_PicoBlade_53261-0471_1x04-1MP_P1.25mm_Horizontal | 53261-0471 / Molex | Pin1=RXD/Pin2=TXD/Pin3=GND/Pin4=5V |
| 触发 | J9 | TRIG 5V | DartVision:HX25418-3A_1x03_P2.54mm_Vertical | HX25418-3A / HX(红星) | Pin1=GND/Pin2=5V_CORE/Pin3=NC |
| 电池直焊 | PAD1, PAD2 | B+ / B- | DartVision:BATT_PAD_MAIN_2xPTH | PCB pad / - | 每 PAD 2×PTH 2.2mm，7.62mm 距 |
| 电池直焊 | PAD3 | BM | DartVision:BATT_PAD_BM_1xPTH | PCB pad / - | 1×PTH 1.5mm，≤50mA |
| UART/SPI | R106, R107, R110–R112 | 33R | R_0603 | RC0603FR-0733RL / Yageo | 串阻（UART2 TX/RX、SPI×3） |
| 上拉 | R108, R109 | 4.7k | R_0603 | RC0603FR-074K7L / Yageo | UART 连接器侧上拉 3V3_CORE |
| LDO | R113 | 49.9k | R_0603 | RT0603BRD0749K9L / Yageo | 0.1% |
| LDO | R114 | 10k | R_0603 | RT0603BRD0710K0L / Yageo | 0.1% |
| OR | U12 | 74LVC1G32 | SOT-23-5 | SN74LVC1G32DBVR / TI | A/B=SPI_MOSI_IMU/ADXL_CS；Y=ADXL_SDI |
| ESD | U13–U16 | ESD 4CH | SOT-363_SC-70-6 | TPD4E1B06DCKR / TI | IO1/IO2/IO3(pin4)/IO4(pin5)=1/2/4/5；pin3=GND、pin6=NC |
| 理想二极管 | U17 | LM66100 | SOT-363_SC-70-6 | LM66100DCKR / TI | CE=VOUT；ST/NC 悬空（偏差见 §7.3） |
| 基准 | U18 | REF3025 | SOT-23-3 | REF3025AIDBZR / TI | IN/OUT/GND=1/2/3 |
| LDO | U19 | TLV76701 | WSON-6-1EP_2x2mm | TLV76701DRVR / TI | OUT/FB/GND/EN/GND/IN/PAD=1/2/3/4/5/6/7 |

### 3.3 关键改值/改属性（不在新增 43 内）

R12 56.2k、R13 10.2k、R24 102k、R25 35.7k、R80 1.13k、R85 1.62k、R83 2.2k、R90 10k、R91 1M、R93 47k、R59–R61 4.7k、R62/R65/R68/R71 10k、R63/R66/R69/R72 270R、C61 220pF、C62 10nF、C63 1uF/50V 0805、R40 330R 1206、R28 100R 0.5W 1206、R97 470R 1206、R12/R24/R25/R80/R85/R113/R114 0.1%、Q1/Q2 FDS4435BZ、Q24 BSS138LT1G、Q8–Q14/Q29 2N7002LT1G、D1 BAT54C-7-F、D4 MMSZ4678T1G（DNP）、L2/L3 XAL4030-332ME（XAL4030 封装）、SW1 JS203011SCQN、J1 PPTC111LFBN-RC、U11 TLV3201AIDBVR、U10 描述 6.54V、U1 删除 -000E 分支、CL* 厂牌 Samsung。均与 00/01/02/03 主计划一致。

### 3.4 DNP / NC

- **DNP=yes**：仅 D4（SOD-123，1.8V，MMSZ4678T1G）与 C79（47pF C0G，跨 R12）。两者 `in_bom yes`、`dnp yes`；新 BOM 候选 DNP=Y 且 LCSC=DNP；旧 BOM 无 DNP=Y（未更新）。
- **NC**：J9.3、SW1.5、SW1.6、U13/U14/U15/U16.6、U17.5 共 8 个新 no_connect 标志；U17.4 为 NC 引脚类型（不需要标志）、U17.5 为 ST 开漏输出（有 NC 标志）。U13–U16 未用 IO 按计划接地（U15.2/3/4/5、U15 备用通道等），U15.6/U13.6 等为 NC。
- J9.3、SW1.5/6、U17.4/5 的“unconnected-*”网均存在；ERC 0/0；未发现少标/错标 NC。

---

## 4. 与基线逐网比较

### 4.1 总览

- 124 → 139 网；新增 31（22 功能 + 9 unconnected）、删除 16（12 功能 + 4 unconnected）、共同网络改节点 24。
- 所有新增/删除/改节点逐项核对如下；**没有任何旧信号网络被整体并入 GND/5V_CORE/5V_IND/3V3**。GND 的新增节点全部来自新器件 GND、SW1.3/8、U11.2、U19/U18/U17/U13–U16 等预期引脚，或开关/比较器改脚（SW1.1→OFF_N、SW1.6→NC、SW1.8→GND、U11.3→OVP5_REF）；GND 删除仅 J2.2/R14.2/SW1.1/SW1.6/U11.3（其中 SW1/U11 为预期改脚）。5V_CORE 只删 Q20.2/R82.1（旧 OVP 支路），B+ 只删 J2.1，3V3_* 只加新上拉/OR/去耦，SPI 拆分按计划。

### 4.2 改名/拆分/替换映射（可解释）

| 基线网 | 修复后网 | 变化 | 计划解释 |
|---|---|---|---|
| `Net-(J1-UART2_RX)` | `UART2_RX` | +R107.1；J1.5/TP80 保留 | UART J8 串阻/测试点保留在 SoC 侧 |
| `Net-(J1-UART2_TX)` | `UART2_TX` | +R106.1；J1.4/TP79 保留 | 同上 |
| `Net-(J3-Pin_2)` | `BM` | −J3.2 +PAD3.1；R28.1/TP27.1 保留 | 电池直焊焊盘 BM |
| `Net-(J4-Pin_1)`…`Net-(J7-Pin_1)` | `PWM_CONN1`…`PWM_CONN4` | 各 +U16.1/2/4/5 | 显式命名 + PWM ESD |
| `Net-(Q12-G)` | `USB_N` | SW1.3→SW1.2；其余 C2/Q12/R2/R96/TP6 保留 | SW1 新脚位（USB_A=2） |
| `Net-(U2-VFB)` | `VFB_5V` | +C79.1 | C79 跨 R12 DNP |
| `Net-(U11-REF)` | `OVP5_REF` | U11.2→U11.3（+C61/R80/R81） | U11 改 TLV3201：IN+=3、IN−=4 |
| `Net-(Q20-G)` / `Net-(Q20-D)` | 删除；`OVP5_OUT` | U11.1/R83.1 | 删除 Q20/R82，比较器直接驱动 R83 |
| unconnected J3.1/J3.3/SW1.7/SW1.8 | 删除 | — | J3 删除；SW1 改 8 脚后 7 脚为 AO_SRC、8 脚为 GND |

### 4.3 节点变化（24 网，全部可解释）

| 网 | 新增 | 删除 | 原因 |
|---|---|---|---|
| 3V3_CORE | R108.2, R109.2 | — | UART 连接器侧 4.7k 上拉 |
| 3V3_IMU | C67.1, C68.1, U12.5 | — | U12 OR 门电源/去耦；BMI VDDIO 去耦 |
| 5V_BUCK | — | R14.1 | 删除 R14 |
| 5V_CORE | C65.1, C66.1, C77.1, C78.1, C79.2, F1.1, J9.2, U11.5, U18.1 | Q20.2, R82.1 | J9/触发、U11/U18、UART PTC、C79；删旧 OVP 支路 |
| 5V_IND | R113.1, U19.1 | Q6.3 | Q6.3 改接 5V_IND_IN；LDO 输出接 5V_IND |
| ADXL_CS | U12.2, U14.2 | — | U12 B 输入；U14 ESD |
| ADXL_INT1 | U15.1 | — | U15 ESD |
| AO_GATE | C81.1 | — | Q1 软启动 |
| AO_SRC | SW1.7 | SW1.5 | SW1 新脚位；Q8 源极/TP4 保留 |
| B+ | C81.2, PAD1.1, PAD1.2 | J2.1 | Q1 软启动；电池直焊 PAD1（2 PTH） |
| BAT_N | SW1.4 | SW1.2 | SW1 新脚位 |
| BAT_SW | — | R90.1 | R90.1 改接 EN_SV |
| BMI_CS1 | U13.5 | — | U13 ESD |
| BMI_CS2 | U14.1 | — | U14 ESD |
| BMI_INT_A | U14.4 | — | U14 ESD |
| BMI_INT_B | U14.5 | — | U14 ESD |
| EN_SV | R90.1 | — | Q24 栅由 EN_SV 驱动（U6 OE 逻辑） |
| GND | 见下 | J2.2, R14.2, SW1.1, SW1.6, U11.3 | 新增见 §4.4；删除为 J2/R14/SW1 旧脚/U11 旧引脚 |
| OFF_N | SW1.1 | SW1.4 | SW1 新脚位 |
| SPI_MISO | R112.2, U13.4 | U8.10, U8.15, U9.12 | IMU 侧经 R112 到 SoC/TP/ESD 侧 |
| SPI_MOSI | R111.1, U13.2 | U8.9, U9.13 | 经 R111；ADXL SDI 不再直挂 |
| SPI_SCLK | R110.1, U13.1 | U8.8, U9.14 | 经 R110 |
| V_CUT | C80.1 | — | U5 本地去耦 |
| V_SERVO | C72.1–C75.1 | — | 四路连接器本地 100nF |

GND 新增（全部预期，无旧信号误并）：C65.2/C66.2/C67.2/C68.2/C69.2/C70.2/C71.2/C72.2/C73.2/C74.2/C75.2/C76.2/C77.2/C78.2/C80.2、D5.2/D6.2/D8.2、J8.3、J9.1、PAD2.1/PAD2.2、R114.2、SW1.3/SW1.8、U11.2、U12.3、U13.3、U14.3、U15.2/U15.3/U15.4/U15.5、U16.3、U17.2、U18.3、U19.3/U19.5/U19.7。**C81 跨 AO_GATE–B+，不在 GND。**

### 4.4 新增网络节点

- 功能网（22）：`5V_IND_IN`(C76.1,Q6.3,U19.4,U19.6)、`ADXL_SDI`(U12.4,U9.13)、`BM`(PAD3.1,R28.1,TP27.1)、`LDO_FB`(R113.2,R114.1,U19.2)、`OVP5_OUT`(R83.1,U11.1)、`OVP5_REF`(C61.1,R80.2,R81.1,U11.3)、`OVP5_VREF`(U11.4,U18.2)、`PWM_CONN1`–`PWM_CONN4`、`SPI_MISO_IMU`(R112.1,U8.10,U8.15,U9.12)、`SPI_MOSI_IMU`(R111.2,U12.1,U8.9)、`SPI_SCLK_IMU`(R110.2,U8.8,U9.14)、`UART2_RX`(J1.5,R107.1,TP80.1)、`UART2_RX_PORT`(D6.1,J8.1,R107.2,R108.1)、`UART2_TX`(J1.4,R106.1,TP79.1)、`UART2_TX_PORT`(D5.1,J8.2,R106.2,R109.1)、`UART_5V`(C70.1,C71.1,D8.1,J8.4,U17.3,U17.6)、`UART_5V_IN`(C69.1,F1.2,U17.1)、`USB_N`(C2.1,Q12.1,R2.1,R96.1,SW1.2,TP6.1)、`VFB_5V`(C79.1,R12.1,R13.1,TP16.1,U2.4)。
- unconnected（9）：J9.3、SW1.5、SW1.6、U13.6、U14.6、U15.6、U16.6、U17.4、U17.5。
- 关键正确性：`UART2_RX` 只到 J1.5/R107/TP80；`UART2_TX` 只到 J1.4/R106/TP79；J8.1 属 RX_PORT、J8.2 属 TX_PORT（交叉正确）；`UART_5V_IN` 只到 F1.2/U17.1/C69；`UART_5V` 含 U17.3 CE 与 U17.6 VOUT；`SPI_MOSI_IMU` 不含 U9.13；`ADXL_SDI` 仅 U12.4/U9.13；`5V_IND_IN` 与 `5V_IND` 未短接。

### 4.5 电源/地/TP/未连接项核对

- `GND`：174 节点（基线新增全部已列）；`B+`：20；`5V_CORE`：27；`5V_IND`：9；`5V_IND_IN`：4；`5V_BUCK`：6。
- TP 集合与基线完全相同（73）：TP1 B+、TP18 GND、TP27 BM（保留）；TP4/5/6/7 随 SW1 新脚；TP79/80 保留在 SoC 侧；TP95–98 仍无。
- 所有 124 个基线网均能追踪到保留/改名/拆分/删除；无“旧信号网消失且无解释”。J2/J3 删除导致的 4 个 unconnected 删除、SW1 新器件的 unconnected 新增均在预期内。

---

## 5. ERC 与“默认忽略 4 项”复核

### 5.1 默认设置

- 独立复跑：**0 Errors / 0 Warnings**（与 `飞镖视觉载板_ERC.txt` 03:12:52 一致）；4 个 ignored checks 为：Global label only appears once / Four connection points joined / SPICE model issue / Footprint filter mismatch；`erc_exclusions=[]`，无隐藏 exclusion。
- `.kicad_pro` 与基线相同（规则未改）。

### 5.2 临时启用 4 项后的结果

在 `/tmp/rv2/erc_test` 复制件中把 4 项 rule_severity 改为 warning，`kicad-cli sch erc --severity-all`：

| 类别 | 基线 703700a | 修复后 | 判断 |
|---|---:|---:|---|
| four_way_junction | 14 | **14（坐标完全相同，无新增）** | 遗留；含 CS-07 CHG_ACOK (49.53,149.86)、R80.2、R85/R86 等；无新引入 |
| footprint_filter | 1（J2 XT30 占位） | **2（J8、J9 通用 Conn 符号）** | J2 删除后旧项消失；新增 2 项为通用符号过滤规则不匹配，非电气 |
| single_global_label | 0 | **0** | 无孤立全局 label；154 个实例/59 名均≥2 |
| simulation_model_issue | 0 | **0** | 无 SPICE 模型要求 |

结论：**默认忽略项没有隐藏新的电气连接错误**；仅新增 2 个 footprint filter 警告和 14 个完全沿用的 four-way。若正式签核要求“开启全部 ERC 检查后 0 warning”，需处理 J8/J9 的符号/过滤规则并对 14 个 four-way 逐项清洗或书面豁免；这属于清理/签核项，不是网表错误。

---

## 6. 第一轮 20 区“阻断/高优先级/Lead 点名项”关闭矩阵

图例：✅=已关闭（当前工作副本的电气/设计 + 网表/库/BOM 候选证据）；◐=条件关闭（设计已改，需样机/口径/文档）；⚠=残余/风险接受（未改硬件，需签核/EOL/验证）；▢=非电气图面/文档/BOM 待办；●=未关闭（非电气/结构）。

> 说明：本表只把“电气设计是否落实”与“形式是否关闭”分开；标 ✅ 不代表需求/说明/正式签核已完成。所有 BOM 相关 ✅ 均已用外部候选 BOM（03:36）独立核对，但候选尚未替换工作副本旧 BOM。

### 6.1 逐区高优先级

| 区/来源 | 原问题 | 修复/证据 | 状态 |
|---|---|---|---|
| ADC 重要-1 | D4 1.4V 软击穿漏电拉低遥测 | D4 改 DNP；MMSZ4678T1G 仅验证后贴；BOM 候选 DNP=Y | ✅ |
| ADC 重要-2 | D4 1.89V 钳位上界 > ADC 1.8V | DNP 规避过压；但 R45 开路时无钳位成为新残余；J1.19 绝对最大/故障钳位需确认（03 §4.2/§4.6） | ◐ |
| ADC 重要-3 | D4 MPN BZT52C1V8-7-F 不存在 | 改 onsemi MMSZ4678T1G（SOD-123，1.8V）；BOM 候选已核对 | ✅ |
| CHARGER_CORE C-1 | J3 与直焊需求冲突 | J3 删除；BM=PAD3/R28/TP27；U1.9 MID 仍经 R28 | ✅（丝印/装配待办） |
| CHARGER_CORE C-2 | VLIM 4.533V 贴近/低于 4.5V | R24=102k/R25=35.7k 0.1%；VLIM 4.629V typ（4.554–4.703）；加 Q4 压降 5V_CORE 动作 4.65–4.89V | ◐（需实测/MP2672A 手册） |
| CHARGER_CORE C-3 | ACOK/STAT 上拉到 5V_IND > +5V | 5V_IND 改 U19 TLV76701 LDO，4.792V typ（最坏约 4.85V）；R30/R31 仍 100k 到 5V_IND | ✅ |
| CHARGER_CORE C-4 | R28 BOM 额定 0603 0.1W 与 1206 冲突 | R28=100R 0.5W 1206（RC1206FR-7W100RL）；P=0.17W | ✅ |
| CHARGER_CORE C-5 | U1 MP2672A 无数据手册/OTP/库存 | 未改；U1 仍 -0000 + 45µF SYS；BOM 候选 U1 LCSC 待核 | ⚠ |
| CHARGER_IN B1 | J2/J3 未删除 | J2 删除；PAD1 B+（2×PTH）、PAD2 GND（2×PTH）、PAD3 BM；BOM 候选无 J2/J3 | ✅（丝印/装配待办） |
| CHARGER_IN I1 | J2 XT30 占位/极性未确认 | J2 删除；PAD1/2 网络 B+/GND 明确；极性丝印/首件测压待办 | ✅（机械/丝印待办） |
| CHARGER_IN I2 | Q4 单管反灌/PWR-03/08 分析缺失 | 02 §7.4 对 Q12/Q11/Q4 单点做风险接受 + EOL 全模式；但说明/需求未落盘 | ⚠ |
| CHARGER_STATUS CS-01 | ACOK/STAT 超 5V | 同 C-3：5V_IND LDO | ✅ |
| CHARGER_STATUS CS-04 | 5V_IND 无 LDO（跨区） | U19 + R113/R114 + C76/C77 + 5V_IND_IN；实际 4.792V | ✅（HM1162 低压/静态余量实测待办） |
| CORE B-1 | 缺 4pin UART 调试口 | J8/U17/F1/D5/D6/D8/C69–C71/R106–R109；Pin1=RXD→J1.5、Pin2=TXD→J1.4、Pin3=GND、Pin4=5V；TP79/80 保留 | ✅（Molex 线束/3D/首件待办） |
| CORE I-1 | J1 MPN PPTC101 是 1×10 | J1 MPN=PPTC111LFBN-RC；BOM 候选 Qty=2；仍用 2x1x11 封装 | ✅（BOM 候选待替换） |
| CORE I-2 | 16 处交叉 >5 | 未重排；新增件又在区外 | ▢ |
| CUTOFF_LOGIC 阻断-1 | cutoff 链单点 FMEA 未关闭 | 02 §2.3 选择正式风险接受 + 100% EOL + FI + BMS；未写入需求/说明，未执行 | ⚠ |
| CUTOFF_LOGIC 重要-1 | ARM_SET_N/FB 高温漏电余量 | 未改值；02 §7.13 改为接受 + 高低温/湿热实测 | ⚠ |
| CUTOFF_LOGIC 重要-2 | SW1 第二极 AO_SRC 未核实 | JS203011SCQN COM=3/7；BAT 档 7-8 接地；符号/封装/网表已改；首件/BBM/MBB 待测 | ✅（样件待办） |
| CUTOFF_LOGIC 重要-3 | Q1 硬开通浪涌 | R93 47k + C81 100nF（AO_GATE–B+）；02 §4 估算峰值 2.8A/1.7ms；样机验证 | ✅（样机待办） |
| CUTOFF_TIMER 重要-1 | 1–2s 延时无保证 | C63=1uF 50V 0805；R104=1.5M 不变；02 §3.2 明确 Vp 离散无法解析保证 1–2s，改为 EOL 1.0–2.0s 筛选 | ◐ |
| CUTOFF_TIMER 重要-2 | 本区非单一导线图/多电源符号 | 未改 | ▢ |
| CUTOFF_U5 重要-1 | cutoff 安全链单点未覆盖 U5/UV/RC | 02 §2 风险接受范围含 U5/UV/RC；EOL/FI；未落文档 | ⚠ |
| CUTOFF_U5 重要-2 | RC 延时不保证 | 同 CUTOFF_TIMER；C63 0805 + EOL | ◐ |
| CUTOFF_UV 重要-1 | 迟滞约 0.07V，不保证 0.2–0.3V | 未改分压；02 §7.14 接受/按 cutoff-uv 实测；需正式偏差记录 | ⚠ |
| IMU_ADXL 重要-1 | ADXL SDI 无 CS 隔离 | U12 SN74LVC1G32：A=SPI_MOSI_IMU、B=ADXL_CS、Y=ADXL_SDI→U9.13；不再直连 | ✅ |
| IMU_ADXL 重要-2 | 串阻/ESD 未落实 | R110–R112 33R；U13/U14/U15（TPD4E1B06）；SPI 网拆分；U12 | ✅ |
| IMU_BMI I-1 | R59/R60 100k 上拉不够 | R59/R60/R61 均 4.7k；4.7k 分压 2.55–2.97V > 2.31V | ✅ |
| IMU_BMI I-2 | ADXL SDI 无 OR 门 | U12 OR 门（同 IMU_ADXL 重要-1） | ✅ |
| LED_TEST 重要-1 | 5V_IND 无 5V LDO | U19 TLV76701，4.792V；最坏约 4.85V < 5V；见 §6.2 | ✅ |
| LED_TEST 重要-2 | R40 0603 0.1W 不足 | R40=330R 1206 0.25W；P=0.148W（59%） | ✅ |
| OVP_5V B1 | C61=100nF 使 R12 开路动作点远超 5.5V | U11=TLV3201 + U18=REF3025；C61=220pF C0G（τ≈0.118µs）；R83=2.2k；R80=1.13k；阈值 5.325V typ（0–60°C 5.29–5.36）；R12 开路残余 5.41–5.50V 需样机确认 | ✅（残余样机待办） |
| OVP_5V B2 | U11 BOM MPN 误填 U1 | U11 属性 TLV3201AIDBVR/TI/SOT-23-5；BOM 候选正确 | ✅（BOM 候选待替换） |
| OVP_5V I1 | 全温预算不完整 | 新比较器/基准/R80 1.13k；U11 描述/BOM 候选给 5.325V、0–60°C 5.29–5.36V、−40–125°C 5.25–5.40V；说明/需求待同步 | ✅（文档待办） |
| OVP_SERVO I-1 | 最小阈值文字 6.233V 错误 | R85=1.62k；U10 描述/title/U18? 改为 6.54V typ（6.40–6.69V 全温）；BOM 候选 U10 描述一致 | ✅（说明/需求待同步） |
| OVP_SERVO I-2 | 6V 档与 OVP 最小阈值仅 −2…+9mV | R85=1.62k + C62=10nF；6V 最高 6.186V+纹波 6.236V vs 最小 6.399V；余量 163mV；7V 舵机绝对耐压仍为选型前提 | ✅（需求/7V 待确认） |
| POWER_5V I-1 | 5V_CORE 下限仅 3mV 余量 | R12=56.2k/R13=10.2k；5.00V；0–60°C 4.860–5.139V；**全温 −40–125°C 4.847–5.153V 仍超 ±3%**；需按 0–60°C 口径记录 | ◐ |
| POWER_5V I-2 | 反馈后置、环路总容 101µF 超 68µF | C24/C59/C9/C10 暂不变；C79 47pF DNP 前馈预留；按 01 §1.4.3 样机测环路/阶跃 | ⚠ |
| POWER_5V I-3 | BAT 静态预算遗漏 | 未改文档；需重写预算 | ▢ |
| POWER_MAIN PM-01 | Q1 无软启动/浪涌 | R93=47k + C81=100nF；Q1/Q2=FDS4435BZ；样机测峰值/B+/BMS/SOA | ✅（样机待办） |
| POWER_MODE 阻断 | SW1 SK-23D02 脚位/封装未闭合 | 改 C&K JS203011SCQN；8 脚符号/封装/新映射（COM=3/7）；C&K 数据手册 + 同系列真值表；首件逐档测/B-B-M 待办 | ✅（来料/3D 待办） |
| POWER_MODE 重要-1 | BAT 档 USB 物理互锁未闭合 | 结构/3D 必做（02 §7.2）；报告明确不可风险接受；当前未做 | ● |
| POWER_MODE 重要-2 | Q12 单点禁充 | 02 §7.4 风险接受 + EOL 全模式禁充 + FI；未落文档 | ⚠ |
| POWER_SERVO P-S-01 | L2/L3 XAL4020-332ME 不存在 | L2/L3 改 XAL4030-332ME / XAL4030 封装；3D 高度 3.1mm 待核 | ✅（3D 待办） |
| POWER_SERVO P-S-02 | C29 470µF → 约 558µF 超 D-CAP2 推荐 | 未改；需样机启动/环路/阶跃/OVP 动态验证；20 区报告未在 00/01/02 中明确关闭 | ⚠ |
| POWER_SERVO P-S-03 | 6V 档上限与 OVP 余量 | 同 OVP_SERVO：R85=1.62k/C62=10nF；6V 档余量 163mV；需求“产线≤6.000V”仍须更新/执行 | ✅（需求/7V 待办） |
| PWM_CONN 重要-1 | 本区多子图、全板 >20 子图 | 未重排 | ▢ |
| PWM_CONN 重要-2 | 100R 组 BOM 额定 0603 与 1206 矛盾 | R63/R66/R69/R72=270R 1206 0.25W；R28 单独 0.5W 1206；BOM 候选正确 | ✅（BOM 候选待替换） |
| PWM_DRIVER I-1 | U6 OE 只随 BAT_SW；OVP 锁存/反灌 | R90.1=EN_SV、R90=10k；R91=1M；R92=10k；Q24=BSS138LT1G；U6 OE 仍 Net-(Q24-D)；02 §5 真值表 | ✅（EOL/反灌样机待办） |

### 6.2 Lead 点名项补充核对

| 点名项 | 结果 |
|---|---|
| 5V_IND 无 LDO | U19 TLV76701DRVR + R113 49.9k/R114 10k + C76/C77；4.792V typ；最坏约 4.85V < MP2672 ACOK/STAT +5V；Q6 控制不变 |
| OVP C61 | C61=220pF C0G；τ=0.118µs；U11 改比较器+REF3025；R80 1.13k、R83 2.2k；Q20/R82 删除 |
| 6V 档 | R85=1.62k、C62=10nF；6V 最高 6.236V（含纹波）< 最小 6.399V；残 7V 舵机耐压/需求“≤6.000V”更新 |
| R12/R30 | R12/R13 改 56.2k/10.2k；R30/R31 仍 100k 上拉到 5V_IND（现 4.79V）；R30/R31 不存在过压问题 |
| cutoff 单点 | 不改冗余；02 §2.5 正式风险接受 + EOL/FI/BMS；未落需求/说明，未执行测试 |
| SW1 | C&K JS203011SCQN；新符号/封装；COM=3/7，a=BAT 3-4/7-8、b=USB 3-2/7-6、c=OFF 3-1/7-5；首件/BBM/3D 夹持待办 |
| Q1 浪涌 | R93 47k + C81 100nF（AO_GATE–B+）；Q1/Q2 FDS4435BZ；样机验证 |
| U6 OE | EN_SV→R90→Q24 栅；R91 1M 下拉；R92 10k 上拉；BAT 正常/OVP 锁存/USB/OFF/cutoff 真值表一致；网名仍 Net-(Q24-D) |
| IMU 上拉/OR/ESD | R59–R61 4.7k；U12 OR；U13/U14/U15 ESD；SPI 拆分；C67/C68 |
| PWM | R63/66/69/72 270R 1206；R62/65/68/71 10k；U16 ESD；C72–C75；线序标题已改（但 R64 组 typo 见 §7.3） |
| J1 MPN | PPTC111LFBN-RC；Qty=2（BOM 候选）；旧 BOM 仍 PPTC101 |
| U11 BOM | 属性与 BOM 候选 TLV3201AIDBVR/TI；旧 BOM 仍 MP2672 |
| D4 | DNP + MMSZ4678T1G；BOM 候选 DNP=Y；故障无钳位待确认 |
| R40/R28/R97 | R40 1206 0.25W；R28 1206 0.5W；R97 1206 0.25W；BOM 候选一致 |
| TP 描述 | **未完全关闭**：TP36/37/41 的 Description 仍写成“anode/common cathode”，与网络（LED1.A/LED2.K 等混合 A/K 节点）不符；TP38 准确；新 BOM 候选 TP map 覆盖 73 TP 但未给出 A/K（“TP36 U7.2 LED1/2…”）；旧 BOM 仍“Test point”。需改 3 个 Description 并同步 BOM/说明（见 §7.2-17） |
| 测试点 | TP=73，未新增；TP79/80 保留；TP4–7/64–66 等高阻节点测试规程待写；OVP/U6_OE/EN_SV 无新增 TP（建议项） |
| J8/J9/电池直焊 | J8 Molex PicoBlade 4P（Pin1=RXD→J1.5/R107；Pin2=TXD→J1.4/R106；Pin3=GND；Pin4=5V 经 F1/U17/D8）；J9 1=GND/2=5V_CORE/3=NC；PAD1/2/3 已落实；3D/线束/极性丝印待办 |
| J8 Pin4 5V 的 ESD/U17 | D8+Vcl≈14V、C70/C71、U17 CE=VOUT；F1 在 VIN 侧不限制连接器侧 ESD；U17 VOUT/CE 绝对最大 6V；需样机 IEC 61000-4-2 首测/加固或接受（§7.2-16） | 中高（非网表错误） |
| 3V3_IMU 预算 | 无 `3V3_IMU电源核算.md`；03 §5.5 要求的核心板 3V3 余量/容性/上电时序未落盘；R59–61/U12/U13–15 新增负载已计入原理图 |
| 3D/机械 | 新封装 0 个 3D（libs README）；J8 PicoBlade 3D 可用；SW1/J9/PAD/电池线/夹紧件/30×50 均未核查；BAT/USB 物理互锁未做 |
| D13 分区 | 20 区/网格仍存在，但新增件集中 x≈558.8/580.39 临时列（最右 593.09，超出图框/时可能裁切），不在任何区内；需重排 |

---

## 7. 新增回归、需求/文档不一致与残余风险

### 7.1 电气/网表回归结论

- **未发现新的电气连接错误**：逐网 diff 全部可解释；关键新 IC 引脚/极性/网络对得上；未误并电源/地；未漏接 DNP/NC；ERC 0/0；网表可重导复现。
- 关键新 IC 外部数据手册核对（用于独立确认，不依赖修复报告）：
  - LM66100：CE 为低有效，**可接 VOUT 实现反向阻断**；NC 可接地或悬空；ST 为低有效开漏输出，未用时建议接地。本设计 CE=VOUT 正确；ST/NC 悬空可工作，但与 03 报告的 ST→GND 不一致（见 §7.3）。**绝对最大：VIN −6…6V、VOUT/CE/ST −0.3…6V；HBM ±2kV、CDM ±500V**；外部 ESD 从 J8.4 进入时 D8 的 Vcl（约 14V）高于 U17 的 6V 绝对最大（见 §7.2-16）。[TI LM66100](https://www.ti.com/lit/ds/symlink/lm66100.pdf)
  - TLV76701 DRV：1=OUT、2=FB、3=GND、4=EN、5=GND、6=IN、7=PAD；本设计 4=EN、6=IN 短接 5V_IND_IN，3/5/7=GND，正确；FB=0.8V → 0.8×(1+49.9/10)=4.792V。[TI TLV767 数据手册](https://www.ti.com/lit/ds/symlink/tlv767.pdf)
  - REF3025：1=IN、2=OUT、3=GND；绝对最大 IN 7V（推荐 5.5V），5V_CORE 故障 ≤5.5V 边界内。[TI REF30 数据手册](https://www.ti.com.cn/document-viewer/cn/REF30E/datasheet/GUID-3A459BF7-B152-4FC2-AB65-E22695632BF0)
  - TPD4E1B06 DCK：1=IO1、2=IO2、3=GND、4=IO3、5=IO4、6=NC；本设计 U13–U16 的 1/2/4/5 接通道、3=GND、6=NC，正确。[TI TPD4E1B06](https://www.ti.com/lit/ds/symlink/tpd4e1b06.pdf)
  - TLV3201：1=OUT、2=GND、3=IN+、4=IN−、5=VCC；本设计 U11.1=OUT、.2=GND、.3=IN+、.4=IN−、.5=5V_CORE，正确；5.325V 阈值=R80/R81 分压 2.5V×(1+1.13/1.0)。
  - SW1：COM=3/7、a=3-4/7-8、b=3-2/7-6、c=3-1/7-5；本设计 SW1.3/8=GND、.4=BAT_N、.2=USB_N、.1=OFF_N、.7=AO_SRC、.5/.6=NC，与 02 真值表一致。**C&K 同系列真值表来源、实际来料仍需首件逐档确认；数据表未明确 BBM/MBB。**
  - 5V_IND 4.79V 最坏约 4.85V，小于 MP2672 ACOK/STAT +5V；Q17/R30/R31 电平与 5V_IND 一致。
- 计算/数值交叉核对：R28 0.17W/0.5W；R40 0.148W/0.25W；R97 约 0.15W/0.25W；VLIM 4.63V；5V_CORE 5.00V；6V 档余量 163mV；R12 开路残余 5.41–5.50V（需样机）；cutoff RC 无法解析保证 1–2s（需 EOL）。这些与 01/02/03 的结论相符。

### 7.2 仍开放/需正式处理的电气或验证类残余

1. **5V_SERVO C29 470µF**：总输出约 558µF，远超 TPS563201 D-CAP2 推荐 20–68µF；本轮未改，需样机启动/环路/0–2A 阶跃/OVP 动态验证；20 区报告列为“重要”，本轮无正式接受记录。
2. **5V_CORE 环路总容 101µF**（有效约 66–83µF，仍可能 >68µF）：未改 C24/C59/C9/C10；仅预留 C79 47pF DNP；需按 01 §1.4.3 测环路/阶跃/纹波；20 区报告列为“重要”。
3. **5V_CORE 全温 ±3%**：R12/R13 仅 0.1%/25ppm；0–60°C 4.860–5.139V 满足，−40–125°C 4.847–5.153V 超界；需求/说明未写“0–60°C”口径。
4. **cutoff 单点风险接受**：BAT-07 偏差需正式签核；100% EOL（6.30V 跳闸/6.80V 保持/复位/释放）、3–5 台故障注入、BMS 过放阈值确认、AOI/X-ray 均未执行/未落文档。
5. **cutoff-uv 迟滞 0.07V**：未改分压；与 BAT-07“默认目标 0.2–0.3V”不一致；需接受/实测记录。
6. **cutoff RC 1–2s**：Vp 离散（0.53–0.83）使解析保证不可能；C63 0805+EOL 1.0–2.0s 作为目标，需 EOL 执行与高低温记录。
7. **Q12/Q11/Q4 单点禁充、Q3 单点、Q1 D-S 短路、U6 失电反灌、SW1 来料 BBM/MBB**：均为风险接受/选型/样机项；02 §7/§9 要求 EOL/FI/来料；未执行。
8. **D4 DNP 后故障钳位缺失**：R45 开路时 J1.19 可能被拉高；需确认 Pico Mini J1.19 绝对最大；若不确认，按 03 §4.6 另评 1.8V 精密钳位。
9. **U1 MP2672A 数据手册/OTP/库存**：项目仅有 MP2672 Rev1.0；VLIM 公式/ACOK 绝对最大/OTP 变体需核对；U1 LCSC 仍待核。
10. **5V/3A 输入预算叠加触发 0.48A**：不触发约 2.9A（接近 3A），触发时约 3.38A 超 3A；VLIM 可自动降充电电流（触发 5s 期间允许），需实测并写入说明；PWR-06/07 口径待确认。
11. **3V3_IMU 预算**：U8/U9/U12/上拉/ESD 最坏约 8.7mA，预算 15mA；核心板 3V3 OUT 余量/容性/上电时序未核；`3V3_IMU电源核算.md` 缺失，PWR-11/IF-01/D-03 证据不足。
12. **OVP_SERVO 7V 舵机绝对耐压**：6V 档 OVP 上移后 6.236V 不再贴近 6.223V；R17 开路峰值约 6.76V <7V，但需舵机绝对最大 ≥7V 的选型确认；PWR-05“产线最高档 ≤6.000V”未同步。
13. **D4 以外的 ADC 故障**：D4 DNP 是默认状态；若 R45 开路，ADC 无钳位；需故障分析/首件。
14. **J8 连接器**：Molex PicoBlade 与补充单“XH1.25”/C 型原装 1.25T-7-4AW 的插合兼容性需首件试插；J8 为 SMT 卧式，3D/夹紧/插拔空间未核。
15. **J9/触发**：HX25418-3A 带耳 2.54mm，5V_CORE 直供 0.48A；C65/C66 本地；layout 走线/铜箔/热余量按 2.4W 5s/可重触发；3D/线束应力未核；J9.3 悬空（甲方已确认 UART 可悬空）。
16. **J8 Pin4 5V 的 ESD 钳位/U17 绝对最大（重要，非网表错误）**：`5V_CORE→F1→UART_5V_IN→U17→UART_5V→J8.4`；F1 在 U17 的 VIN 侧，**不限制从连接器 J8.4 进入 U17 VOUT/CE 的 ESD 电流**。UART_5V 上只有 D8（PESD5V0S1BL，Vcl≈14V@12A，IEC 61000-4-2 可达 ±30kV）和 C70/C71；U17 VOUT/CE 绝对最大 6V，HBM ±2kV/CDM ±500V，并非系统级 ESD 额定。按 03 报告对 IMU 的“ESD 枪接触 ±8kV/±12kV”口径，U17 可能被钳位残压超过 6V。建议：列为样机首测并监测 U17.6/U17.3；若超标，在 J8.4 与 U17 之间加串联阻抗（会降压降，需评估）或换更低钳位 TVS/更高耐压理想二极管；或在说明中明确仅按较低 ESD 等级验收并书面接受。该问题会涉及 BOM/可能的原理图改动，宜在冻结前决策。[Nexperia PESD5V0S1BL](https://www.nexperia.com/product/PESD5V0S1BL)
17. **TP36/37/41 测试点描述（文本待修）**：按当前网表 LED pin1=K、pin2=A：
    - TP36 网络 `Net-(LED1-A)`=U7.2、LED1.2(A)、LED2.1(K)、TP36.1；应为“U7.2 / LED1.A / LED2.K”，现写“LED1/2 anode”不准确。
    - TP37 网络 `Net-(LED3-A)`=U7.3、LED3.2(A)、LED4.1(K)、TP37.1；应为“U7.3 / LED3.A / LED4.K”，现写“LED3/4 anode”不准确。
    - TP41 网络 `Net-(LED1-K)`=R40.1、LED1.1(K)、LED2.2(A)、LED3.1(K)、LED4.2(A)、TP41.1；应为“LED 公共节点（LED1.K/LED2.A/LED3.K/LED4.A）/R40.1”，现写“common cathode”不准确。
    - TP38 网络 `Net-(U7-LED3)`=U7.5、R40.2、TP38.1；“LED3 drive (U7.5 side of R40)”与网络一致，保留。
    - BOM 候选的共用 TP 行/TP map 用“TP36 U7.2 LED1/2、TP37 U7.3 LED3/4、TP41 LED common”，比“anode/cathode”少错但仍未给 A/K；建议按 03 B-11 的精确表述修改 3 个 Description 和 BOM TP 表。纯文本问题，不影响网表/功能。

### 7.3 非电气/图面/文档不一致清单

1. **新增件临时列**：新增/改位号集中在 x≈558.8/580.39 的 A2 右侧列（最右符号 x≈593.09），不在 20 区内，部分超图框/可能被页边裁切；D-13（20 子图、每区 ≤5 交叉、单页 20 区）不满足。这是最重要的图面待办；整理后必须重新导网表并比较（应无电气变化）。
2. **标题/标注**：`PWM_CONN` 标题写“R64/67/70/73 10k”，实际 R64/67/70/73=100k（R62/65/68/71 才是 10k）；`CHARGER_CORE` 标题仍写“21 local components”（J3 已删，计数需重核）；`CORE` 标题未提 J8/UART；`IMU_ADXL`/`IMU_BMI` 标题未提 U12–U15/R110–R112/C67/C68 等；部分区标题计数/器件名需在重排时统一。
3. **网名/描述**：U6_OE 实际自动网名为 `Net-(Q24-D)`，U6 描述仍写“tied U6_OE”；R92 描述也写 U6_OE；建议命名或改描述（pwm-driver G-2 未关闭）。
4. **RV1**：`production calibration required +/-1%` 与 2026-12-21 M1-D 取消三点校准矛盾；需改描述/说明（P-S-07）。
5. **Q1/Q2**：Value/MPN/Description 已是 FDS4435BZ，但 `lib_id` 仍 `DartVision:AO4407A`（pin-compatible）；建议建 FDS4435BZ 符号或注明复用，避免库/原理图名不一致。
6. **J8/J9 通用符号**：都用 `Connector_Generic:Conn_01x04/03`，footprint filter 不匹配；建议专用符号或调整 filter，否则开启全套 ERC 会有 2 个 warning。J9 封装/符号 pin 对应正确，但 J9 symbol 也未做专用外形。
7. **U17 ST/NC**：03 §2.3/BOM 新增表写“ST→GND、NC→GND”；工作副本按数据手册/ERC 把 pin4(NC)、pin5(ST) 悬空（pin5 有 NC 标志）；功能可接受，但需在 BOM/说明固定为“ST/NC 悬空”，或接 GND 并接受 ERC 例外。新 BOM 候选已按“ST=NC 悬空”写。
8. **U17 CE=VOUT 已核对正确**；ST/NC 偏差不是 CE 问题。
9. **旧 BOM 的 ST/GND、U11 TL431、SK-23D02、D4 fitted 等**仍可能被误用作采购/贴片依据（旧工作副本 BOM）。
10. **测试点说明**：TP36/37/41 的 Description 仍不准确（TP36/37 写 anode、TP41 写 common cathode；实际是 A/K 混合节点，见 §7.2-17）；TP38 准确；TP4–7、TP64–66、TP57/65 高阻测试条件、U6_OE/EN_SV/OVP/IMU GND 无专用 TP 等测试规程未写；BOM 候选 TP map 已补 73 TP 但未给 A/K。
11. **J8/J9/PAD/3D**：无 3D 模型/装配图/极性丝印；电池 B+/BM/B− 颜色/线序/首件测压要求未落到丝印/装配（原理图/BOM 已有网络/标签）。
12. **需求单/选型/补充单**：`飞镖视觉载板_需求单.md`（00:37）、`核心IC选型.md`（00:37）、`核心板22pin_IO分配核对.md`（12-19）未改；需同步：
    - PWR-13 / 补充：U11 由 TL431×2 改为 TLV3201+REF3025（或写偏差接受）；U10 目标 6.3–6.4V → 6.54V（全温 6.40–6.69V）；6V 档/最高档 ≤6.000V 的口径；
    - PWR-05/PWR-04：5V_CORE 0–60°C 口径；全温不满足 ±3%；
    - BAT-11：D4 默认 DNP；
    - J1：PPTC101 → PPTC111LFBN-RC；
    - BAT-06/BAT-07：直焊极性/首件、cutoff 单点风险接受/EOL；
    - BAT-07/IF-04：PWR-11/IF-01/D-03 的 3V3_IMU 预算证据；
    - PWR-03/08：Q4 反灌分析/风险接受；
    - 补充单：J8 由 XH1.25 改为 Molex PicoBlade 的记录；J9/5V UART 保护已定；
    - 6V 档舵机 ≥7V 绝对耐压确认。
13. **原理图说明.md**：仍是 289 位号/124 网络/PPTC101/U11 TL431 5.268–5.468/U10 6.223–6.462/J2/J3/SW1 SK-23D02 等旧数据；需按 §8 更新。
14. **库清理**：`DartVision.kicad_sym` 仍有未用的 `SW_2P3T` 旧符号（当前库中已无 XT30 符号）；工作副本已删除旧 XT30PW-M / SW_2P3T 封装；不影响电气，但建议清理或注明冻结。
15. **D-13 其他遗留**：CORE 16 处交叉、PWM_CONN 多子图、power-servo 两组仅靠 label、cutoff 多电源符号等 20 区报告问题仍未做；新增长列/标签使总子图数更高。原 04 报告提到 327 件在 30×50 无合法放置（非电气但 layout 前提）。

### 7.4 04 报告（30×50）与冻结的关系（外部证据）

- 引用 `04_pcb_tooling.md`（03:33）结论：327 件、实际封装下：
  - A（J1 裁剪 + 73 TP small）：bbox 3256.51 mm²；多边形净面积 2919.19 + THT 对侧下界 181.93 = **3101.12 mm² > 3000 mm²**；
  - B（+146 个 0603→0402）：bbox 2855.23、下界 2723.98 mm²，最小可行约 1900 mm²；
  - C（+电池 PAD 压缩）：下界 2543.11 mm²，最小约 1768 mm²；
  - D（+取消全部可选防护 25 个位号）：下界 2460.51 mm²，最小约 1740 mm²，且取消全部防护不可接受。
- 该报告建议 Lead 在“放宽到约 34×52–36×50（0402+紧凑焊盘） / 38×50–34×56 / 30×72 / 40×54”或“削减位号 / 改结构”之间决策；**不要把 289+0402 的 30×50 演示当成 327 件的最终布局**。
- 本报告未独立复算 04 的封装面积；引用它是因为它直接决定“能否冻结后立即进入 layout”。若 Lead 决定保留 327 位号并放宽尺寸，则当前网表可冻结；若决定在 30×50 下削减位号/改封装，当前网表会变化，须先改图再冻结。**04 的 0402 改封装也会改变 BOM/封装，但不改变网络；如采用，需同步重导 BOM/网表/封装库。**

---

## 8. BOM / 文档 / 图面 / 结构待办清单

### 8.1 工作副本内仍是旧版（必须替换/重导）

| 文件 | 当前状态 | 需要动作 |
|---|---|---|
| `sch/飞镖视觉载板/飞镖视觉载板_BOM.csv` | 27,890 B，130 行，与 703700a 相同；含 J2/J3、Q20/R82/R14、U11=MP2672、SW1=SK-23D02、D4 DNP=N、C61=100nF、R12=54.9k、R40=0603、R97=0805、无新 43 件 | 用新 BOM 候选替换；保持 327 位号/Qty=2/J1、DNP=C79/D4、无旧件；重跑 verify |
| `sch/飞镖视觉载板/飞镖视觉载板.pdf` | 00:39，678,600 B，与 703700a 相同；无修复后内容 | 图面重排后重导；当前直接重导会带临时右列 |
| `sch/飞镖视觉载板/飞镖视觉载板_预览-1.png` | 20:24，与 703700a 相同 | 同上 |
| `sch/飞镖视觉载板/原理图说明.md` | 00:38，与 703700a 相同；289/124、PPTC101、U11 TL431、U10 6.223–6.462、SW1 SK-23D02、J2/J3 等 | 按 327/139/73、新阈值/新件/新接口/新风险/EOL/TP 表重写；保留旧历史说明可，但当前状态必须更新 |
| `飞镖视觉载板_需求单.md` | 00:37；U11/U10 TL431×2、6.3–6.4V、J1 PPTC101、BAT-11 fitted、PWR-05 ≤6.000V 等 | 按 §7.3-12 同步；MUST 原文保留、以偏差/接受记录附加 |
| `核心IC选型.md` | 00:37；未含 U11 比较器/REF3025、5V_IND LDO、R12/R13、VLIM、XAL4030、SW1、Q1/Q2/Q24、OR/ESD、3V3_IMU 预算 | 同步 |
| `核心板22pin_IO分配核对.md` | 12-19；UART2 共享/J8 线序/TP79/80 未更新 | 同步 |
| `飞镖视觉载板_补充需求单.md` | 01:36；J8 选型/5V 保护/触发方案仍“待确认” | 追加选型记录（Molex PicoBlade、F1/U17/D8、J9 HX25418-3A、C65/C66）或新补充单 |
| `3V3_IMU电源核算.md` | **不存在** | 新增（03 §5.5：拓扑/负载表 15mA/压降/容性/上电时序/核心板余量/测试） |
| EOL/FMEA/故障注入/高低温/3D/装配/首件记录 | 不存在 | 按 02 §2.5/§9、01 §3、03 §5.5/§9 补 |

### 8.2 BOM 候选（已存在，位于工作区 `bom/`，独立复核通过）

- 文件：`/home/lou/文档/RV1103载板_工作区/bom/飞镖视觉载板_BOM.csv`（SHA 5dcc9427…，03:36:49，24,871 B）。
- 内容：94 数据行、327 refs、唯一、Qty 合计 328（J1=2）、DNP=C79/D4、DNP 行 LCSC=DNP、J1 MPN PPTC111/Qty=2、U11 TLV3201AIDBVR、U17 ST=NC、U10 6.54V、SW1 JS203011SCQN、R40/R28/R97 1206、L2/L3 XAL4030、Q1/Q2 FDS4435BZ、Q8–Q14/Q29 2N7002LT1G、D4 MMSZ4678T1G、U1 无 -000E 分支、J4–J7 pinout、TP 73 个合并行含 TP map。
- 校验：候选自带 `verify_report.txt` 140 项通过；本报告独立脚本再次核对 **0 差异**（含 327 位号 Value/MPN/Manufacturer/Footprint/DNP 对网表；refs 集合/唯一性/Qty/J1 例外；旧字符串全部不出现）。
- **J1 Qty=2 的生成器风险**：`kicad-cli sch export bom` 会按 1 个位号把 J1 导出为 Qty=1，且默认导出的 DNP 列为空（本报告独立验证）；当前候选 BOM 通过专门脚本保留 Qty=2。复制候选 BOM 时不要用 KiCad 默认 BOM 导出覆盖；采购/贴片必须按“两排 1×11 排母共 2 只”下单，验收脚本对 J1 做 Qty=2 例外检查。
- **动作**：复制到 `sch/飞镖视觉载板/飞镖视觉载板_BOM.csv`（以及真实项目/提交）并重新跑 verify；在最终冻结时保留 SHA；如后续原理图/封装再变（例如 0402 化/削位号），BOM 必须重生成+复核。
- 候选仍待采购：`verify_report`/README 显示 **36 行 / 67 位号 LCSC=待核（采购前补）**，含 U1/U2/U3/U8/U9、R12/R13/R24/R25/R28/R80/R85/R113/R114、L2/L3、Q3/Q4/Q6/Q7 等；需采购确认，不是电气问题，但 BOM 的采购字段未闭环。
- 候选未复制到工作副本前，**不要用工作副本旧 BOM 备料/贴片**。

### 8.3 图面 / 结构 / 3D

1. 20 区重排：把新增 43 件及改位号 U11 等放回对应区（J8/U17/F1/D5/D6/D8/C69–C71/R106–R109→CORE/UART 区；U12/U13–U15/R110–R112/C67/C68→IMU 区；U16/C72–C75→PWM_CONN；J9/C65/C66→触发/电源区；PAD1–3→电池/充电器区；U18/R80/R83/C61/C77/C78→OVP_5V；U19/R113/R114/C76→5V_IND；C80→CUTOFF_U5；C81/R93→POWER_MAIN/CUTOFF_LOGIC；C79→5V_CORE；D4→ADC）；注意 D-13：每区真实导线连通、≤5 交叉、全板 ≤20 子图、跨区仅边界 label/电源符号。
2. 重排后重导 `.net`，逐网比较（应**仅可能**因 U17 ST 等显式改动而变化；重排本身不得改连接）；重导 ERC/Netlist/BOM/PDF/PNG/说明。
3. 标题/文字：修正 §6.4/03 §8 提到的 `PWM_CONN`（V+ TP95..98、R63 100R、TP31..41 等）、`CHARGER_IN/CORE`（J2/J3 字样）、`CORE`/`IMU_*`/`POWER_*` 旧计数；当前 `PWM_CONN` 已部分改但 R64 组 10k 错；`bus-first` 已不在标题（好）。
4. J8/J9/J9 封装 3D、SW1 3D/夹紧、电池 PAD 应力释放/线序/极性/颜色/首件测压、C29/L2/L3 高度、J8 插拔空间、J9 触发线、核心板夹紧件、30×50 包络：全部待做（02 §7.2 互锁为硬性）。
5. `04` 的 30×50 决策：Lead 决定后如改板/改封装/削位号，需回写需求/说明并重跑 pcb-tooling 的合并评估。
6. 丝印/装配：`BAT 档勿插 USB`、`充电时请切 USB 档`、B+/BM/B− 极性、J8 Pin1–4、J9 a/b/c、J4–J7 1/2/3、5V_OUT 0.25A/3.3V TTL、SW1 BAT/USB/OFF 等（IF-04/SRV-02/03）。
7. ERC 卫生：处理 J8/J9 filter 或改用专用符号；决定 14 个 four-way 是否清理/豁免；开启 ignored checks 后保留记录；确认 U17 ST/NC 偏差。

### 8.4 采购 / 样机（不都要求投板前关闭，但需登记）

- U1 MP2672A 数据手册/OTP/库存；U8 BMI088、U9 ADXL375 订购号/库存；L2/L3 XAL4030-332ME（Coilcraft 基本型号可能需补包装后缀，如 `XAL4030-332MEC`/`MEB`，采购确认）；U19 TLV76701DRVR；U17 LM66100DCKR；J8 Molex 53261-0471/线束；J9 HX25418-3A；SW1 JS203011SCQN 样品；PAD/PCB 板厚/铜厚；5V/3A/2A 适配器/线缆矩阵；触发装置 2.4W 实测；BMS 过放阈值；7V 舵机规格。
- 采购/样机项与 04 的板尺寸决策、EOL 工装、3D 夹紧件同步推进。

---

## 9. 复现命令与证据索引

```bash
# 1) 独立 ERC（临时副本，不改工作副本）
cp -a "/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板/." /tmp/rv2/erc_orig/
cd /tmp/rv2/erc_orig
kicad-cli sch erc --severity-all --format report -o /tmp/rv2/erc_orig_report.txt "飞镖视觉载板.kicad_sch"

# 2) 独立重导网表并比较
kicad-cli sch export netlist --format kicadsexpr -o /tmp/rv2/reexport.net "飞镖视觉载板.kicad_sch"
# 与工作副本 .net 比较：327 comps / 139 nets / 770 nodes / 0 差异

# 3) 在临时副本启用默认忽略的 4 项（修改 .kicad_pro 的 rule_severities 为 warning）
kicad-cli sch erc --severity-all --format report -o /tmp/rv2/erc_enabled.txt "飞镖视觉载板.kicad_sch"
# 结果：16 warnings = 14 four_way（与基线相同）+ 2 footprint_filter（J8/J9）；无 single_global/SPICE

# 4) 基线对比
# baseline.net（703700a 连通性）与工作副本 .net 解析；
# 结果：124->139 nets；289->327 comps；663->770 nodes；43 add/5 remove
```

- 本报告使用的解析/复核脚本在 `/tmp/rv2/`（`parse_net.py`、`parse_sch.py`、`netdiff.py`、`inspect.py`；临时文件，不属于交付物）。
- 证据文件：`工作区/baseline/final_diff.txt`、`工作区/sch/飞镖视觉载板/*.net`、`*.ERC.txt`、`工作区/bom/verify_report.txt`、`工作区/libs/verify/*`、`04_pcb_tooling.md`。
- 独立重导的临时 PDF：`/tmp/rv2/new_sch.pdf`（仅用于图面检查；不写入项目）；当前工作副本 PDF 仍是 703700a 旧版。

---

## 10. 给 Lead 的建议动作顺序

1. **先做 30×50/位号决策**（04 报告）：若选择放宽尺寸/结构且保留 327 位号，则将当前网表（`16110b8b...`）作为候选冻结基线；若选择削减位号/改封装，先改图、重导网表、重跑 04，再冻结。**不要在两方案未定时把当前网表当成最终 layout 输入。**
2. **把候选 BOM 复制进工作副本**并复核；确认 J1 Qty=2、DNP=C79/D4、U17 ST=NC、U11 TLV3201、无 J2/J3/Q20/R82/R14；记录 SHA。
3. **同步需求/说明/选型/补充单**：按 §7.3-12 的清单更新，尤其是 U11 比较器、U10 6.54V、6V 档/7V 舵机、5V_CORE 0–60°C、D4 DNP、J1 MPN、3V3_IMU 预算、PWR-03/08、J8 Molex、6V 档≤6.000V 口径；为 cutoff 单点/Q12/Q3/U6 反灌等写偏差/接受页。
4. **图面整理并重排 20 区**：把临时右列搬入区；修标题（R64 组 10k typo、计数、J2/J3 旧字样）；补/改 U6_OE、RV1、J8/J9 符号、U17 偏差说明、TP36/37/41 的 Description（A/K 精确节点）；重导网表证明无连接变化；重导 ERC/PDF/PNG/说明/BOM。
5. **结构/3D 与安全互锁**：完成 BAT 档 USB 物理互锁/挡盖（PWR-03 硬性）、SW1 夹持/拨柄、J8/J9/电池线/PAD/30×50/夹紧件 3D 检查；J8 线束首件试插、SW1 首件逐档/B-B-M 测试。
6. **样机/EOL**：按 02 §9 执行 cutoff 6.30/6.80V 跳闸/保持/复位、模式禁充、U6 OE、U10/U11 OVP、5V_CORE/5V_SERVO 环路与阶跃、触发 2.4W、Q1 浪涌、U6 反灌、**J8.4 的 IEC 61000-4-2 ESD（同步监测 U17.6/U17.3 与 5V_CORE）**、5V/3A 输入预算、3V3_IMU 上电/纹波、D4/J1.19 故障钳位、U1 MP2672A 手册核对；记录并回写残余。
7. **最终冻结**：确认 §7.2 的残余均有正式接受/实测结论、§8.3 的图面/文档/BOM/结构关闭后，再给原理图冻结版本号；冻结后任何改值/改封装/改网名都要重新做本轮网表 diff + ERC + BOM 校验。

---

### 附：独立复核的“未发现错误”要点（供快速抽查）

- 5V_IND：Q6.3→5V_IND_IN；U19.4/6（EN/IN）短接；U19.1 OUT→5V_IND；R113/R114→FB；U19.3/5/7=GND；C76 输入 1µF；C77/C78 去耦；5V_IND 未与 5V_IND_IN 短接。
- OVP_5V：U11.1 OUT→R83→Q21.B；U11.2 GND；U11.3 IN+←R80/R81/C61；U11.4 IN−←U18.2；U11.5 5V_CORE；U18.1 5V_CORE、U18.2 OUT、U18.3 GND；Q20/R82 不在网表。
- OVP_SERVO：U10 引脚/REF 分压 C62 10nF；R85 1.62k；U10 描述/标题 6.54V。
- 5V_CORE：R12 56.2k（上）、R13 10.2k（下）、C79 跨接（DNP）、TP16/U2.4；R14 删除；5V_BUCK 无 R14。
- cutoff：Q1 源 B+、漏 BAT_SW、栅 AO_GATE、C81/R93；AO_SRC 由 SW1 7-8 在 BAT 接地；U6 OE 由 EN_SV→Q24；C80 在 V_CUT；C63 0805 50V。
- UART：J8.1 RX_PORT/R107/J1.5；J8.2 TX_PORT/R106/J1.4；TP79/80 在 SoC 侧；R108/R109 3V3_CORE；F1→U17→UART_5V；U17 CE=VOUT、VOUT=J8.4；D8/C70/C71；J9.1 GND/2 5V_CORE/3 NC；C65/C66。
- IMU：SPI 拆分三网 + R110–R112；U12 A/B/Y=SPI_MOSI_IMU/ADXL_CS/ADXL_SDI；U9.13 仅 ADXL_SDI；U13/U14/U15 ESD 通道；R59–R61 4.7k；C67/C68。
- PWM：R63 270R 到 J4.1/R64/U16.1/TP88；PWM_RAW=U6.3 经 R63；R62/65/68/71 10k 输入下拉；R64/67/70/73 100k 连接器侧；U16.1/2/4/5 通道、.3 GND、.6 NC；C72–C75 V_SERVO。
- 电池：PAD1.1/1.2=B+；PAD2.1/2.2=GND；PAD3.1=BM；BM=R28.1/TP27.1/U1.9 via R28.2；J2/J3 不在网表。
- SW1：1=OFF_N、2=USB_N、3=GND、4=BAT_N、5/6=NC、7=AO_SRC、8=GND；与 C&K COM=3/7 真值表一致。
- 新库：DartVision 新增 TLV3201/TPD4E1B06/REF3025/SW_JS203011SCQN/BATT_PAD_MAIN/BATT_PAD_BM，已被 `.kicad_sch` 嵌入并解析；封装 pad 数/编号与符号一致；`libs` SHA 与工作副本一致。
