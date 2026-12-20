# 03 接口、器件与 BOM 修复分析（飞镖视觉载板）

- 项目：`/home/lou/文档/RV1103载板`（以下简称“项目”）
- 基线：`703700a`（2026-12-21 00:40；当前工作树中 `飞镖视觉载板_补充需求单.md`、`RoboMaster  开发板 C 型用户手册.pdf` 为未跟踪输入）
- 输入依据：`/home/lou/文档/RV1103载板_逐区审阅/` 下 core、charger-in、charger-core、adc、imu-bmi、imu-adxl、pwm-conn、pwm-driver、power-mode、led-test、charger-status 等报告；项目实际文件 `原理图/飞镖视觉载板/飞镖视觉载板.kicad_sch/.net/_BOM.csv`、`原理图说明.md`、`DartVision.kicad_sym`、`DartVision.pretty/`；根目录 `飞镖视觉载板_需求单.md`、`核心IC选型.md`、`飞镖视觉载板_补充需求单.md`、`核心板22pin_IO分配核对.md`；《RoboMaster 开发板 C 型用户手册》4pin UART 章节。
- 性质：**只读分析、方案与 BOM 修复清单**；本报告不修改任何项目文件。文中给出的位号、MPN、封装、网络和 BOM 行均按“可直接落到 KiCad + BOM”的粒度编写，但最终必须由原理图负责人改图、重导网表/ERC/BOM/PDF 并按 §4.5 验证。

---

## 0. 结论摘要（最终决策）

按本文修改后，**接口与 BOM 层面可以进入 layout**；但必须同时关闭：CORE 区原有 16 处非连接交叉、`pwm_conn` 4 个导线岛、20 区/每区交叉 ≤5 的验收口径，以及 §9 的样机/3D/采购事项。**本文不替 fix-safety 决定 U6 OE 逻辑**；U6 相关 BOM/引脚只在 §6.5 说明。

| # | 问题 | 最终决策 | 关键料号 / 封装 | 对 BOM / 网络的影响 |
|---:|---|---|---|---|
| 1 | 电池接口直焊 | 删除 J2、J3；新增 `PAD1`=B+、`PAD2`=B−、`PAD3`=BM；B− 仍为 `GND` 网络，BM 显式命名 `BM`；保留 TP1/TP18/TP27 | 自定义符号 `DartVision:BATT_PAD_MAIN`/`BATT_PAD_BM`；封装 `DartVision:BATT_PAD_MAIN_2xPTH`（2×2.2 mm 孔、4.5 mm 焊盘、7.62 mm 间距）+ `DartVision:BATT_PAD_BM_1xPTH`（1.5 mm 孔、3.0 mm 焊盘） | 删 2 个位号（J2/J3），加 3 个 PAD；PAD 为非采购 PCB 特征，建议保留 2 行 BOM 以利装配 |
| 2 | 4pin XH1.25 UART 调试口 | 新增 J8：Molex PicoBlade **53261-0471**，1.25 mm、4P、卧式 SMT；Pin1=RXD→J1.5，Pin2=TXD→J1.4，Pin3=GND，Pin4=5V_OUT；保留 TP79/TP80 | J8 `53261-0471`／`Connector_Molex:Molex_PicoBlade_53261-0471_1x04-1MP_P1.25mm_Horizontal`；5V：`U17 LM66100DCKR`＋`F1 1206L025YR`＋`D8 PESD5V0S1BL,315`；TX/RX：`R106/R107 33Ω`＋`D5/D6 PESD5V0F1BL,315`＋`R108/R109 4.7k` 上拉 | 新增 13 个位号；新增 `UART2_TX/RX`（SoC 侧）与 `UART2_TX_PORT/RX_PORT`、`UART_5V_IN`、`UART_5V` 网络 |
| 3 | 飞镖触发装置 5V | 新增 J9：**HX25418-3A**（HX/红星，3P 2.54 mm 板端公针、带锁扣/耳）；Pin1=a=GND，Pin2=b=+5V（5V_CORE），Pin3=c=NC；本地 C65 10 µF＋C66 100 nF | `HX25418-3A`／`DartVision:HX25418-3A_1x03_P2.54mm_Vertical`；C65 `CL21B106KOQNNNE`（0805 10 µF 16 V）、C66 `CL10B104KB8NNNC`（0603 100 nF） | 新增 3 个位号；J9.3 标 NC；5V_CORE 电路不变 |
| 4 | BOM 全面纠错 | J1→PPTC111、U11→TL431BL3T、U1 保留 -0000 删除 -000E 分支、L2/L3→XAL4030-332ME、R40→1206 0.25 W、R28 单独 0.5 W、R63/66/69/72→270Ω 1206、R97 Alternate 改 0805、2N7002→2N7002LT1G/115 mA、D4→DNP+MMSZ4678T1G、CL* 厂牌→Samsung | 见 §4.2、§4.3、§4.4 | 修改现有约 30 行；删除 J2/J3；新增 15 行；预计 143 行 / 327 位号（含 PAD；以重导为准） |
| 5 | IMU 修复 | R59/R60/R61 100k→4.7k；U12 单门 OR；R110–R112 33Ω；U13–U15 4 通道 ESD；C68 补 BMI088 VDDIO 100 nF；新增 3V3_IMU 核算文件 | U12 `SN74LVC1G32DBVR`（SOT-23-5）；U13–U15 `TPD4E1B06DCKR`（SC70-6）；C67/C68 100 nF；R110–R112 33Ω 0603 | 新增 9 个位号；SPI 网络拆分出 `SPI_SCLK_IMU`/`SPI_MOSI_IMU`/`SPI_MISO_IMU`、`ADXL_SDI` |
| 6 | PWM/舵机接口 | R63/R66/R69/R72 100Ω→270Ω（保护 U6 ±25 mA）；R62/R65/R68/R71 100k→10k 采纳；U16 4 通道 ESD＋C72–C75 每路 100 nF；J4–J7 pinout/丝印固定 | U16 `TPD4E1B06DCKR`；R63 etc. `RC1206FR-07270RL`；R62 etc. `RC0603FR-0710KL`；C72–C75 100 nF | 新增 5 个位号；J4–J7 BOM Description 增加 pinout；U6 OE 逻辑仍归 fix-safety |
| 7 | 其他接口/文字 | TP36/37/38/41 描述、TP 通用行、TP 缺号、PWM_CONN/CHARGER 区标题、J4–J7 丝印、需求/说明同步 | 见 §7、§8 | 见 §7、§8 |

**新增/删除位号总账（按本文全部采纳）**：删除 J2、J3；新增 `PAD1–PAD3`、`J8`、`J9`、`U12`、`U13–U17`、`F1`、`D5`、`D6`、`D8`、`R59–R61`、`R62`、`R65`、`R68`、`R71`、`R106–R112`、`C65–C75`，共 **40 个新位号**；位号总数 289−2+40=**327**（含 PAD；J1 Qty=2，物理件数 328）。BOM 预计 **143 行**（C65/C66/C67/C68/C69/C70/C71/C72–C75 并入现有 10 µF/1 µF/100 nF 组；PAD 2 行；其余新增 13 行；R28 从原 100R 组拆出）。若 BOM 设为“仅采购”，可把 PAD 行排除，则为 324 位号/141 行，但装配图必须另行标注 PAD。

---

## 1. 电池接口直焊（删除 J2、J3）

### 1.1 删除对象与文件级动作

| 对象 | 当前证据 | 动作 |
|---|---|---|
| J2 | 原理图 `charger_in` 区，`Connector_Generic:Conn_01x02`，Value/MPN `XT30PW-M`，Footprint `DartVision:XT30PW-M`；BOM 第 21 行；网表 `B+` 含 J2.1、`GND` 含 J2.2 | 删除符号、BOM 行、网表节点；删除 `DartVision.pretty/XT30PW-M.kicad_mod`；无项目内 3D 模型可删（该封装本来就无 3D），但要在 3D 检查中记录 J2 已不存在 |
| J3 | 原理图 `charger_core` 区，`Connector_Generic:Conn_01x03`，Value `BAL 3P`，MPN `61300311121`，Footprint `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical`；BOM 第 22 行；网表 `Net-(J3-Pin_2)` 含 J3.2/R28.1/TP27.1，J3.1/J3.3 为 unconnected | 删除符号、BOM 行、网表节点；J3 使用 KiCad 标准封装和标准 3D，删除实例即可，不需要删库文件；删除 `unconnected-(J3-Pin_1/3)` 两个 NC 网络 |
| 区域标题 | `飞镖视觉载板.kicad_sch:8488` “CHARGER_CORE … + J3 BM-only + TP27”；`:8587` “CHARGER_IN … J2 main …; J3/BM in charger_core” | 改为 “PAD3 BM direct-solder pad + TP27; no J3” / “PAD1/PAD2 direct-solder B+/B−; no J2; PAD3 in charger_core” |
| 文档/需求 | `原理图说明.md:38`（charger_in 行含 J2）、`:40/160`（J3 仅 BM）、`:195`（J2 热清单）；`核心IC选型.md:69`（J3 B+/GND 硬并联）；`需求单:527` 等 | 同步改为 PAD 方案；删除 “J3 仅 BM”“J3 B+/GND 硬并联”两种互相矛盾的历史表述 |

### 1.2 直接焊线焊盘：位号、符号、封装、尺寸

建议引入两个专用符号、两个专用封装。库路径沿用项目现有 `DartVision` 映射（`sym-lib-table:226`、`fp-lib-table:158`，均指向 `${KIPRJMOD}` 下文件），**不需要改库表**，只需向 `DartVision.kicad_sym` 加符号、向 `DartVision.pretty/` 加封装，并同步 `.kicad_sch` 的内嵌 `lib_symbols`。

| 位号 | 网络 | 符号 | 封装（新文件） | 焊盘/孔径/间距 | 载流 | BOM |
|---|---|---|---|---|---|---|
| `PAD1` | `B+` | `DartVision:BATT_PAD_MAIN`（2 pin passive，pin1/2 都接 B+） | `DartVision:BATT_PAD_MAIN_2xPTH` | 2× PTH，焊盘 4.5 mm、钻孔 2.2 mm、间距 7.62 mm；可选 2× NPTH 1.5 mm 应变释放孔 | 主回路 ≥5 A | 非采购 PCB 特征；建议进 BOM（MPN 写 `PCB pad (no purchased part)`） |
| `PAD2` | `GND`（即 B−） | `DartVision:BATT_PAD_MAIN`（2 pin passive，pin1/2 都接 GND） | `DartVision:BATT_PAD_MAIN_2xPTH`（同 PAD1） | 同上 | 主回路 ≥5 A | 同上 |
| `PAD3` | `BM` | `DartVision:BATT_PAD_BM`（1 pin passive） | `DartVision:BATT_PAD_BM_1xPTH` | 1× PTH，焊盘 3.0 mm、钻孔 1.5 mm；可选 1× NPTH 1.0 mm 应变释放孔 | 仅均衡/采样，≤50 mA | 非采购 PCB 特征；建议进 BOM |

**封装实施要点（可直接画 `.kicad_mod`）**

- `BATT_PAD_MAIN_2xPTH`：
  - pad 1/2：`thru_hole`，`roundrect` 或 `oval`，size 4.5×4.5 mm，drill 2.2 mm，位置 `(-3.81, 0)`、`(+3.81, 0)`（7.62 mm 间距）；层 `*.Cu *.Mask`；不要 paste（手焊）。
  - 选配应变释放：2× NPTH 1.5 mm，位于 `(±3.81, +3.8)`，供扎带/线夹穿过；若结构不用可删，但 3D/装配必须体现“线缆不拉焊盘”。
  - 外框/ courtyard 约 15×11 mm；F.Silk 画外框、极性三角与“BAT”字样；`attr through_hole`。
  - 1 脚用方形焊盘，作为装配定位；PAD2 与 PAD1 用同一封装，丝印极性由板级丝印区分。
- `BATT_PAD_BM_1xPTH`：
  - pad 1：`thru_hole`，3.0 mm 圆/方焊盘，drill 1.5 mm；1× NPTH 1.0 mm 在 `(0, +3.0)` 作应变释放；courtyard 约 5×6 mm。
- **3D**：PAD 是裸焊盘，不需要器件 3D；但 3D/装配报告必须包含电池引线（线径/弯曲半径/应力释放/与核心板/3D 夹紧件/舵机线/UART 口/触发线的干涉）。J2 的 `XT30PW-M` 封装文件删除后，确认 `fp-lib-table`/原理图无残余引用。
- **为什么不用 TP 焊盘代替**：TP1/TP18/TP27 是 1.0 mm 测试焊盘，仅可测压，不能承受 5 A 或电池线机械拉力；必须新增 PAD，TP 仅作测压点保留。

### 1.3 网络、极性与测试点

| 网络 | 新增/保留节点 | 说明 |
|---|---|---|
| `B+` | PAD1.1、PAD1.2、C19.1、C20.1、TP1.1、Q1.1/2/3、U1.10、C36.2、C37.2、Q15.2、Q31.2、Q7.2、R1.2、R2.2、R3.2、R35.2、R5.2 | 删除 J2.1；B+ 是电池正极，直接到 Q1 高边源极/U1 BATT；保留 TP1 |
| `GND`（B−） | PAD2.1、PAD2.2、TP18.1、C19.2、C20.2、U1.13/PGND、U1.6/AGND 等原有 GND 节点 | 删除 J2.2；**B− 不新建独立网络**，直接并入 GND，避免分割地/增加压降；丝印写“B− = GND” |
| `BM` | PAD3.1、R28.1、TP27.1 | 原 `Net-(J3-Pin_2)` 改名/加标签 `BM`；只经 R28（100 Ω 0.5 W）到 U1.9 MID 与 C35；不得承载主回路电流 |

- **TP 保留/使用**：
  - `TP1` = B+，`TP18` = GND（B−），`TP27` = BM；三者在 BOM 第 110 行通用 TP 组中，Qty 不变。不要删。
  - 首件测压用 TP1–TP27 测上节、TP27–TP18 测下节；主回路大电流/线损测量仍用 PAD1/PAD2 本身或靠近 PAD 的铜皮，不用 1.0 mm TP 过流。
  - 建议在 `原理图说明.md` 的 TP 映射表里把 TP1/TP18/TP27 标为 `B+ / GND(B−) / BM`；BOM 通用 TP 行描述改为“Test point 1.0 mm; see TP map (TP1 B+, TP18 GND/B−, TP27 BM, TP79 UART2_TX, TP80 UART2_RX)”。
- **B− 命名**：不要加全局 label `B-`，否则会与 GND 分成两个网络。若 PCB 希望保留 `B-` 书写，用文字注释/丝印，不用网络标签；如确实需要独立铜皮网络，只能用 net-tie 单点连接并有明确载流/压降论证，本板不建议。

### 1.4 BOM 处理

- 删除 BOM 第 21 行 J2、第 22 行 J3；同步删除 `DartVision.pretty/XT30PW-M.kicad_mod`。
- 建议新增 2 行（非采购 PCB 特征；详见 §4.3）：
  - `PAD1 PAD2` / `B+ / B-` / MPN `PCB pad (no purchased part)` / Footprint `DartVision:BATT_PAD_MAIN_2xPTH` / Qty 2 / DNP N；
  - `PAD3` / `BM` / MPN `PCB pad (no purchased part)` / Footprint `DartVision:BATT_PAD_BM_1xPTH` / Qty 1 / DNP N。
- 若公司 BOM 只允许采购物料，则把 PAD 行设为“Exclude from BOM”，把 PAD 规格移到装配图；此时 BOM 位号数比本文总账少 3，但原理图/PCB/装配图仍必须有 PAD1–PAD3。
- `J1` 仍为 B+/GND 相关器件，不因删 J2/J3 改动；`C19/C20`、`C36/C37` 等 B+ 电容保留。

### 1.5 丝印、装配与首件测压（必须落到文件）

**极性/颜色/线序（建议在 PCB 丝印 + 装配图 + 说明三处同时写）**

| 焊盘 | 网络 | 电池包引线颜色 | 线规 | 丝印 |
|---|---|---|---|---|
| PAD1 | B+ | 红 | 18 AWG（≥5 A 主回路） | `B+ RED` / `+` / `BATT+` |
| PAD3 | BM | 白（或黄，与包厂统一） | 22 AWG（仅均衡/采样） | `BM WHITE` / `2S MID` / `BAL ONLY` |
| PAD2 | B−/GND | 黑 | 18 AWG（≥5 A 主回路） | `B− BLACK` / `GND` / `-` |

**装配前首件测压（强制工序，写入装配文件/测试记录）**

1. 未焊到载板前，逐节测量电池包：`B+–BM` 与 `BM–B−` 均应在 3.0–4.2 V（约 3.7 V/节）；两节压差 >0.1 V 先均衡/拒收；`B+–B−` 约 7.4 V（满电 8.4 V）。
2. 确认线色/线序与丝印一致，B+ 红、B− 黑、BM 白；用万用表通断确认 BM 只到中点、不是 B+/B−。
3. 焊接顺序建议：**先 BM、再 B−、最后 B+**；使用夹具/绝缘垫，避免三根线同时碰触；建议电池包出厂时引线端已预镀锡并套热缩管。**不建议带电焊接**；若必须带包焊接，由具备资质人员操作并加临时保险丝/限流，禁止短接。
4. 焊后立即测量：TP1–TP27（上节）、TP27–TP18（下节）各约 3.7 V；TP1–TP18 约 7.4 V；确认无 B+/B− 反接、无 BM 对 B+/B− 短路。
5. 打胶/扎带应力释放；检查焊点无虚焊、无毛刺、无连锡；整机 3D 检查线缆不拉焊盘、不遮核心板/3D 夹紧件/舵机/UART/触发口。
6. 首件记录：日期、电池包编号、两节电压、环境温度、焊后电压、测试人；BOM/装配图/SOP 中写明“取消连接器防呆后，极性靠丝印+首件测压+装配顺序保证”。

### 1.6 电池包侧处理

- 按补充单 §1：**包侧也改为裸线，不保留载板侧连接器**；电池包引线为 3 根飞线：
  - B+ 红 18 AWG、B− 黑 18 AWG、BM 白/黄 22 AWG；长度 80–100 mm（以整机 3D/走线为准），剥线/镀锡 5–6 mm，热缩管标识；
  - 包侧不装板端连接器；如果成品包自带连接器，剪线/换线时必须保留 BMS/保护板，**不得绕过保护板，不得焊裸电芯极耳**；
  - 成品 2S 包与“两个 1S 保护包串联+中点”两种都兼容；两个 1S 包必须同型号/同容量/同内阻/同批次，且 1S 保护板厂家书面确认可串联充放电；中点 BM 只做均衡/采样，不做主回路；
  - 包侧引线做应力释放（扎带/热缩/3D 夹紧），避免拉到 PAD 焊点；电池包外置，不占 30×50 包络（MECH-05）。
- 若采购只能提供“带 3-pin 平衡头”的成品包，则按补充单待确认项 4.2 由甲方确认包侧是否保留连接器；**载板侧仍按 PAD 直焊**，包侧连接器到 PAD 之间用 3 根飞线，不改变载板方案。

### 1.7 载流/铜箔/过孔/布局要求（layout 必须落实）

- B+/B− 主回路 ≥5 A：焊盘 2×2.2 mm 孔 + 4.5 mm 焊盘；建议 2 oz 外层或 1 oz + 宽铜：
  - 1 oz 外层 5 A/10 °C 温升约需 2.8 mm 宽；2 oz 约 1.4 mm 宽；建议 B+ 从 PAD1 到 Q1/C19/C20 用 ≥3 mm 宽（1 oz）或 ≥2 mm（2 oz）铜皮，B− 直接进 GND 平面并加 ≥6×0.3 mm 过孔（如换层）。
  - PAD 的 PTH 孔壁本身连接多层；铜皮/过孔仍按 5 A 校核；避免只靠细走线或单个过孔。
- BM 走线只需 ≤50 mA，0.25–0.3 mm 宽即可；从 PAD3 到 R28.1/TP27 尽量短，远离舵机/电感大电流回路。
- PAD 位置/出线方向：建议放在电池进线侧板边，B+ 与 B− 分列、间距 ≥5 mm；BM 靠 B− 侧但独立；避免 B+ 焊盘与 B− 焊盘并行过近，防止连锡/线缆短路。首件/3D 检查 30×50 包络和出线。
- 电池线不得由 PAD 焊点承受拉力（MECH-02）；用 NPTH 扎带孔/3D 夹紧件固定；导线弯曲半径满足硅胶线要求。

---

## 2. 4pin XH1.25 UART 调试口

### 2.1 连接器 J8 选型

**最终选择：Molex PicoBlade 53261-0471**（1.25 mm、4 circuit、单排、卧式/直角、SMT、带摩擦锁扣、1 A/125 V、-40…+105 °C，mated height 3.4 mm）。它有公开数据手册、KiCad 官方封装与 3D、可采购；比无公开规格的 1.25T-7-4AW 更适合作为正式 BOM 料号。

| 项目 | 内容 |
|---|---|
| 位号 | `J8`（J2/J3 删除后 J 位号重新排；J8 在 J1–J7 之后，不与现有冲突） |
| 制造商/MPN | Molex / `53261-0471`（订货号 `0532610471`） |
| 封装 | `Connector_Molex:Molex_PicoBlade_53261-0471_1x04-1MP_P1.25mm_Horizontal`（已存在；含 2 个 MP 固定焊盘和官方 3D） |
| 安装/方向 | 卧式 SMT，插口朝板边；Pin1 在封装 -X 端（俯视左端）；Pin1 方形焊盘/丝印“1”三角必须与板边方向一致。KiCad 封装/3D 的插口朝向需在 layout 前复核（本文按 -Y 为朝外；若实际相反，整组旋转 180°，Pin1 仍在 -X） |
| 配套插头 | Molex `51021-0400` 4P 胶壳 + `50079-8000`（26–28 AWG）/`50058-8000`（28–32 AWG）端子；或甲方现成的 PicoBlade 兼容 4P 线束 |
| 额定 | 1 A/125 V（Pin4 5V 限流 0.25 A，余量足够）；1.25 mm 间距；4P |
| LCSC | `C240847`（库存需采购复核；也可查 `C696092`） |
| BOM 行 | 见 §4.3；MPN/Manufacturer/Footprint/LCSC 必须一致 |

**pin1 方向与手册线序**

- 手册 4pin UART（UART1）线序：Pin1=RXD、Pin2=TXD、Pin3=GND、Pin4=5V。
- 本板落到 J8：
  - **Pin1 = RXD（板端输入）→ J1.5（UART2_RX）**；
  - **Pin2 = TXD（板端输出）→ J1.4（UART2_TX）**；
  - Pin3 = GND；
  - Pin4 = 5V_OUT（来自 5V_CORE 经限流/防反灌，见 §2.3）。
- 注意：J1 的脚序是 4=TX、5=RX，与 J8 的 Pin1=RXD/Pin2=TXD 相反；**必须交叉接到 33Ω 串阻**，不能按 J1.4→J8.1、J1.5→J8.2 直连。J8 Pin1 方向在封装上固定为 -X；PCB 丝印在 Pin1 端画“1/RXD”，Pin2“TXD”，Pin3“GND”，Pin4“5V OUT”。
- 与 C 型板原装 `1.25T-7-4AW` 线束的机械互配性：二者同为 1.25 mm 4P，但锁扣/防呆可能不同；**首件必须用实物插头试插**。如果必须直接沿用 C 型板原装线，请改选 1.25T-7-4AW 并重新核对封装/pin1；本文主选 Molex 是因为公开规格书/KiCad 封装/采购更可控，且插头可重新做线。

### 2.2 网络与 TP79/TP80

| 网络 | 节点 | 说明 |
|---|---|---|
| `UART2_TX` | J1.4、TP79.1、R106.1 | 原 `Net-(J1-UART2_TX)` 明确命名；TP79 保留在 SoC 侧 |
| `UART2_RX` | J1.5、TP80.1、R107.1 | 原 `Net-(J1-UART2_RX)` 明确命名；TP80 保留在 SoC 侧 |
| `UART2_TX_PORT` | R106.2、J8.2、D5.1、R109.1 | 连接器侧 TXD；R109 4.7k 上拉到 3V3_CORE |
| `UART2_RX_PORT` | R107.2、J8.1、D6.1、R108.1 | 连接器侧 RXD；R108 4.7k 上拉到 3V3_CORE |
| `UART_5V_IN` | F1.2、C69.1、U17.1 (VIN) | 5V_CORE 经 PTC 后、理想二极管前 |
| `UART_5V` | U17.6 (VOUT)、U17.3 (CE)、C70.1、C71.1、D8.1、J8.4 | 对外 5V_OUT；CE 接 VOUT 实现反向阻断 |
| `GND` | J8.3、D5.2、D6.2、D8.2、C69/C70/C71.2、U17.2/4/5 等 | 按原理图 GND 母线 |

- R106/R107 33Ω 放在 J1 与 J8 之间，TP79/TP80 保持在 J1 侧（SoC 输出/输入侧）；这样既保留原测试点，又能在连接器侧测到经过串阻后的波形。J8 的 Pin1/Pin2 也可直接探针测量。
- 三条 ESD（D5/D6/D8）都放在连接器侧；R108/R109 上拉也放在连接器侧（3V3_CORE），使未插线时 RXD/TXD 有确定高电平；33Ω 隔离 SoC。
- 不要新增 UART 控制器；UART2 仍是核心板固件调试/调参串口，默认 115200 8N1、无流控；J8 只是电气分接。固件/设备树必须确认 J1.4/5 的 pinmux 仍为 UART2，不与其它功能冲突。

### 2.3 Pin4 5V：限流 + 防反灌 + ESD

**最终方案（推荐）：理想二极管 U17 + PTC F1 + TVS D8**。不用普通肖特基作为主方案，原因是肖特基在 0.25 A 下约 0.35–0.45 V 压降，会使 Pin4 低于 4.5 V；LM66100 的 79 mΩ 理想二极管把压降降到约 20 mV，既保住 5V 又实现反向阻断。

| 位号 | 型号/MPN | 封装 | 连接 | 作用/选型依据 |
|---|---|---|---|---|
| F1 | Littelfuse `1206L025YR`，0.25 A hold / 0.5 A trip / 16 V，Rmin 0.55 Ω，R1max 2.3 Ω | `Fuse:Fuse_1206_3216Metric`（1206） | 5V_CORE → F1.1；F1.2 → `UART_5V_IN` | 对外限流/短路保护；0.25 A 保持（20 °C），60 °C 降额约 0.15–0.2 A，采购/实测确认；16 V 耐压覆盖 USB 5.5 V 故障 |
| U17 | TI `LM66100DCKR`，1.5–5.5 V、1.5 A、79 mΩ @5 V，反向电流阻断（CE=VOUT），SC70-6 | `Package_TO_SOT_SMD:SOT-363_SC-70-6` | 1=VIN→`UART_5V_IN`；2=GND；3=CE→`UART_5V`；4=NC→GND；5=ST→GND；6=VOUT→`UART_5V` | 外部 5V 从 Pin4 反灌时，CE>VIN 关断；板端 5V_CORE 存在时低损耗导通；5.5 V 推荐上限、绝对最大 6 V（USB 档 5V_CORE 故障上限 5.5 V，仍留 0.5 V 到绝对最大值） |
| D8 | Nexperia `PESD5V0S1BL,315`，5 V 双向 ESD，SOD-882 | `Diode_SMD:D_SOD-882` | `UART_5V` ↔ GND | Pin4 外部 ESD/热插拔瞬态；5 V 工作、双向、低电容；与 PTC 配合 |
| C69 | 100 nF 0603 50 V X7R，`CL10B104KB8NNNC` | `Capacitor_SMD:C_0603_1608Metric` | `UART_5V_IN` ↔ GND | 理想二极管输入高频旁路 |
| C70 | 1 µF 0603 25 V X7R，`CL10B105KA8NNNC` | 0603 | `UART_5V` ↔ GND | 输出储能/热插拔 |
| C71 | 100 nF 0603 50 V X7R，`CL10B104KB8NNNC` | 0603 | `UART_5V` ↔ GND | 输出高频旁路，靠近 J8 Pin4 |

**计算/指标**

- 输出电流：F1 0.25 A hold（20 °C）；建议软件/丝印标 “5V OUT ≤0.25 A（20 °C），≤0.15–0.2 A（高温）”。短路时 PTC 0.5 A trip，U17 1.5 A 额定，D8 5 V 钳位。
- 输出压降：`V_Pin4 ≈ 5V_CORE − I×(R_F1 + R_U17)`。
  - I=0.1 A：0.055 V + 0.008 V = 0.063 V → 5.0 V 时 4.94 V；5.15 V 时 5.09 V；4.75 V 时 4.69 V。
  - I=0.25 A：0.1375 V + 0.020 V = 0.157 V → 5.0 V 时 4.84 V；5.15 V 时 4.99 V；4.75 V 时 4.59 V。
  - 结论：**Pin4 是“跟随 5V_CORE 的限流 5V 输出”，不是独立稳压 5V**；调试器/外设必须接受约 4.6–5.1 V（USB 最低时可能 4.6 V）。若外设要求 4.75–5.25 V 严格 5V，需在调试线侧自带稳压或改用更高输入电压的适配器；本板不新增升压。
- 反向：外部在 Pin4 加 5 V，U17 关断；5V_CORE 不掉电、不被反灌；D8 钳位外部 ESD。Pin4 不能作为板子供电输入；丝印写“5V OUT ONLY / DO NOT BACKFEED”。
- 5V_CORE 预算：UART 对外最大 0.25 A（1.25 W）；典型调试器 <0.1 A；计入 §9 的 USB 5V/3A 预算。
- 低成本备选（不推荐为主方案）：`D7 1N5819HW-7-F`（Diodes，SOD-123，40 V/1 A）+ F1 + D8；输出约 4.4–4.6 V，优点是简单便宜；如果调试器可接受 4.4 V，可作为 cost-down。BOM 主方案不装 D7，以免与 U17 并联形成不可控旁路。
- **ERC/PWR_FLAG**：若 U17 符号把 VIN/CE 定义为 `power_in`/`input`，由于 `UART_5V_IN` 经 F1（passive）与 5V_CORE 隔开，ERC 可能报 “power pin not driven”；在 `UART_5V_IN` 加一个 PWR_FLAG（或把 F1 作为电源符号路径）并确认 `UART_5V` 由 U17.VOUT（power_out）驱动。重导 ERC 必须 0 Errors / 0 Warnings。
- 若 U17 缺货：可用 `TPS2595`/`LM66100` 同类理想二极管或“背靠背 P-MOS + 控制器”替代；不得直接用单颗 P-MOS 或单颗肖特基宣称“5V±5%”。

### 2.4 TX/RX 串阻、ESD、上拉

| 位号 | 型号/值 | 封装 | 连接 | 作用 |
|---|---|---|---|---|
| R106 | 33 Ω 1% 0603，`RC0603FR-0733RL` | 0603 | `UART2_TX`（J1.4/TP79）→ `UART2_TX_PORT`（J8.2/D5/R109） | 串阻限流/阻尼；与手册 UART1 33 Ω 一致 |
| R107 | 33 Ω 1% 0603 | 0603 | `UART2_RX`（J1.5/TP80）→ `UART2_RX_PORT`（J8.1/D6/R108） | 同上 |
| D5 | `PESD5V0F1BL,315`（Nexperia，5 V 双向，0.4 pF，SOD-882） | `Diode_SMD:D_SOD-882` | `UART2_TX_PORT` ↔ GND | 连接器侧 TX ESD；手册参考型号 |
| D6 | `PESD5V0F1BL,315` | `Diode_SMD:D_SOD-882` | `UART2_RX_PORT` ↔ GND | 连接器侧 RX ESD |
| R108 | 4.7 kΩ 1% 0603，`RC0603FR-074K7L` | 0603 | `UART2_RX_PORT` ↔ 3V3_CORE | RX 空闲上拉，防悬空误触发；未插线时高电平 |
| R109 | 4.7 kΩ 1% 0603 | 0603 | `UART2_TX_PORT` ↔ 3V3_CORE | TX 上拉；保持空闲高（SoC 输出三态/复位时） |

- **是否按手册 33 Ω + PESD5V0F1BL**：是。33 Ω 串阻、PESD5V0F1BL（0.4 pF）与手册 UART1 参考电路一致；本板只做 115200 调试，ESD 结电容、串阻对边沿影响可忽略。
- **4.7 kΩ 上拉**：采纳，但只放在连接器侧、上拉到 **3V3_CORE**（不是 3V3_IMU，避免给 IMU 磁珠后电源加负载/噪声）；未插线时 RXD/TXD 为确定高；SoC 未上电时上拉为 0 V，不会向 SoC 反灌。
- **47 pF 对地**：**不贴、不预留**。手册 47 pF 是边沿滤波/EMI 预留；本板 33 Ω + ESD 已够，115200 下 47 pF 无必要；省 2 个 0603 降低 30×50 密度。若后续 EMC 测试需要，可在 R106/R107 连接器侧补 47 pF（0603，C0G）。
- **TX/RX 3.3V TTL 限制**：J8 Pin1/Pin2 只允许 3.3 V TTL；禁止接 RS-232/RS-485 或 5 V 信号电平；Pin4 是 5 V 电源，不是信号。丝印写“3.3V TTL ONLY / 5V on Pin4 is power”。
- **带电插拔**：若外部 USB-UART 在载板 OFF 时仍带电，其 TXD 可能经 33 Ω 向 SoC RX 反灌；本接口不提供电气隔离。调试时应先给载板上电或使用不输出高电平的适配器；需在说明中写清。
- **TP79/TP80**：保持原样（SoC 侧）；BOM 通用 TP 行描述补充功能。TP79=TX，TP80=RX；测试时可用它们确认 SoC 侧波形，再用 J8 引脚确认连接器侧波形。

### 2.5 固件/说明

- UART2 与固件调试/调参共用；默认 115200 8N1、无流控；不新增 UART 控制器。
- 固件/设备树确认 J1.4/5 的 pinmux 为 UART2；J8 的 Pin1/Pin2 交叉关系写进 `核心板22pin_IO分配核对.md` 和 `原理图说明.md`。
- 说明中写：Pin4 5V 对外最大 0.25 A（受 PTC/温度降额），不可反灌；TX/RX 3.3 V TTL；不要接 RS-232；调试时先上电后插线。

### 2.6 布局/3D

- J8 放在板边、核心板投影之外；插口朝外；留出插头插拔和线缆弯曲空间（与核心板、3D 夹紧件、电池线、舵机插头、J9 触发线不干涉）。
- 封装为 SMT，底部/周围不要放高大器件；按 Molex 推荐焊盘/钢网；Pin1 丝印/三角清晰。
- U17/F1/D8/C69/C70/C71 靠近 J8，5V_CORE 到 F1 用 ≥0.5 mm 走线（0.25 A 足够，但为压降/热留余量）；ESD 器件尽量靠近 J8。
- 3D 检查：Molex 53261-0471 的 3D 模型 + 51021-0400 插头；确认插头高度 3.4 mm 与核心板/3D 夹紧件间隙。

---

## 3. 飞镖触发装置 5V 供电

### 3.1 连接器 J9 选型

**最终选择：HX（红星）`HX25418-3A`**，3P、2.54 mm、板端公针、直插 THT、带锁扣/耳、3 A/250 V、黑色 PA66；与触发装置自带“3-Pin 带耳杜邦口”排线匹配。板端公/母判断：按甲方描述“触发装置自带 3-Pin 带耳杜邦口（2.54 mm）排线”，默认该排线为母壳（杜邦母口），故载板取**公针**；如果实物为公针，则改为母座并镜像 Pin1 丝印，首件必须按压接实物核对。

| 项目 | 内容 |
|---|---|
| 位号 | `J9`（J8 之后的空号；不与 J1–J8 冲突） |
| 制造商/MPN | HX（浙江乐清红星）/ `HX25418-3A`；LCSC `C704568` |
| 封装 | 自定义 `DartVision:HX25418-3A_1x03_P2.54mm_Vertical`（或按实物改 `HX25418-3WA` 弯插） |
| 安装 | 直插 THT，立式；本体高约 11.8 mm、底边宽约 6.65 mm；若 3D 高度不允许，改 `HX25418-3WA` 弯插（LCSC `C704579`）并同步封装/丝印 |
| 引脚 | Pin1 = a = GND；Pin2 = b = +5V（5V_CORE）；Pin3 = c = NC（触发装置 UART，不接） |
| 1 脚方向 | 以封装/丝印为准：俯视 Pin1 在 -X 端、方形焊盘/“1”三角；锁扣/耳朝板内（+Y），线缆从板边（-Y）出；Pin1/2/3 与 a/b/c 一一对应 |
| 额定 | 3 A/250 V（0.48 A 触发 5V 有 6× 余量） |
| BOM | 见 §4.3；Description 必须含 a/b/c 与 UART NC |

- 与触发装置 3-Pin 带耳杜邦的配合：HX25418 系列是“杜邦带扣/带锁”2.54 mm 系统，按“带耳”排线选配；首件插合确认锁扣方向、Pin1 与 a 对齐、插拔力/保持力。若实物为普通无锁杜邦母壳，HX25418-3A 可能仍可插合但锁扣不起作用；若不能插合，则改用标准 `PZ254V-11-03P`（与 J4–J7 同）或 `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical`，但需另做防反/丝印说明。
- 为什么不选 `PZ254V-11-03P`：J4–J7 已用该 3A 2.54 mm 排针；触发口需要“带耳/带扣”配合，HX25418-3A 有锁扣/耳，且 3 A 足够；若 3D 高度紧张再评估弯插/标准排针。

### 3.2 接线、去耦与 5V_CORE 预算

| 网络/器件 | 连接 | 说明 |
|---|---|---|
| J9.1 | `GND` | a=GND，与主 GND 母线连接；不经过开关 |
| J9.2 | `5V_CORE` | b=+5V；直接取自 5V_CORE，不新增负载开关/稳压器（补充单 §3 明确） |
| J9.3 | NC（no_connect） | c=UART，悬空可接受；不新增 UART 控制器；触发装置阵营/颜色可在上电前 3 s 摇晃切换并掉电保存 |
| C65 | 10 µF 0805 16 V X7R，`CL21B106KOQNNNE`，`5V_CORE` ↔ GND | J9 本地储能/脉冲去耦；靠近 J9 Pin2/Pin3 |
| C66 | 100 nF 0603 50 V X7R，`CL10B104KB8NNNC`，`5V_CORE` ↔ GND | 高频去耦；靠近 J9 |

- **是否本地去耦**：建议加 C65+C66。触发装置 2.4 W（0.48 A）点亮约 5 s、可重触发，属于脉冲/阶跃负载；C65 10 µF 提供局部储能、C66 100 nF 抑制高频；5V_CORE 已有 C24 47 µF/C25 100 nF/C59 10 µF 等，C65 主要改善 J9 局部压降/噪声，不改变 5V_CORE 调节器，也不影响 2.4 W 布局余量（只是小电容，放在 J9 旁）。若空间极紧，可只保留 C66 100 nF，但建议保留 C65。
- **不新增串联器件**：不要在 J9 5V 路径串联二极管/PTC/负载开关；补充单要求 5V_CORE 电路不变、不新增负载开关。5V_CORE 走线/铜箔/过孔/热余量由 layout 按 0.48 A 峰值校核（见 §3.3）。
- **5V_CORE 预算（增量）**：触发 0.48 A + UART Pin4 最大 0.25 A = 0.73 A 增量（3.65 W 峰值若同时满）；BAT 档 U2 TPS563201 3 A 输出，核心板 1.5 A 峰值 + 0.73 A + U6/5V_IND 等仍接近 2.3 A，BAT 档有 3 A 余量；USB 档 5V_CORE=USB VBUS，还要带充电器（1 A 充电约 1.9 A 输入）+ 核心板 + 触发 + UART，**5V/3A 适配器可能不足**；这必须在 §9 用实测/适配器规格关闭，不能只靠 layout。
- **OFF 档**：5V_CORE=0，J9 无 5V；触发装置熄灭/静态低；BAT/USB 档 5V_CORE 有电，触发装置会被供电（补充单 §3 已接受，不增加开关）。

### 3.3 丝印、BOM、3D

- 丝印：`J9 TRIG 5V`；`1 a GND`、`2 b +5V`、`3 c NC(UART)`；`5V_CORE 0.48A max`；Pin1 三角/方盘；注意触发装置线序 a/b/c，防止反插。
- BOM 行：见 §4.3（`J9 HX25418-3A HX(红星) ... Qty 1 ... C704568 N`）；C65 并入现有 10 µF 行，C66 并入 100 nF 行。
- 3D：J9 立式 11.8 mm 高；触发线缆从飞镖头部到载板需预留弯曲/插拔/应力释放；不得与核心板、3D 夹紧件、舵机/电池线、J8 UART 口干涉；若高度不够改 `HX25418-3WA` 弯插并重新出 3D。
- layout：5V_CORE 到 J9.2 建议 ≥0.5–0.8 mm 宽（0.48 A），就近打 2–3 个 0.3 mm 过孔；C65/C66 紧贴 J9；J9 GND 回流短、不要穿过 IMU/相机信号地。

---

## 4. BOM 全面纠错

### 4.1 脚本扫描结果（BOM ↔ 网表 ↔ 器件属性）

方法：解析 `飞镖视觉载板.net`（S 表达式，289 个 comp、124 个 net）与 `飞镖视觉载板_BOM.csv`（130 行、289 个位号），展开每行 `Reference(s)`，逐位号比较 `Value/Footprint/MPN/Manufacturer`、`Qty`、`DNP`、`LCSC`、`Alternate`，并做封装/额定文本一致性筛查。结果如下（详见附录 A）。

| 检查项 | 结果 |
|---|---|
| BOM 行/位号/网表位号 | 130 行 / 289 位号；网表 289 个 comp；无缺/多/重复位号 |
| Qty vs 位号数 | 仅 J1：Qty=2，位号 1 个（有意：两排 1×11 排母）；其余一致 |
| BOM 字段与网表 | **仅 U11 的 MPN、Manufacturer 两字段不一致**：BOM `MP2672AGD-0000-Z` / `Monolithic Power Systems`，网表/原理图 `TL431BL3T` / `STMicroelectronics`（原理图正确，BOM 行错） |
| BOM DNP | 130 行全部 `N`；D4 应为 Y（见 §4.2） |
| LCSC 占位 | 122/130 行为“待核（采购前补）”；仅 8 行有真实 LCSC（C24/C29/J4–J7/U10/U11 等） |
| Alternate 占位 | 50 行为 `verify before order` 等，不是真实替代料 |
| 封装/额定文本矛盾 | 第 69 行 1206 但 Rating/Alternate 写 0603；第 103 行 0805 但 Alternate 写 0603 |
| 厂牌 vs MPN 前缀 | 12 行 `CL10/CL21/CL31...` 的 Manufacturer 写 `Murata`，实为 Samsung Electro-Mechanics |
| 2N7002 额定 | 9 个位号 / 7 行（Q8–Q14、Q24、Q29；BOM 行 35–39、48、53）写“300 mA”，onsemi 2N7002 规格为 60 V/115 mA/7.5 Ω |
| 无效 MPN | L2/L3 `XAL4020-332ME`（XAL4020 系列无 3.3 µH）；D4 `BZT52C1V8-7-F`（Diodes BZT52C 系列最低 2.0 V）；J1 `PPTC101LFBN-RC`（1×10，不是 1×11） |
| 替代料分支矛盾 | U1 `-0000` + 45 µF SYS，但 Alternate 写 `-000E + 4.7 µF SYS only` |
| TP 文字 | TP36/37/38/41 描述与 LED1–LED4 位号混淆；通用 TP 行无功能映射；TP 缺号未说明 |
| 其它 | R40 0603 0.1 W 功率不足；R28 均衡 0.17 W 用 1206 0.25 W 余量小；J2/J3 未删；D4 默认贴装无人核实漏电/钳位上限；J4–J7 Description 未写 pinout；`SW1` 仍为未核实占位 |

> 说明：脚本只能发现“BOM 与当前原理图/网表不一致”；J1、U11、U1、L2/L3、D4、R40、Q24 等错误在当前原理图/网表里同样存在，所以必须**同时改原理图属性、重导网表、重导 BOM**，不能只手改 CSV。

### 4.2 必改项（现有行逐字段）

以下行号均为当前 `飞镖视觉载板_BOM.csv` 的第 N 行（表头为第 1 行）。未列出的字段保持不变。

| # | 行/位号 | 现字段 | 改为 | 依据/计算 |
|---:|---|---|---|---|
| B-1 | 20 / J1 | `MPN=PPTC101LFBN-RC`；`Rating=2x 1x11 ... verify per MPN`；`LCSC=待核` | `MPN=PPTC111LFBN-RC`；`Manufacturer=Sullins`（不变）；`Qty=2`；`Rating=2x 1x11 2.54mm female socket, 3A, 8.51mm height, 17.78mm row spacing`；`Alternate=1x11 2.54mm female socket >=3A (verify height/pin length)`；`LCSC=C7029612`；`Description` 保留“2x 1x11”并加“PPTC111LFBN-RC” | Sullins PPTC101=1×10；PPTC111=1×11；Qty=2 为两排；`core.md` I-1；LCSC C7029612 |
| B-2 | 131 / U11 | `MPN=MP2672AGD-0000-Z`；`Manufacturer=Monolithic Power Systems` | `MPN=TL431BL3T`；`Manufacturer=STMicroelectronics`；`LCSC=C5267728`（已正确，保留）；`Value=TL431B`；其余不变 | 网表/原理图 U11 已是 TL431BL3T/ST；BOM 行错；U10 行为正确对照；由 BOM↔网表扫描直接发现 |
| B-3 | 121 / U1 | `Alternate=MP2672AGD-000E-Z + 4.7uF SYS only (charge-only; verify)` | `Alternate=No -000E branch; -0000 + 45uF SYS is this design; if -0000 unavailable, MP2672GD-0000-Z only after MP2672A/non-A datasheet check`；`Description` 增加“SYS 45µF (C38/C60 22µF + C39 1µF); -0000 OTP; verify MP2672A datasheet/stock” | 当前设计为 -0000 + 45 µF；-000E + 4.7 µF 是未采用分支；`charger-core.md` C-5；不赞成无依据替换 |
| B-4 | 28 / L2 L3 | `MPN=XAL4020-332ME`；`Footprint=Inductor_SMD:L_Coilcraft_XAL4020-XXX`；`Rating=3.3uH, Isat 5.4A, low DCR` | `MPN=XAL4030-332ME`；`Footprint=Inductor_SMD:L_Coilcraft_XAL4030-XXX`；`Rating=3.3uH ±20%, DCR 28.6mΩ max, Isat 5.9A, Irms 6.6A (40°C rise), 4.3x4.3x3.1mm`；`Description` 注明“replaces invalid XAL4020-332ME; verify 3D height” | XAL4020 系列最大 2.2 µH，3.3 µH 只存在于 XAL4030；Coilcraft 数据：3.3 µH、DCR max 28.6 mΩ、Isat 5.9 A、4.3×4.3×3.1 mm；U2/U3 3 A 输出下 Isat 足够；高度 +1 mm 需 3D 核对 |
| B-5 | 74 / R40 | `MPN=RC0603FR-07330RL`；`Footprint=R_0603_1608Metric`；`Rating=0603 0.1W 1%`；`Alternate=same ... 0603` | `MPN=RC1206FR-07330RL`；`Footprint=Resistor_SMD:R_1206_3216Metric`；`Rating=1206 0.25W 1%`；`Alternate=same value/tolerance 1206 0.25W`；`Description` 加“worst 21.2mA/0.148W at 5.5V, two LED pairs; 1206 0.25W=59%” | 5.5 V、Vf 2.0 V、两对同时：I=2×(5.5−2.0)/330=21.2 mA，P=I²R=0.148 W；0603 0.1 W 超；0805 0.125 W 仍不足；1206 0.25 W 余量足够（`led-test.md` 重要-2） |
| B-6 | 69 / R28 R63 R66 R69 R72 | 整行 `100R`、`RC1206FR-07100RL`、1206、`Rating=0603 0.1W`、`Alternate=...0603` | **拆两行**：① `R63 R66 R69 R72` → `270R`、`RC1206FR-07270RL`、1206、`Rating=1206 0.25W 1%`、`Alternate=same value/tolerance 1206`、Qty 4；② `R28` → `100R`、`RC1206FR-7W100RL`、1206、`Rating=1206 0.5W 1%`、`Alternate=same value/tolerance 1206 0.5W`、Qty 1 | 1206 却写 0603 的自相矛盾（`pwm-conn.md` 重要-2、`charger-core.md` C-4）。R28 均衡功耗 4.2²/(100+2.1)²×100≈0.169 W（低节 0.172 W），1206 0.25 W 为 68%，故单独 0.5 W 更稳；R63 等改 270Ω 的短路计算见 §6.1 |
| B-7 | 103 / R97 | `Rating=0805 0.125W 1%`；`Alternate=same value/tolerance 0603` | `Alternate=same value/tolerance 0805 0.125W`；其余不变；`Description` 可加“if temperature/pulse test fails, upgrade to 1206 0.25W (RC1206FR-07470RL)” | 0805/0.125 W 与 Alternate 0603 矛盾；peak 8.4 V/470 Ω×8.4 V≈0.15 W/3 mJ，0805 脉冲余量需实测（`说明 §3`） |
| B-8 | 35–39、48、53 / Q8–Q14、Q24、Q29 | `MPN=2N7002`；`Manufacturer=onsemi`；`Rating=N-MOS 60V 300mA` | `MPN=2N7002LT1G`；`Manufacturer=onsemi`；`Rating=N-MOS 60V 115mA 7.5Ω, SOT-23`；Description 同步；`Value` 可保留 2N7002 | onsemi 2N7002 官方 60 V/115 mA/7.5 Ω（RDS(on)@VGS=10 V）；300 mA 是其它厂家/型号；`pwm-driver.md` G-5 明确 Q24；同一错误覆盖所有 2N7002 行 |
| B-9 | 18 / D4 | `Value=BZT52C1V8`；`MPN=BZT52C1V8-7-F`；`Manufacturer=Diodes Inc`；`DNP=N`；`Description=... default fitted` | `Value=1.8V Zener (DNP)`；`MPN=MMSZ4678T1G`；`Manufacturer=onsemi`；`DNP=Y`（原理图 `(dnp yes)`）；`Description=Optional 1.8V ADC clamp; DNP default; Vz 1.71–1.89V, IR 7.5µA max @1V; fit only after ADC abs max/leakage verification`；`Rating=SOD-123 1.8V ±5%; DNP`；`Alternate=DNP default; fit MMSZ4678T1G only after verification`；`LCSC=DNP` | BZT52C1V8-7-F 在 Diodes BZT52C 系列不存在（最低 2.0 V）；1.8 V 齐纳在 1.4 V 工作点漏电可显著拉低 17.67 kΩ 信号源；1.89 V 上限超 ADC 1.8 V；故默认 DNP，保留焊盘供验证（`adc.md` 重要-1/2/3） |
| B-10 | 2–6、9–15 / CL* 电容 | `Manufacturer=Murata` | `Manufacturer=Samsung Electro-Mechanics`（12 行） | CL10/CL21/CL31 前缀为 Samsung Electro-Mechanics 料号；Murata 是 GRM/GCM；`imu-adxl.md` 一般-1、`pwm-driver.md` G-4、`led-test.md` 等 |
| B-11 | 111–114 / TP36、TP37、TP38、TP41 | TP36“LED1 (U7.2)”；TP37“LED2 (U7.3)”；TP38“LED3 drive (U7.5 side of R40)”；TP41“LED common node” | TP36“U7.2 (LED1.A/LED2.K) test point”；TP37“U7.3 (LED3.A/LED4.K) test point”；TP38“U7.5 / R40 U7-side LED drive test point”；TP41“LED common node (LED1.K/LED2.A/LED3.K/LED4.A) test point” | U7 引脚名 LED1/2/3 与 LED1–LED4 位号冲突；`led-test.md` 建议-2 |
| B-12 | 110 / 通用 TP 行 | `Description=Test point` | `Description=Test point 1.0mm; see TP map in 原理图说明 (TP1 B+, TP18 GND/B−, TP27 BM, TP79 UART2_TX, TP80 UART2_RX)`；Qty 63 不变 | 73 个 TP 中 63 个合并在该行；需要功能映射；TP 缺号见附录 B |
| B-13 | 23–26 / J4–J7 | `Description=2.54mm 1x3P pin header...`（无 pinout） | 每行 `Description=2.54mm 1x3P pin header, 3A/pin, 250V, THT; pin1=PWM, pin2=V_SERVO(+), pin3=GND; silk 1/2/3` | SRV-02/SRV-03；当前 pinout 只藏在隐藏 Description/网表；`pwm-conn.md` 一般-2 |
| B-14 | 21、22 / J2、J3 | 仍各 1 行 | **删除**；新增 PAD 行（§4.3） | 补充单 §1；`charger-in.md` B1、`charger-core.md` C-1 |
| B-15 | 19 / FB1 | `LCSC=待核`；`Rating=per MPN datasheet` | `LCSC=C85834`；`Rating=600Ω@100MHz, DCR 0.10Ω max, 1A (85°C)/0.5A (125°C), 0603` | Murata BLM18PG600SN1D 公开规格；与核心板/IMU 预算对应（建议项，非阻断） |
| B-16 | 12–15 / C58/C59/C61/C62 | Manufacturer=Murata（CL*） | 已被 B-10 覆盖；确认无遗漏 | 整板 CL* 统一 Samsung |
| B-17 | 108 / SW1 | `SK-23D02`、`Generic`、`UNVERIFIED` | 暂不改 MPN；保留 `verify` 标记，列入采购/样机风险；若采购确认不到，需改型号/封装 | `power-mode.md` 阻断；不属于本次 BOM 事实错误，但不能签核 |
| B-18 | 107 / RV1 | `T93YA103KT20`、±10% 需确认 | 保留；采购确认 Vishay 原厂 ±10% 与 T93YA 封装；不因 M1-D 改值 | `说明 §7.1`；M1-D 不改硬件 |

**关于 U1 的结论**：保留 `MP2672AGD-0000-Z`（-0000，SYS 45 µF），删除 `-000E + 4.7 µF SYS only` 替代分支。理由：当前原理图/说明/计算全部按 -0000 + C38/C60 22 µF + C39 1 µF（45 µF）完成；-000E 是“charge-only + 4.7 µF SYS”的另一个分支，若直接替换会改变 SYS 环路/纹波/负载能力，且项目内没有 MP2672A 数据手册证明 -000E 与当前 SYS 配置兼容。BOM 的 Alternate 改为“无 -000E 分支；若 -0000 不可采购，先取得 MP2672A 数据手册，再评估 MP2672GD-0000-Z（非 A）或改 SYS 电容的完整方案”。同时把“MP2672A 数据手册/OTP/ACOK-STAT 绝对最大/库存”列为投板前采购确认项。

**关于 D4 的结论与 ADC 保护影响**：D4 改为 **DNP（默认不贴）**，保留 SOD-123 焊盘，MPN 换为真实存在的 `MMSZ4678T1G`。影响：
- 正常遥测：分压 R44/R45/R46 + C43 不变，8.4 V→1.4 V；去掉 D4 后无 1.4 V 漏电，读数更准。
- 故障工况：若 R45 开路，J1.19 会经 R44+R46≈101 kΩ 被 BAT_SW 上拉（8.4 V 时约 65–83 µA）；无钳位，引脚电压可能远超 1.8 V，是否损坏取决于 Luckfox Pico Mini J1.19 的绝对最大/内部 ESD 结构（当前文件未给出）。因此必须在投板前确认 ADC 引脚绝对最大；若不能确认且必须保证故障钳位，可在验证后贴 `MMSZ4678T1G`，但要接受其 1.71–1.89 V 钳位上限与 1.4 V 漏电，或改用更精密的 1.8 V 分流基准（如 LM4040-1.8 类，需另评审漏电/最小工作电流）。**本报告不建议默认贴 D4**。
- 需求文字：BAT-11“默认贴装，可 DNP”应改为“ADC 分压/滤波默认贴装；D4 可选、默认 DNP”，避免与 BOM 矛盾。

### 4.3 新增/删除 BOM 行（完整字段）

以下为建议新增行；`DNP` 除 D4 外均为 `N`。`Qty` 与 `Reference(s)` 展开数一致（J1 除外）。

**A. 连接器、IC、保护/二极管、PAD**

| Reference(s) | Value | MPN | Manufacturer | Footprint | Qty | Description | Rating | Alternate | LCSC | DNP |
|---|---|---|---|---|---:|---|---|---|---|---|
| PAD1 PAD2 | B+ / B- | PCB pad (no purchased part) | - | DartVision:BATT_PAD_MAIN_2xPTH | 2 | Direct-solder battery main pads: PAD1 B+, PAD2 B- (GND); 2x PTH 2.2mm drill/4.5mm pad, 7.62mm pitch; >=5A | bare Cu/ENIG; 5A main path | - | - | N |
| PAD3 | BM | PCB pad (no purchased part) | - | DartVision:BATT_PAD_BM_1xPTH | 1 | 2S midpoint/balance direct-solder pad; 1.5mm drill/3.0mm pad; <=50mA; do not carry main current | bare Cu/ENIG; <=50mA | - | - | N |
| J8 | UART DBG | 53261-0471 | Molex | Connector_Molex:Molex_PicoBlade_53261-0471_1x04-1MP_P1.25mm_Horizontal | 1 | 4P 1.25mm PicoBlade R/A SMT; Pin1=RXD (J1.5 via 33R), Pin2=TXD (J1.4 via 33R), Pin3=GND, Pin4=5V_OUT | 1A 125V, SMT R/A, 3.4mm mated height | 51021-0400 housing + 50079-8000/50058-8000 terminals (cable) | C240847 | N |
| J9 | TRIG 5V | HX25418-3A | HX(红星) | DartVision:HX25418-3A_1x03_P2.54mm_Vertical | 1 | 3P 2.54mm male header with locking ears; Pin1=a=GND, Pin2=b=+5V (5V_CORE), Pin3=c=NC (UART) | 3A 250V, THT, 11.8mm height | HX25418-3WA (R/A) if 3D height requires | C704568 | N |
| U12 | 74LVC1G32 | SN74LVC1G32DBVR | Texas Instruments | Package_TO_SOT_SMD:SOT-23-5 | 1 | Single 2-input OR; VCC=3V3_IMU; A=SPI_MOSI_IMU, B=ADXL_CS, Y=ADXL_SDI->U9.13 | 1.65-5.5V, SOT-23-5 | 74LVC1G32GW,125 (verify pinout) | C10096 | N |
| U13 U14 U15 U16 | ESD 4CH | TPD4E1B06DCKR | Texas Instruments | Package_TO_SOT_SMD:SOT-363_SC-70-6 | 4 | 4-channel bidirectional ESD; U13/U14/U15 IMU SPI/CS/INT, U16 servo PWM connector side; unused IO to GND | 5.5V, 0.7pF, 0.5nA, SC70-6 | PESD5V0V4UW (verify) | C840093 | N |
| U17 | LM66100 | LM66100DCKR | Texas Instruments | Package_TO_SOT_SMD:SOT-363_SC-70-6 | 1 | Ideal diode / reverse-current blocking for UART Pin4 5V; VIN=UART_5V_IN, VOUT=UART_5V, CE=VOUT, ST/GND, NC/GND | 1.5-5.5V, 1.5A, 79mOhm, SC70-6 | 1N5819HW-7-F + F1 (lower cost, output ~4.4-4.6V) | C2869734 | N |
| F1 | PTC 0.25A | 1206L025YR | Littelfuse | Fuse:Fuse_1206_3216Metric | 1 | UART 5V output PTC: 0.25A hold, 0.5A trip, 16V; before U17 | 0.25A hold / 0.5A trip / 16V | MF-MSMF050-2 (0.5A 15V 1812; verify) | C99561 | N |
| D5 D6 | ESD 5V | PESD5V0F1BL,315 | Nexperia | Diode_SMD:D_SOD-882 | 2 | UART2 TX/RX ESD, bidirectional 5V, 0.4pF; connector side | 5V, 0.4pF, SOD-882 | PESD5V0S1BL,315 | C45961 | N |
| D8 | ESD 5V | PESD5V0S1BL,315 | Nexperia | Diode_SMD:D_SOD-882 | 1 | UART Pin4 5V output ESD/TVS | 5V, SOD-882 | PESD5V0F1BL,315 | C84374 | N |

**B. 新增/拆分电阻行（R28、R63 为现有位号的拆分/修改行，不是新增位号）**

| Reference(s) | Value | MPN | Manufacturer | Footprint | Qty | Description | Rating | Alternate | LCSC | DNP |
|---|---|---|---|---|---:|---|---|---|---|---|
| R106 R107 R110 R111 R112 | 33R | RC0603FR-0733RL | Yageo | Resistor_SMD:R_0603_1608Metric | 5 | 33R 1%: R106/R107 UART2 TX/RX series; R110/R111/R112 SPI_SCLK/MOSI/MISO damping | 0603 0.1W 1% | same value/tolerance 0603 | 待核 | N |
| R59 R60 R61 | 4.7k | RC0603FR-074K7L | Yageo | Resistor_SMD:R_0603_1608Metric | 3 | 4.7k 1% BMI_CS1/BMI_CS2/ADXL_CS pull-ups to 3V3_IMU | 0603 0.1W 1% | same value/tolerance 0603 | 待核 | N |
| R108 R109 | 4.7k | RC0603FR-074K7L | Yageo | Resistor_SMD:R_0603_1608Metric | 2 | 4.7k 1% UART2 RX/TX pull-ups to 3V3_CORE (connector side) | 0603 0.1W 1% | same value/tolerance 0603 | 待核 | N |
| R62 R65 R68 R71 | 10k | RC0603FR-0710KL | Yageo | Resistor_SMD:R_0603_1608Metric | 4 | 10k 1% U6 input pull-downs PWM_S1-S4 (was 100k) | 0603 0.1W 1% | same value/tolerance 0603 | 待核 | N |
| R28 | 100R | RC1206FR-7W100RL | Yageo | Resistor_SMD:R_1206_3216Metric | 1 | 100R 0.5W 1% 2S cell-balance resistor; 4.2V/(100+2.1)=41mA; P=0.17W worst | 1206 0.5W 1% | same value/tolerance 1206 0.5W | 待核 | N |
| R63 R66 R69 R72 | 270R | RC1206FR-07270RL | Yageo | Resistor_SMD:R_1206_3216Metric | 4 | 270R 0.25W 1% PWM series; limits U6 short current to 18.5mA@5V / 22.2mA@6V | 1206 0.25W 1% | same value/tolerance 1206 | 待核 | N |

**C. 并入现有电容行（不新增行）**

| 现有行 | 新增位号 | 更新后 Qty | 说明 |
|---|---|---:|---|
| 第 4 行 10 µF（CL21B106KOQNNNE，0805 16V） | C65 | 10 | 触发 J9 本地 10 µF |
| 第 9 行 1 µF（CL10B105KA8NNNC，0603 25V） | C70 | 5 | UART 5V 输出 1 µF |
| 第 5 行 100 nF（CL10B104KB8NNNC，0603 50V） | C66、C67、C68、C69、C71、C72、C73、C74、C75 | 33 | 触发 100nF、OR 门、BMI VDDIO、U17 VIN、UART 5V、4 路 V_SERVO 本地 100nF |

**D. 现有行删除**：J2（第 21 行）、J3（第 22 行）。

### 4.4 BOM 变更汇总与预期数量

- 原：130 行 / 289 位号 / 290 物理件（J1 Qty=2）。
- 删除 J2、J3：−2 位号。
- 新增位号 40 个：PAD1–3（3）、J8/J9（2）、U12/U13–U17（6）、F1（1）、D5/D6/D8（3）、R59–R61（3）、R62/R65/R68/R71（4）、R106–R112（7）、C65–C75（11）。合计 40。
- 预期：**327 位号**（含 PAD；不含 PAD 则 324）；**143 行**（按 PAD 2 行 + 其余新增 13 行〔含 R28 拆分；R63 为原行修改〕+ 现有多行修改/合并电容组）；物理件数 328（J1 Qty=2）。
- 由于 BOM 可能由生成器合并/拆分，**行数不是验收硬指标**；验收硬指标是：位号集合完整、Qty 与 Reference(s) 展开数一致（J1 例外）、字段与网表/器件属性一致、DNP 正确、无 J2/J3、无 BZT52C1V8/XAL4020-332ME/PPTC101。

### 4.5 BOM 验证脚本/命令（建议在重新导出后执行）

1. `kicad-cli sch export netlist --format kicadxml -o /tmp/new.net 飞镖视觉载板.kicad_sch`（或项目惯用格式）；`kicad-cli sch erc` 必须 0 Errors / 0 Warnings（含签核前开启 four-connection/global-label-only-once 等忽略项后的复核）。
2. 解析 `.net` 与 BOM，检查：
   - `set(BOM refs) == set(net comps)`；无重复/缺漏；`Qty == len(Reference(s))`（J1=2 例外，需注释）。
   - 每个位号 `Value/Footprint/MPN/Manufacturer` 与网表 fields 一致；`DNP` 仅 D4=Y；无 `BZT52C1V8`、`XAL4020-332ME`、`PPTC101`、`J2`、`J3`、`MP2672A` 误填到 U11。
   - 12 行 CL* 的 Manufacturer 全部 Samsung；9 个 2N7002 位号（7 行）的 MPN 全部 `2N7002LT1G`、Rating 115 mA；`U11` 与网表 TL431BL3T/ST 一致；`J1` 与网表 PPTC111 一致（网表也要改）。
   - 关键网络/节点：`B+` 含 PAD1.1/2；`GND` 含 PAD2.1/2；`BM` 含 PAD3.1/R28.1/TP27.1；`UART2_TX` 含 J1.4/TP79/R106.1；`UART2_RX` 含 J1.5/TP80/R107.1；`UART2_TX_PORT` 含 J8.2/R106.2/D5.1/R109.1；`UART2_RX_PORT` 含 J8.1/R107.2/D6.1/R108.1；`UART_5V` 含 J8.4/U17.6/C70.1/C71.1/D8.1；`UART_5V_IN` 含 F1.2/U17.1/C69.1；`SPI_SCLK/MOSI/MISO` 与 `_IMU` 按 §5.3 拆分；`ADXL_SDI` 含 U12.4/U9.13；`J9.3` 为 no_connect。
   - 无 `Net-(J1-UART2_*)`、无 `Net-(J3-Pin_2)`、无 `unconnected-(J3-...)`。
3. 3D/装配：J2/J3 不存在；PAD1–3、J8、J9 与核心板/3D 夹紧件/舵机/电池线/UART/触发线无干涉；L2/L3 高度 3.1 mm 不碰核心板；J8 插头、J9 插头/线缆有插拔/弯曲空间。
4. 首件：按 §1.5 测压；按 §2.7 测 UART 5V/反灌/短路；按 §3.3 测触发 5V；按 §5.5 测 3V3_IMU；按 §6.1 测 PWM 短路/高电平。

### 4.6 仍建议（非必改）

| 建议 | 说明 |
|---|---|
| R97 升 1206 0.25 W | 若样机 0805 温升/脉冲不合格，改 `RC1206FR-07470RL`（1206 0.25 W）；当前先按 B-7 修正文字 |
| R91 100k→150k | Q24 栅压从 3.2–4.2 V 提到 3.84–5.04 V；属于 U6 OE 网络，需 fix-safety 确认是否保留分压后决定（§6.5） |
| U8/U9 完整订购号 | U8 `BMI088` 需确认卷带/订购号；U9 `ADXL375BCCZ` 确认 BCCZ vs RL7；BOM LCSC 待核 |
| SW1 料号/封装 | `SK-23D02` 仍 UNVERIFIED；必须拿到原厂图纸/样件逐档测试（`power-mode.md` 阻断） |
| J4–J7 防反 | 裸排针无防反；若舵机型号确定，评估带键位/锁扣的 2.54 mm ≥3 A 连接器；否则丝印+3D 验证并书面接受 |
| 增加 IMU 区 GND TP | 当前 GND TP 仅 TP18（ADC 区）；5 MHz SPI 探头回流长；建议在 IMU 区加 1 个 GND 测试点（可复用空号 TP92 或后续统一编号）；非阻断 |
| 增加 U6_OE/Q24 栅 TP | fix-safety 评估；可复用 TP93/TP94；非本报告决定 |
| 47 pF UART | 不贴；若 EMC 需要再补（§2.4） |

---

## 5. IMU 修复

### 5.1 R59/R60/R61：100 kΩ → 4.7 kΩ

| 位号 | 网络 | 现 | 改 | 说明 |
|---|---|---|---|---|
| R59 | BMI_CS1（J1.6/U8.14/TP73） | 100 kΩ 3V3_IMU | 4.7 kΩ 1% 0603 | BMI088 加速度计 CSB1 上拉 |
| R60 | BMI_CS2（J1.10/U8.5/TP74） | 100 kΩ 3V3_IMU | 4.7 kΩ 1% 0603 | BMI088 陀螺 CSB2 上拉 |
| R61 | ADXL_CS（J1.11/U9.7/TP75） | 100 kΩ 3V3_IMU | 4.7 kΩ 1% 0603 | ADXL375 CS 上拉；同时是 U12.B 输入 |

**计算**

- RV1103 复位默认内部下拉 `Rpd = 16/25/43 kΩ`（min/typ/max；GPIO1_C0_d/C4_d/C5_d，`imu-bmi.md` I-1）。
- 100 kΩ： CS 高 = 3.3×Rpd/(100+Rpd) = **0.46 / 0.66 / 0.99 V**（min/typ/max）→ 低于 BMI088/ADXL375 VIH 0.7×VDDIO≈2.31 V，复位期间 CS 实际为低。
- 4.7 kΩ： CS 高 = 3.3×Rpd/(4.7+Rpd) = **2.55 / 2.78 / 2.97 V**（min/typ/max）→ 均高于 2.31 V，最小余量 0.24 V。
- 低电平驱动电流：3.3 V/4.7 kΩ=**0.70 mA/路**（仅 CS 有效传输/复位下拉期间）；功耗 3.3²/4.7 kΩ=**2.3 mW**（0603 0.1 W 的 2.3%）；正常高电平几乎无电流。三路同时低最坏 2.1 mA，仍很小。
- 对 ADXL_CS 上拉：R61 改 4.7 kΩ 后默认高更硬；但**不能消除 ADXL375 在 CS 高时进入 I²C 模式的总线风险**，必须加 §5.2 OR 门。
- 对 BMI088/ADXL CS 的影响：4.7 kΩ 与 RV1103 内部下拉分压后仍高；SoC 输出低时需吸收 0.7 mA，GPIO 驱动能力足够；不影响 SPI 5 MHz 时序。
- BOM：从第 58 行 100k 组删除 R59/R60/R61，新增 4.7k 行（§4.3）；原理图/网表值改为 4.7k；Description 更新。

**验证**：上电/复位期间示波器测 J1.6/J1.10/J1.11 对地电压 ≥2.3 V；测 J1.9 MISO 是否两从机同时驱动；确认 BootROM/内核最早配置 CS 为输出高；4.7 kΩ 与 100 kΩ 的复位波形对比。若核心板启动早期仍把 CS 拉低，需固件/BSP 修正（硬件已给 4.7 kΩ 上拉，但仍被内部下拉分压；4.7 kΩ 只是保证高电平，不保证内部下拉不拉低）。

### 5.2 ADXL375 SDI 前 OR 门

**最终选择：U12 = TI `SN74LVC1G32DBVR`**，单路 2 输入正 OR，SOT-23-5，1.65–5.5 V，VCC=3V3_IMU。其功能正好满足 ADXL375 数据手册 Figure 24 的“CS 高时把 SDI 拉高，避免把 SPI 流量识别成 I²C START/地址”。

| 引脚 | 连接 | 说明 |
|---|---|---|
| 1 A | `SPI_MOSI_IMU`（R111.2、U8.9） | 来自 J1.8 经 33 Ω 的 SPI MOSI |
| 2 B | `ADXL_CS`（J1.11、R61.1、TP75.1、U9.7） | ADXL375 片选；高=未选中 |
| 3 GND | GND | 与 U9/U8 地一致 |
| 4 Y | `ADXL_SDI`（U9.13） | 门输出到 ADXL375 SDI；替代原直接连 SPI_MOSI |
| 5 VCC | 3V3_IMU | 与 U9/U8 同轨；C67 100 nF 0603 就近去耦（U12.5–GND） |

- 逻辑：`ADXL_SDI = SPI_MOSI_IMU OR ADXL_CS`。当 `ADXL_CS=1`（访问 BMI088 或空闲）时 Y=1，ADXL375 的 SDI 被钳高，不会把 MOSI 的 SPI 位流误判为 I²C 起始；当 `ADXL_CS=0`（访问 ADXL375）时 Y 跟随 MOSI，正常 SPI。
- 电平/阈值：74LVC1G32 在 VCC=3.3 V 时 VIH≈2.0 V、VIL≈0.8 V；A/B 都是 3.3 V 逻辑，无需电平转换；输入 5.5 V 容忍（本板 3.3 V）。无需上拉：ADXL_CS 有 R61 4.7 kΩ，SPI_MOSI 由 SoC 推挽驱动。
- 时序：tpd 约 2–4 ns；5 MHz SCLK（200 ns）下可忽略；Y 直接到 U9.13（短线）；若实测过冲可在 Y 串 22 Ω（不预置）。
- 输入/输出网络命名：`SPI_MOSI_IMU`（U12.A/U8.9/R111.2）、`ADXL_SDI`（U12.Y/U9.13）；`SPI_MOSI`（J1.8/TP71/R111.1）；`ADXL_CS` 不变。
- 布局：U12 靠近 U9.13；C67 紧贴 U12.5；B 输入走线短；A 输入来自 R111；注意 U12 是 3V3_IMU 负载（静态电流极小，约 µA 级）。
- BOM：U12 + C67（100 nF 并入 100 nF 组）；LCSC C10096；Alternate 74LVC1G32GW,125（需核对封装/引脚）。
- 验证：交替访问 BMI088/ADXL375 时 MISO 无冲突；ADXL_CS 高时 U9.13 为高；用逻辑分析仪抓 U9.13/SCLK/MOSI；ADXL375 器件 ID/数据读通；5 MHz 波形。

### 5.3 IMU-05：串联阻尼 + ESD

**串联阻尼（3 只 33 Ω）**：

| 位号 | 网络/位置 | 连接 | 作用 |
|---|---|---|---|
| R110 | `SPI_SCLK`（J1.7/TP70）→ `SPI_SCLK_IMU`（U8.8/U9.14） | 33 Ω 0603 | SCLK 源端（J1 侧）阻尼；33 Ω 与总线/TP 电容形成小 RC |
| R111 | `SPI_MOSI`（J1.8/TP71）→ `SPI_MOSI_IMU`（U8.9/U12.A） | 33 Ω 0603 | MOSI 源端（J1 侧）阻尼；U12 跟随 |
| R112 | `SPI_MISO_IMU`（U8.10/U8.15/U9.12）→ `SPI_MISO`（J1.9/TP72） | 33 Ω 0603 | MISO 源端（IMU 侧）阻尼；J1/TP 侧为负载 |

- 为什么只加 3 只：SCLK/MOSI 是高速源（J1 侧），MISO 是 IMU 输出（源在 IMU 侧）；CS/INT 为低速，已有 4.7 kΩ 上拉/ESD 阵列，不再各加串阻（30×50 密度）。若 SI 实测 CS/INT 过冲，再在 J1 侧补 33 Ω。
- 33 Ω 对 5 MHz/100 pF：τ≈3.3 ns，远小于 100 ns 半周期；ADXL375 最大总线负载 100 pF 需在 layout 后核对（TP 焊盘/ESD 电容/走线）。
- 网络拆分（重要）：原 `SPI_SCLK/MOSI/MISO` 直接连 J1、U8、U9；加串阻后必须按上表拆成 SoC 侧和 IMU 侧两个网络，TP70/71/72 保留在 SoC 侧（J1 侧），ADXL_CS/INT 不拆。

**ESD 阵列（3 只 `TPD4E1B06DCKR`，SC70-6，4 通道）**：

| 位号 | 封装 | 保护网络（IO1–IO4） | 说明 |
|---|---|---|---|
| U13 | `Package_TO_SOT_SMD:SOT-363_SC-70-6` | 1=SPI_SCLK，2=SPI_MOSI，3=SPI_MISO，4=BMI_CS1；GND=GND | 3 条 SPI + BMI 加速度计 CS；放在 J1/TP 侧 |
| U14 | 同上 | 1=BMI_CS2，2=ADXL_CS，3=BMI_INT_A，4=BMI_INT_B；GND=GND | 陀螺 CS、ADXL CS、BMI 两中断 |
| U15 | 同上 | 1=ADXL_INT1，2/3/4=GND；GND=GND | ADXL 中断；未用通道接地，避免浮空 |

- 位置：U13–U15 靠近 J1.6–J1.15/TP70–TP78 一侧（连接器/测试点侧）；先经过 ESD，再经 33 Ω 到 IMU（SCLK/MOSI）；MISO 的 ESD 在 J1 侧，R112 在 IMU 侧。
- 数量/面积：3× SC70-6（约 2×2.1 mm）+ 3× 0603 + U12/C67；约 20–25 mm²；30×50 高密度下可行，但必须与 CORE 区重排一起做（CORE 已有 16 处交叉）。每只 TPD4E1B06 的 4 个通道都可独立保护；0.7 pF/0.5 nA，适合 5 MHz SPI，不影响 115200 UART/INT。
- 覆盖：9 条线（SCLK/MOSI/MISO、BMI_CS1/2、ADXL_CS、BMI_INT_A/B、ADXL_INT1）全部有 ESD；第 12 个通道（U15 IO2–4）接地，不悬空。
- BOM：U13–U15 + U16（PWM 用）合并一行 Qty 4，LCSC C840093；Alternate 可用 `PESD5V0V4UW`（需核对封装/通道数）。
- 验证：ESD 枪（接触 ±8 kV/±12 kV）或至少替代性测试；5 MHz SPI 眼图/过冲；MISO 空闲电平（可选弱上拉/下拉，当前未加；U8/U9 CS 高时 SDO 高阻，若需要可在 MISO 加 100 kΩ 下拉，但会增加 BOM，建议先测）。

### 5.4 BMI088 两路电源去耦

- 现状：3V3_IMU 上 C52 10 µF、C53 100 nF、C56 1 µF；U8.3 VDD、U8.11 VDDIO 共用；U9 侧 C54 10 µF、C55/C57 100 nF。BMI088 数据手册 Figure 8 要求 VDD、VDDIO 各一颗 100 nF。
- 决策：**补 1 颗 C68 100 nF 0603 50 V**，放在 U8.11 VDDIO 旁；把 C53 100 nF 明确定位到 U8.3 VDD；C56 1 µF 与 C52 10 µF 作为 U8 附近 bulk；U9 的 C54/C55/C57 不动。
- 数量：仅新增 C68 1 颗；C68 并入 100 nF BOM 行（Qty 24→33，与 §4.3 一起）。
- 布局：C68/C53 各自紧贴 U8.11/U8.3（≤2 mm），地过孔就近；C52/C56 可稍远；U9 的 C54/C55/C57 紧贴 pin1/6。
- 验证：3V3_IMU 纹波、SPI SCLK/MISO 边沿、BMI088 器件 ID/数据；若 C68 仍不够，再考虑 VDD/VDDIO 分别串磁珠/电阻（当前不做）。

### 5.5 3V3_IMU 电流/上电核算（需补文件）

**建议新增文件**：`原理图/飞镖视觉载板/3V3_IMU电源核算.md`（或并入 `原理图说明.md` 新 §14），并增加样机记录 `测试记录/3V3_IMU_上电与纹波.md`。至少包含以下内容；否则 PWR-11/IF-01/D-03/IMU-05 的 MUST 证据仍缺失：

1. **拓扑与器件**：J1.3 3V3_CORE → C50 10 µF + C51 100 nF → FB1 `BLM18PG600SN1D`（600 Ω@100 MHz，DCR 0.10 Ω max，1 A@85 °C/0.5 A@125 °C）→ 3V3_IMU（C52 10 µF、C53 100 nF、C56 1 µF、C54 10 µF、C55 100 nF、C57 100 nF、C68 100 nF）→ U8/U9/U12/上拉/ESD。不从舵机轨取电；TP68/TP69 分别为 FB1 前后。
2. **核心板 3V3 OUT 能力**：Luckfox Pico Mini 的 `VCC_3V3`（EA3036C 通道）额定/限流/软启动/输出电容上限；当前报告引用核心板原理图 `max:0.4A Ip`，需以官方原理图/规格书原文确认；核心板自身 3V3 负载需实测/询问。
3. **负载表（最坏/典型）**：
   | 负载 | 典型 | 最坏 | 依据 |
   |---|---:|---:|---|
   | U8 BMI088 陀螺 | 5 mA | 6 mA | BMI088 数据手册 |
   | U8 BMI088 加速度计 | 0.15 mA | 0.3 mA | 同上 |
   | U9 ADXL375 | 0.145 mA | 0.25 mA | ADXL375 数据手册（ODR≥100 Hz） |
   | R59/R60/R61 4.7 kΩ 上拉 | 0.7 mA（一路低） | 2.1 mA（三路低） | 3.3 V/4.7 kΩ |
   | U12 74LVC1G32 | <10 µA | <10 µA | TI 数据手册 |
   | U13–U15 ESD 漏电 | <1 nA | <1 nA | TI 数据手册 |
   | **合计** | **≈6.0 mA** | **≈8.7 mA** | 建议按 15 mA 预算 |
   - 3V3_IMU 总预算 15 mA；相对 0.4 A 约 3.8%（若 0.4 A 可全给 3V3），但核心板自身 3V3 负载未知，必须实测。
4. **压降/容性负载**：FB1 DCR 0.10 Ω×15 mA=1.5 mV；3V3_CORE 侧 C50+C51=10.1 µF，3V3_IMU 侧 C52+C53+C56+C54+C55+C57+C68≈21.4 µF，合计 31.5 µF（另核心板 C63 10 µF+C64 0.1 µF）；需核对 EA3036C 输出电容上限/软启动/环路稳定；若超限，减少 C50/C52/C54 或改局部 LDO。
5. **上电时序**：3V3_CORE 由核心板建立，3V3_IMU 经 FB1 被动跟随（无独立 EN）；CS 上拉到 3V3_IMU，核心板 GPIO 复位默认内部下拉；3V3_IMU 未建立时 IMU 不工作、上拉为 0。需实测 3V3_CORE/3V3_IMU 上升沿、CS 电平、U8/U9 电源电流；确认核心板 GPIO 在 3V3_IMU 建立前不驱动高，避免经 IMU 输入 ESD 二极管反灌。
6. **测试**：TP68/TP69 上电波形、3V3_IMU 纹波（20 MHz 带宽）、负载阶跃、BMI088/ADXL375 器件 ID、SPI 5 MHz 波形；确认 3V3_IMU ≤3.6 V（ADXL375 上限）。
7. **结论/未决**：把“核心板 3V3 OUT 余量/软启动/容性负载上限；IMU 3V3 预算 15 mA；上电时序；FB1 压降/温升”写入 `原理图说明.md §12` 未决项，并注明责任方（核心板/实测）。
8. **更新需求/选型**：`核心IC选型.md` 增加 IMU 3V3 预算行；`需求单` D-03/PWR-11 验收证据指向该文件。

### 5.6 IMU 修改对 BOM/分区的影响

- BOM：R59/R60/R61 从 100k 组移出；新增 U12、U13–U15、C67、C68、R110–R112；C67/C68 并入 100 nF 行；U13–U15 与 U16 合并一行 Qty 4。
- 区域：建议 U12/C67/R110–R112/U13–U15/C68 放在现有 `imu_adxl`/`imu_bmi` 区，**不新增第 21 区**；`imu_bmi` 当前 4 处交叉、`imu_adxl` 4 处，新增后必须重排到 ≤5；CORE 区 TP70/71/72 的 16 处交叉也要一起重排（`core.md` I-2）。若空间不够，按交接说明 §3.11 合并/拆分并书面说明，不得保留“20/20 单一连通图”的旧结论。
- 网络：`SPI_SCLK/MOSI/MISO` 拆分；`BMI_CS1/2`、`ADXL_CS`、`BMI_INT_A/B`、`ADXL_INT1` 不变；`ADXL_SDI` 新网络；`SPI_MOSI_IMU`/`SPI_SCLK_IMU`/`SPI_MISO_IMU` 新网络。
- ERC：U15 未用 IO 接 GND 而不是 NC；U12 无 NC；U13–U15 无电源引脚；U12 VCC=3V3_IMU 已有 PWR_FLAG；新增 C67/C68 后 3V3_IMU 负载增加但 ERC 无影响。

---

## 6. PWM/舵机接口

### 6.1 100 Ω 串阻短路电流 vs SN74AHCT125 输出能力

**结论：R63/R66/R69/R72 从 100 Ω 改为 270 Ω（1206 0.25 W）**；若舵机输入为高阻（≤1 mA）这是最优折中；若所选舵机是光耦/低阻输入，需重新评估（见下）。

- SN74AHCT125 绝对最大连续输出电流 ±25 mA（推荐 ±8 mA；TI 数据手册）。100 Ω 时：
  - 对 GND 短路：5 V/100 Ω=**50 mA**（超 25 mA 2 倍）；电阻 P=5²/100=**0.25 W**；
  - 对 V_SERVO=6 V 短路（U6 输出低）：6 V/100 Ω=**60 mA**；电阻 P=6²/100=**0.36 W**（超 1206 0.25 W）。
- 270 Ω 时：
  - 对 GND 短路：5 V/270 Ω=**18.5 mA**（<25 mA）；P=5²/270=**0.093 W**；
  - 对 6 V 短路：6 V/270 Ω=**22.2 mA**（<25 mA）；P=6²/270=**0.133 W**（1206 0.25 W 的 53%）。
- 正常负载：J4–J7 pin1 为舵机高阻输入 + R64/67/70/73 100 kΩ 下拉；270 Ω 压降可忽略（100 kΩ 时 5 V×270/(100270)=13 mV）；50 Hz PWM 边沿：270 Ω×100 pF≈27 ns，远小于 0.5 ms 脉宽；VOL 在 100 kΩ 负载下约 0.1 V，满足 SRV-03 ≤0.4 V。
- **代价/条件**：270 Ω 会限制舵机输入电流；若舵机输入是光耦/LED 或低阻（需要 5 mA 级），压降 1.35 V，高电平可能不足。因此必须拿到所选舵机输入特性（Q5）：输入阻抗/输入电流/是否有内部上拉到 V+；若输入电流 ≤1 mA，270 Ω 可行；若 >5 mA，回退 100 Ω 并接受 U6 短路应力（或加缓冲/限流），并在说明中记录。**本报告按“高阻舵机输入”采纳 270 Ω，首件必须测 J4–J7 pin1 高电平/低电平。**
- 1206 0.25 W 电阻的 0603 文字错误同时修正；R28 单独 0.5 W（§4.2 B-6）。
- BOM：R63/R66/R69/R72 改 `270R`；R28 改独立行；原理图 Value/Description/MPN/Footprint（R28/R63 均 1206）同步；网表值更新。

### 6.2 U6 输入 100 kΩ 下拉 → 10 kΩ

**结论：采纳，仅改 U6 输入侧 R62/R65/R68/R71 为 10 kΩ 1% 0603；连接器侧 R64/R67/R70/R73 保持 100 kΩ。**

- R62/R65/R68/R71 接 `PWM_S1–S4`（J1.14/16/17/18）到 GND；100 kΩ 静态下拉与 RV1103 内部下拉同向，直流上 100 kΩ×1 µA=0.1 V 仍 <VIL 0.8 V，不是错误；但 TI 建议 10 kΩ 量级，100 kΩ 在 2 A 舵机/580 kHz Buck 环境中抗扰余量弱。
- 10 kΩ 高电平电流：3.3 V/10 kΩ=**0.33 mA/路**；4 路同时高 1.32 mA（50 Hz PWM 平均仅约 0.01–0.04 mA/路，按 2.5–12.5% 占空比）；对 5V_CORE/核心板 GPIO 负担可忽略；复位默认低更硬。
- R64/R67/R70/R73 是连接器侧 100 kΩ 下拉，在 U6 高阻/失电时把舵机信号拉低；不改 10 kΩ，避免增加舵机信号负载/功耗。
- BOM：R62/R65/R68/R71 从 100k 组移出，新增 10k 行（§4.3）；原理图/网表值改 10k。
- 验证：核心板上电/复位/Linux 启动时 PWM_S 电平；U6 输入高/低阈值；U6 输出 50 Hz 波形。

### 6.3 J4–J7 每路 TVS/去耦

**结论：加 1 只 4 通道 ESD 阵列 U16（`TPD4E1B06DCKR`，SC70-6）在连接器侧 PWM 信号上；加 4 只 100 nF（C72–C75）在每路 V_SERVO/V_GND 之间；V_SERVO 轨 TVS 仍用 D3 SMBJ6.5A，不每路再加 SMBJ。**

| 位号 | 型号/值 | 封装 | 连接 | 作用 |
|---|---|---|---|---|
| U16 | TPD4E1B06DCKR，4 通道 ESD，5.5 V，0.7 pF | SOT-363 SC70-6 | IO1–IO4 = `Net-(J4-Pin_1)`、`Net-(J5-Pin_1)`、`Net-(J6-Pin_1)`、`Net-(J7-Pin_1)`；GND=GND | 4 路 PWM 连接器侧 ESD（在 270 Ω 之后）；靠近 J4–J7 |
| C72–C75 | 100 nF 0603 50 V X7R，CL10B104KB8NNNC | 0603 | 每路 J4.2–J4.3 / J5.2–J5.3 / J6.2–J6.3 / J7.2–J7.3 | 每路 V_SERVO 本地高频去耦；紧贴连接器 |
| D3 | SMBJ6.5A（原有） | SMB | V_SERVO↔GND | 板级 V_SERVO 浪涌/反电动势 TVS；保留 |
| C26–C29 | 22 µF×2 + 100 nF + 470 µF（原有） | 1206/8×10.5 | V_SERVO↔GND | 板级 bulk；保留 |

- 为什么不每路加 SMBJ6.5A：4× SMB 封装面积大、30×50 放不下；D3 已在 V_SERVO 轨，C72–C75 提供每路局部去耦；U16 保护 4 条 PWM 信号。若 EMC/ESD 实测显示 V_SERVO 引脚注入严重，可在 J4–J7 附近加 1 只 `SMAJ6.5A`（SMA，单向）并重测；不预置 4 只。
- U16 与 270 Ω 的顺序：U16 在连接器侧（270 Ω 之后），ESD 电流先经 U16 钳位，270 Ω 限制流向 U6 的残余电流；U6 输出串联 270 Ω 对 ESD 也有一定限流。
- C72–C75 的 100 nF 不改变 V_SERVO 环路（4×100 nF 相对 C29 470 µF/C26/C27 22 µF 很小），只改善局部。
- BOM：U16 与 U13–U15 合并 Qty 4；C72–C75 并入 100 nF 行；J4–J7 保持。
- 验证：PWM 波形/过冲、V_SERVO 纹波、ESD 测试、2 A 负载下 J4–J7 温升；U16 放在 J4–J7 附近，C72–C75 紧贴各连接器 pin2/3。

### 6.4 J4–J7 pinout/丝印固定

- 固定线序：**Pin1 = PWM（信号）、Pin2 = +V（V_SERVO）、Pin3 = GND**；Pin1 方形焊盘/丝印“1”三角；J4=SERVO1=S1、J5=SERVO2=S2、J6=SERVO3=S3、J7=SERVO4=S4（与 J1.14/16/17/18 对应）。
- 丝印：每路 `J4 SERVO1`、`1 PWM`、`2 +V`、`3 GND`；再加“V_SERVO 4.1–6.0V, 2A total”或“5V recommended”。四组连接器朝向统一（当前 J4/J5 rot=90、J6/J7 rot=270+mirror 导致 pin1 左右不一致；原理图可读性统一，PCB 封装按 pin1 方盘/丝印核对）。
- BOM：J4–J7 Description 增加 pinout（§4.2 B-13）；不改变 MPN/Footprint/Qty/LCSC。
- 防反：PZ254V 裸排针无机械防反；Q5 舵机型号确定后，若插头可反插，需评估带键位/锁扣的 2.54 mm ≥3 A 连接器，或丝印+3D 验证并书面接受；这是 SRV-02 的剩余风险。
- 说明/标题：`PWM_CONN` 标题中的 `V+ TP95..98` 删除（TP95–98 已按 2026-12-20 删除）；`R63/66/69/72 100R` 改为 `270R`；`TP31..41` 改为 `TP31–TP34, TP36–TP39, TP41`。

### 6.5 Q24/2N7002 栅极驱动与 U6 OE 边界

- Q24（及 Q8–Q14、Q29）统一为 `2N7002LT1G`，Rating `60V 115mA 7.5Ω`；Q24 负载仅 R92 10 kΩ 的 0.5 mA，RDS(on) 在 3.2–4.2 V 下虽未规格化，但即使数百 Ω 仍能把 OE 拉低到 <0.8 V（5 V×Rds/(10 k+Rds)）。
- 当前 R90/R91=100 k/100 k，Q24 栅压 = BAT_SW/2 = **3.2–4.2 V**（BAT_SW 6.4–8.4 V）；onsemi 2N7002 的 RDS(on) 7.5 Ω 规格在 VGS=10 V，3.2–4.2 V 不是保证点。建议若 fix-safety 保留该分压，把 **R91 改为 150 kΩ**（Vgs=3.84–5.04 V，BAT_SW 6.4–8.4 V），R90 保持 100 k；这样低 BAT_SW/低温余量更好。该改动属于 U6 OE 网络，**本报告不单方面改 R91**，由 fix-safety 决定；若其改变 OE 拓扑（如改用 EN_SV 或加管），以 fix-safety 的 BOM 为准。
- **U6 OE 逻辑仍由 fix-safety 负责，本报告不决定**；相关 BOM/引脚：
  - U6 `SN74AHCT125DR`（SOIC-14）；Pin1/4/10/13 = 1OE–4OE，全部接 `Net-(Q24-D)`（建议命名 `U6_OE`）；Pin14 VCC=5V_CORE；Pin7 GND；Pin2/5/9/12 = 1A–4A；Pin3/6/8/11 = 1Y–4Y。
  - Q24 `2N7002LT1G`（SOT-23；1=G，2=S=GND，3=D=`Net-(Q24-D)`）；R90 100k（BAT_SW→Q24 栅）、R91 100k（栅→GND）、R92 10k（5V_CORE→U6_OE）。
  - R62/R65/R68/R71 输入 10k 下拉（本报告已改）；R64/R67/R70/R73 100k 连接器侧。
  - C58 100 nF + C59 10 µF（5V_CORE→GND，U6 去耦）；U6 的 ΔICC 在 3.3 V 输入、5 V VCC 下最大 1.5 mA/输入（TI），4 路都高时最多 6 mA；R92 0.5 mA；均应计入 5V_CORE 预算（`pwm-driver.md` G-3）。
  - 若 fix-safety 增加 U6_OE/Q24 栅测试点，建议用空号 TP92/TP93（TP92–94 目前空闲；但不要与 TP95–98 已删混淆）；本报告不强制。
- **不要重复决定 OE 逻辑**：本报告仅要求 BOM 中 U6/Q24/R90/R91/R92 的型号/额定与 fix-safety 最终一致；若 fix-safety 改 Q24 型号或 R90/R91 值，需同步 BOM 与网表。

---

## 7. 其他接口/BOM 相关必改项

| 类别 | 项 | 处理 | 依据 |
|---|---|---|---|
| 必改 | J1 MPN 1×10→1×11 | §4.2 B-1；原理图/网表/BOM/需求/说明同步 | `core.md` I-1 |
| 必改 | U11 BOM MPN/厂商 | §4.2 B-2（原理图已正确） | 网表/原理图 vs BOM 扫描 |
| 必改 | J2/J3 删除与 PAD | §1 | 补充单 §1；`charger-in.md` B1；`charger-core.md` C-1 |
| 必改 | BOM 厂牌/额定/无效 MPN | §4.2 B-4～B-10 | 公开数据手册/报告 |
| 必改 | 图面/标题文字 | 见 §6.4/§8；`PWM_CONN` 标题 `V+ TP95..98`、`R63.. 100R`；`CHARGER_IN/CORE` 标题 J2/J3；`TP31..41` | 图面与需求矛盾 |
| 必改 | U1 替代分支 | §4.2 B-3 | `charger-core.md` C-5 |
| 必改 | 5V_CORE 增量预算 | 触发 0.48 A + UART 0.25 A + 充电器/核心板；写入说明并实测（§9） | 补充单 §2/§3；`charger-in.md` G1 |
| 建议 | R97 升 1206 | 若 R97 温升不合格；先修正 Alternate 文字 | `说明 §3` |
| 建议 | R91 150k | 提高 Q24 Vgs 余量；由 fix-safety 决定 | `pwm-driver.md` G-5 |
| 建议 | U8/U9 完整订购号/LCSC | 采购确认；U8 `BMI088`、U9 `ADXL375BCCZ` | `imu-bmi.md` I-10、`imu-adxl.md` §5.9 |
| 建议 | SW1 料号/封装 | 仍 UNVERIFIED；必须拿到原厂图/样件；`power-mode.md` 阻断项，不因本次 BOM 修复自动关闭 | `power-mode.md` |
| 建议 | C29 3D/焊盘 | 470 µF 8×10.2 本体 vs 8×10.5 封装；3D 确认 | `说明 §12` |
| 建议 | 板级 5V/3A 预算 | 见 §9；U1 MP2672A 输入 1 A 充电约 1.9 A + 核心板 1.5 A 峰值 + 触发/UART；USB 3 A 可能不足；需限流/适配器/实测 | `charger-core.md` C-2/G1、`pwm-driver.md` A-5 |
| 建议 | 5V_IND 无 LDO / ACOK-STAT 5 V | 仍为跨区风险；`charger-status.md` CS-01/CS-04、`led-test.md` 重要-1；不属于本报告 BOM 行，但投板前必须关闭或书面接受 | 报告 |
| 建议 | ADC 故障保护 | D4 DNP 后 R45 开路无钳位；确认 Pico J1.19 绝对最大或加 1.8 V 精密钳位方案 | `adc.md` 重要-2/一般-1 |
| 建议 | 1.25T-7 兼容 | 若必须沿用 C 型板原装线，核对 Molex 53261-0471 与 1.25T-7-4AW 插合；否则重做线束 | §2.1 |
| 建议 | 20 区/交叉约束 | 当前 CORE 16 处交叉、`pwm_conn` 4 岛；新增器件会加剧；必须重排/书面豁免，不能保留旧“20/20 单一连通图”结论 | `core.md` I-2、`pwm-conn.md` 重要-1 |

### 7.1 必改 / 建议 / 仅文档一览

| 级别 | 条目（对应章节） |
|---|---|
| **必改—设计/BOM** | ① 删除 J2/J3，新增 PAD1–3、B−=GND、BM 网络、TP1/18/27、极性/颜色/首件测压（§1）；② J8 Molex 53261-0471 + U17/F1/D8/C69–C71 + R106/R107/D5/D6/R108/R109 + TP79/80（§2）；③ J9 HX25418-3A + C65/C66（§3）；④ J1 PPTC111、U11 TL431BL3T、U1 删除 -000E 分支、L2/L3 XAL4030、R40 1206、R28 单独 0.5 W、R63 270Ω、R97 Alternate、Q8–Q14/Q24/Q29 2N7002LT1G、D4 DNP+MMSZ4678T1G、12 行 CL* Samsung、TP36/37/38/41 描述、J4–J7 Description pinout（§4.2）；⑤ R59–R61 4.7k、U12 OR、R110–R112 33Ω、U13–U15 ESD、C67/C68、3V3_IMU 核算文件（§5）；⑥ R62/R65/R68/R71 10k、U16 ESD、C72–C75 100nF、J4–J7 pinout/丝印（§6）；⑦ 图面标题 J2/J3、PWM_CONN 100R/TP95–98、TP31..41、CHARGER 标题（§6.4、§8）。 |
| **必改—文档/需求** | J1 MPN 需求行、BAT-06 直焊标识/首件、BAT-11 D4 DNP、IF-04 TP 映射、IMU-02/05、SRV-07、PWR-12 5V 预算、D-02/D-03、`原理图说明` §2/§11/§12、`核心IC选型`、`核心板22pin`、BOM 行/TP 映射、DartVision 符号/封装、删除 XT30 封装、3D/装配（§8）。 |
| **建议** | R97 升 1206、R91 150k（fix-safety）、U8/U9 完整订购号/LCSC、SW1 料号/封装、C29 3D、J4–J7 防反连接器、IMU 区 GND TP、U6_OE/Q24 栅 TP、47pF UART、D4 精密 1.8V 钳位/ADC 绝对最大确认、J8 与 1.25T-7 兼容、PTC 高温降额、U17 5V 输出容差（§4.6、§9）。 |
| **仅文档（统计/措辞）** | `原理图说明` 134 行/293 位号、77 TP、A1 统计、20/20 单图旧结论、J3 仅 BM 旧句；BOM 通用 TP 描述/TP 缺号说明；`TP` 历史编号说明；`CHARGER`/`PWM_CONN` 标题旧元件计数；`核心IC选型` 旧 BOM 口径；`需求单` 旧 J1/电池描述（§8）。 |

---

## 8. 需要修改的需求/说明/文档

| 文件 | 位置 | 必须修改内容 |
|---|---|---|
| `飞镖视觉载板_补充需求单.md` | §2/§3/§4 | 标记为已批准/纳入基线（当前未跟踪）；在 §4.1 填：J8 Molex 53261-0471；Pin4 5V 经 U17+F1，最大 0.25 A，反灌阻断，输出约 4.6–5.0 V；33 Ω + ESD + 4.7 k 上拉，47 pF 不贴；在 §4.2 填：包侧也改裸线、无连接器；J9 HX25418-3A/公针/1 脚方向；触发线 0.48 A、C65/C66 本地去耦 |
| `飞镖视觉载板_需求单.md` | line 527（J1） | `PPTC101LFBN-RC ×2` → `PPTC111LFBN-RC ×2`；补充“1×11、3 A、8.51 mm、1/22 同端” |
| 同上 | BAT-06 / BAT-11 / IF-04 / IMU-02/05 / SRV-07 / PWR-12 / D-03 / D-02 | BAT-06 增加直焊 PAD 的极性/颜色/首件测压；BAT-11 改“D4 默认 DNP，分压/滤波默认贴装”；IF-04 增加 TP1/TP18/TP27/TP79/TP80 映射与 B−=GND；IMU-02/05 增加 4.7 k 上拉、OR 门、ESD/串阻；SRV-07 记录 270 Ω+U16+C72–C75；PWR-12 增加触发/UART 5V 预算；D-03 增加 3V3_IMU 核算文件；D-02 增加 PAD/DNP/MPN 校验 |
| `原理图说明.md` | line 1、21、26、32、42、58、60、62、160、184–188、195、204 | 更新 BOM 行/位号/TP/网络/A2 统计；删除“134 行/293 位号”“77 TP”“J3 仅 BM”“J2”等旧数据；重写 §2 分区表（当前 A1 历史数据）；更新 §11 最终验证；§12 未决项增加 5V_CORE USB 预算、3V3_IMU、J8/J9、U1 MP2672A、D4 DNP、L2/L3 高度、270 Ω 舵机输入、PAD 应力释放等；新增 §14 电池直焊/首件、§15 UART/触发接口、§16 IMU 防护/3V3_IMU、§17 BOM/TP 映射 |
| `原理图/飞镖视觉载板/飞镖视觉载板_BOM.csv` | 全表 | 重导后按 §4.2/§4.3 修改现有行与新增行；删除 J2/J3；预期 143 行/327 位号（含 PAD）或 141 行/324 位号（不含 PAD）；D4 DNP=Y；J1 Qty=2；LCSC 剩余项由采购补齐 |
| `核心IC选型.md` | U1/J1/L2/L3/U11/U8/U9/D4 行 | U1 保留 -0000、删 -000E 分支；J1 PPTC111；L2/L3 XAL4030；U11 TL431BL3T；D4 改 MPN/DNP；增加 OR 门/ESD/连接器/BOM 字段；3V3_IMU 预算 |
| `核心板22pin_IO分配核对.md` | pin4/5 行 | 增加 J8 Pin1=RXD→J1.5、Pin2=TXD→J1.4、Pin3=GND、Pin4=5V_OUT；TP79/80 保留；UART2 共享固件调试 |
| `原理图绘制交接说明.md` | 分区/丝印/自检 | 如仍要求“每区 ≤5 交叉/单一连通图”，必须把新增 UART/IMU/PWM 器件纳入自检；否则书面豁免；TP 缺号/丝印规范 |
| `DartVision.kicad_sym` / `DartVision.pretty/` | 库 | 新增 `BATT_PAD_MAIN`/`BATT_PAD_BM`、`UART_DEBUG_4P`、`TRIG_3P` 符号（或通用 Conn_01x04/01x03 + Description）；新增 `BATT_PAD_MAIN_2xPTH`、`BATT_PAD_BM_1xPTH`、`HX25418-3A_1x03_P2.54mm_Vertical`；删除 `XT30PW-M.kicad_mod`；J8 用 KiCad 标准 Molex 封装；`fp-lib-table`/`sym-lib-table` 不改（DartVision 已映射） |
| 原理图/网表/BOM/ERC/PDF/PNG | 全部 | 重新导出；更新标题、BOM、TP 映射、ERC 0/0；3D/装配报告更新 J2/J3 删除、PAD/J8/J9/L2/L3 高度、线缆路径 |
| `开工资料/评审_需求单可行性.md` | 电池/接口 | 如仍引用 XT30/J3 或旧 BOM，同步为 PAD 直焊/UART/触发；不重要但避免旧结论误导 |

**TP 映射/缺号（写入说明）**：
- 现 BOM 共 73 个 TP；缺号 1–98 中：`28、29、30、35、40、42–45、48、49、54、58、59、67、81–83、92–98`。其中 95–98 为甲方 2026-12-20 有意删除；TP35/40/42–45/48/49/54/58/59/67/81–83/92–94 未分配/历史删除，不应在标题写“TP31..41”或“TP1..91”造成误解。建议标题写明确集合：`TP31–TP34, TP36–TP39, TP41`、`TP88–TP91` 等。
- 关键 TP：TP1=B+、TP18=GND(B−)、TP27=BM、TP68=3V3_CORE、TP69=3V3_IMU、TP70/71/72=SCLK/MOSI/MISO（SoC 侧）、TP73/74=BMI_CS1/2、TP75=ADXL_CS、TP76/77=BMI_INT_A/B、TP78=ADXL_INT1、TP79/80=UART2_TX/RX（SoC 侧）、TP84–87=PWM_S1–S4、TP88–91=J4–J7 PWM 连接器侧。完整 73 个 TP→网络表可由附录 A 的解析脚本生成；`原理图说明.md` 应加入该表。

---

## 9. 剩余风险 / 采购待确认（投板前关闭）

| 风险/待确认 | 影响 | 建议关闭方式 |
|---|---|---|
| J8 Molex 53261-0471 与 C 型板原装 `1.25T-7-4AW` 插头互配性 | 若不能互插，调试线需重做或换连接器 | 首件实物插合；若必须兼容原装线，改 1.25T-7-4AW 并重核封装/1 脚；本板同时采购 Molex 51021-0400 插头线 |
| J9 HX25418-3A 与触发装置“带耳杜邦”插头的公母/锁扣/1 脚 | 反插/插不进/接触不良 | 首件插合；确认母壳/公针；若 3D 高度不够改 HX25418-3WA 弯插；必要时改标准 2.54 mm 排针并另做防反 |
| U1 MP2672A 数据手册/OTP/ACOK-STAT 绝对最大/库存 | -0000 是否 8.4 V/1 A/45 µF SYS 兼容；ACOK/STAT 5 V 上拉风险；-000E 分支不可混用 | 取得 MP2672A 官方数据手册；核对 REG00H、CV/ISET/VLIM、ACOK/STAT 绝对最大；确认 -0000 库存；若不可得，按 MP2672GD-0000-Z 评估并重验 |
| 5V_CORE USB 5V/3A 预算（触发 0.48 A + UART 0.25 A + 充电器约 1.9 A + 核心板） | USB 档 3 A 适配器可能过载/掉压，充电降流或核心板复位 | 实测 5V/3A/2A + 触发点亮 + UART 负载 + 充电；必要时限制充电电流/触发占空比/适配器规格；写入说明；不能只靠 layout |
| 3V3_IMU 预算/容性负载/上电时序 | 核心板 3V3 OUT 余量/EA3036C 输出电容上限未知；IMU 3V3 过冲/反灌 | 按 §5.5 补核算文件 + 实测；必要时减 C50/C52/C54 或改局部 LDO |
| D4 默认 DNP 后的 ADC 故障保护 | R45 开路时 J1.19 可被 101 kΩ 上拉到 8.4 V；ADC 绝对最大未知 | 确认 Pico Mini J1.19 绝对最大/ESD 结构；若必须钳位，验证 MMSZ4678T1G（1.89 V 上限/漏电）或 LM4040-1.8 类；写入说明 |
| Q24 栅压 3.2–4.2 V 低于 2N7002 的 10 V RDS(on) 规格 | 低 BAT_SW/低温下 U6_OE 低电平余量 | fix-safety 决定是否 R91=150k/改低 Vth MOS；样机测 6.4 V/−40 °C；本报告已把 Q24 型号/额定改对 |
| U6 OE 逻辑（fix-safety）与 BOM 联动 | 若改 EN_SV/加管，R90/R91/Q24/BOM 需同步 | 与 fix-safety 合并；本报告 §6.5 列共享位号；不要两次改动同一网络 |
| 270 Ω 舵机串阻与舵机输入特性 | 低阻/光耦输入可能高电平不足 | 拿舵机规格书/样件测输入电流；Q5；若>1 mA 回退方案；首件测 4/5/6 V 档 |
| J4–J7 防反 | 裸排针可反插，可能把 V_SERVO 加到信号脚 | 舵机型号确定后评估带键位/锁扣连接器；否则丝印+3D 验证+书面接受 |
| L2/L3 高度 3.1 mm（原 2.1 mm） | 可能与核心板/3D 夹紧件干涉 | 3D 检查；若不够，选更低高度/更大电流的 3.3 µH（需重新核对 Isat/DCR）；不要再用 XAL4020-332ME |
| J1 PPTC111 库存/高度/脚长 | 采购/装配 | 采购确认；1×11、3 A、8.51 mm；与核心板排针/3D 匹配 |
| PAD 直焊的机械/载流/首件 | 5 A 温升、焊点拉脱、反接 | 2 oz/宽铜/过孔；NPTH 应变释放；首件测压/温升/拉力；SOP |
| 电池包侧无连接器/1S 串联 | 1S 保护板是否可串联；包侧换线安全 | 1S 板厂家书面确认；包侧保留 BMS；不焊裸电芯；装配由有资质人员；首件测压 |
| 30×50 密度/20 区/交叉 | CORE 16 处交叉、pwm_conn 4 岛；新增器件后可能超 5；20 区不能新增 | 重排 CORE/IMU/PWM，或按交接说明 §3.11 合并/拆分并书面说明；不要保留旧“20/20 单图”结论 |
| 采购 LCSC 122/130 待核 | 无法直接下单/贴片 | 采购按 AVL 补齐；本报告给出新料 LCSC 但需复核库存；PAD 非采购 |
| SW1 未核实/`power-mode` 阻断 | 模式/充电隔离无法签核 | 拿原厂图/样件逐档测试；改料号需同步封装/BOM |
| 5V_IND 无 LDO、ACOK/STAT 5 V、VLIM 4.53 V | 跨区可靠性/充电降流 | 按 charger-status/charger-core/led-test 报告关闭；属于充电/4LED 负责人，不在本报告 BOM 行内，但投板前必须处理或书面接受 |
| 电池 5 A 与 BMS 3–5 A；2S 6.8 V 2 A 满载/6.4 V 降额 | 载流/热/续航 | layout/热/实测；见 PWR/MECH 报告；与 PAD 铜皮一起验证 |

---

## 附录 A　脚本扫描记录（BOM ↔ 网表）

**输入**：`飞镖视觉载板.net`（2026-12-20T20:24:07，124 net，289 comp）、`飞镖视觉载板_BOM.csv`（130 数据行，289 refs）。**方法**：S 表达式解析 + CSV 展开 `Reference(s)`；逐位号比较字段；封装/额定文本与厂牌/MPN 前缀启发式筛查。

**A.1 基线统计**

```
BOM rows 130; refs 289; unique 289
net comps 289
in BOM not net: [] ; in net not BOM: [] ; dup refs: []
Qty mismatch: line 20 J1 qty 2 vs refs 1 (intentional: 2x 1x11)
field mismatches vs netlist: 2
  line 131 U11 MPN BOM=MP2672AGD-0000-Z vs net=TL431BL3T
  line 131 U11 Manufacturer BOM=Monolithic Power Systems vs net=STMicroelectronics
DNP: all 130 = N
LCSC '待核': 122/130
Alternate contains 'verify': 50
footprint/rating text conflicts: line 69 (1206 vs 0603), line 103 (0805 vs 0603)
```

**A.2 器件属性/MPN 问题的类型（含脚本不能直接判定、经数据手册核对的）**

| 类型 | 位置 | 结果 |
|---|---|---|
| BOM 与原理图不一致 | U11 | 仅 U11 两字段；其余 BOM 与当前（含错误）原理图一致 |
| 采购料号错误 | J1、U11、L2/L3、D4 | J1 1×10；U11 错；L2/L3 无效值；D4 不存在的 1.8 V 档 |
| 额定/文字错误 | R28 组、R97、Q8–Q14/Q24/Q29、R40 | 1206/0603 矛盾；300 mA；0.1 W |
| 厂牌错误 | 12 行 CL* | Murata → Samsung |
| 替代料分支 | U1 | -000E + 4.7 µF SYS 与 -0000 + 45 µF 不一致 |
| 默认贴装/漏电风险 | D4 | 1.8 V 齐纳在 1.4 V 漏电；1.89 V 上限；MPN 不存在 |
| 缺位号/删除 | J2/J3 | 未按补充单删除 |
| 文字/映射 | TP36/37/38/41、通用 TP、TP 缺号、`PWM_CONN`/`CHARGER` 标题 | 见 §7/§8 |
| 采购占位 | 122/130 LCSC、50 verify | 未闭合；本报告给新料 LCSC 但需采购复核 |

**A.3 TP 基线**：73 个；缺号 1–98 为 `[28,29,30,35,40,42,43,44,45,48,49,54,58,59,67,81,82,83,92,93,94,95,96,97,98]`；TP1/TP18/TP27 → B+/GND/BM，TP79/TP80 → TX/RX（SoC 侧）。完整 73 个 TP 的网络映射可由同一脚本从 `.net` 生成。

**A.4 证据文件/报告**

- `core.md`：B-1（XH1.25 缺）、I-1（J1 PPTC101=1×10）、I-2（CORE 16 交叉）、G-2（3V3_IMU 核算缺失）。
- `charger-in.md`：B1（J2 未删）、I1（XT30 占位/极性）。
- `charger-core.md`：C-1（J3 未删）、C-4（R28 功耗/1206 文字）、C-5（U1 -0000/-000E）、C-6（BM 网络/标识）、C-9（BM 断开安全）。
- `adc.md`：重要-1/2/3（D4 漏电/上限/MPN）、一般-1（DNP 变体）。
- `imu-bmi.md`：I-1（R59/R60 100k）、I-2（OR 门）、I-3（BMI 去耦）、I-4（IMU-05 ESD/串阻）、I-5（3V3_IMU 预算）。
- `imu-adxl.md`：重要-1（OR 门）、重要-2（ESD/串阻）、一般-1（C54/C55/C57 厂牌）、一般-2（3V3_IMU 预算）。
- `pwm-conn.md`：重要-1（4 岛/D-13）、重要-2（100R BOM 1206/0603）、建议-1（短路电流）、建议-2（每路 TVS/去耦）、一般-2（pinout/防反）。
- `pwm-driver.md`：I-1（U6 OE 逻辑，fix-safety）、G-2（U6_OE 未命名/无 TP）、G-3（R92/ΔICC 预算）、G-4（C58/C59 厂牌）、G-5（Q24 额定/栅压）、S-1（10k 下拉）、S-3（100 Ω 短路）。
- `led-test.md`：重要-2（R40 功率）、建议-2（TP36/37/38/41 描述/TP 缺号）。
- `charger-status.md`：CS-01（ACOK/STAT 5 V）、CS-02（R33/R39 重复下拉）、CS-04（5V_IND 无 LDO）等（跨区，非本次 BOM 行）。
- `power-mode.md`：SW1 未核实/模式安全（采购/样机项）。

---

## 附录 B　TP 映射与缺号

**关键 TP 映射（73 个中的新增/修改关注点）**

| TP | 网络 | 用途 |
|---|---|---|
| TP1 | B+ | 电池正极/首件上节测压 |
| TP18 | GND | B−/首件下节测压 |
| TP27 | BM | 2S 中点/首件测压 |
| TP68 | 3V3_CORE | 磁珠前 3.3 V |
| TP69 | 3V3_IMU | 磁珠后 3.3 V |
| TP70/71/72 | SPI_SCLK/MOSI/MISO（SoC 侧） | 5 MHz SPI 波形 |
| TP73/74/75 | BMI_CS1/BMI_CS2/ADXL_CS | 片选默认高/时序 |
| TP76/77/78 | BMI_INT_A/BMI_INT_B/ADXL_INT1 | 中断 |
| TP79/80 | UART2_TX/UART2_RX（SoC 侧） | 调试串口/保留 |
| TP84–87 | PWM_S1–S4 | U6 输入 |
| TP88–91 | J4–J7 PWM（连接器侧） | 舵机信号/串阻后 |

**缺号 1–98**：28、29、30、35、40、42、43、44、45、48、49、54、58、59、67、81、82、83、92、93、94、95、96、97、98。TP95–98 为 2026-12-20 甲方有意删除；其余为未分配/历史删除。建议在 `原理图说明.md` 的 TP 表注明“编号不连续是有意的；不要按最大编号推断数量”。

---

## 附录 C　关键设计计算/引用速查

- **R59/R60/R61**：`V_CS = 3.3×Rpd/(R_pull+Rpd)`；Rpd=16/25/43 kΩ；4.7 kΩ → 2.55/2.78/2.97 V；100 kΩ → 0.46/0.66/0.99 V；BMI/ADXL VIH=2.31 V。
- **R40**：`P = [2×(5.5−2.0)/330]^2×330 = 0.148 W`；1206 0.25 W=59%。
- **R28**：`I=4.2/(100+2.1)=41.1 mA`；`P=0.169 W`；0.5 W 更稳。
- **R63**：`I_short(5V)=18.5 mA`；`I_short(6V)=22.2 mA`；`P=0.093/0.133 W`；U6 abs max 25 mA。
- **UART 5V**：`V=5V_CORE − I×(0.55Ω+0.079Ω)`；0.25 A 时约 4.6–5.0 V；F1 0.25 A hold；U17 反向阻断。
- **触发 5V**：`2.4 W/5 V=0.48 A`；C65 10 µF + C66 100 nF；5V_CORE 增量 0.48 A。
- **3V3_IMU**：典型约 6.0 mA，最坏约 8.7 mA，预算 15 mA；FB1 0.10 Ω→1.5 mV；总电容约 31.5 µF（板）。
- **HX25418-3A**：3 A/250 V，2.54 mm，3P，直插，~11.8 mm 高；`C704568`。
- **Molex 53261-0471**：1.25 mm，4P，卧式 SMT，1 A/125 V，mated height 3.4 mm；`C240847`；配 `51021-0400` + `50079-8000`/`50058-8000`。
- **U17 LM66100DCKR**：1.5–5.5 V，1.5 A，79 mΩ，SC70-6；`C2869734`。
- **U12 SN74LVC1G32DBVR**：1.65–5.5 V，单路 OR，SOT-23-5；`C10096`。
- **ESD 阵列 TPD4E1B06DCKR**：4 通道，5.5 V，0.7 pF，0.5 nA，SC70-6；`C840093`。
- **F1 1206L025YR**：0.25 A hold/0.5 A trip/16 V；`C99561`。

---

## 附录 D　本文未决定、明确交给其他负责人的事项

1. **U6 OE 逻辑**：由 fix-safety 决定；本报告只给共享 BOM/引脚（§6.5），不决定 EN_SV/BAT_SW 逻辑。
2. **U1 充电器阈值/VLIM/ACOK-STAT 上拉**：属于 charger/4LED 负责人；本报告只修正 U1 MPN/替代料/BOM 行。
3. **cutoff/OVP/电源开关**：属于 fix-safety/电源区；本报告不改 R12/R17/R18/RV1/U10/U11 电气参数（U11 BOM 行除外）。
4. **SW1 料号/封装**：属于 power-mode/采购；本报告只标记风险。
5. **5V/3A 适配器与电池续航**：需系统实测；本报告给增量负载与预算风险，不替代 PWR 实测。
6. **3D/结构**：J8/J9/PAD/电池线/触发线/核心板夹紧/舵机插头/UART 插头/触发插头需 3D 报告；本报告给尺寸/方向/间隙要求。

---

*报告完。本文仅写入 `/home/lou/文档/RV1103载板_修复分析/03_interface_bom.md`，未修改项目文件。*
