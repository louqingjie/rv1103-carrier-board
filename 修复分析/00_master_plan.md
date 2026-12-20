# 飞镖视觉载板修复总计划（Lead 合并稿）

基线：Git `703700a`。目标：按 20 区审阅 + 三路修复分析关闭问题，原理图复审冻结后进入 PCB，最终交付完整制造/装配文件。当前只做分析与方案，未改项目文件。

## 1. 依据与合并原则

- 20 区独立审阅报告：`/home/lou/文档/RV1103载板_逐区审阅/`（20 份）。
- 修复分析：
  - `01_power.md`：5V_IND LDO、OVP_5V 比较器/基准、U10 阈值、5V_CORE 反馈/环路、VLIM、R14。
  - `02_safety.md`：SW1 实料、cutoff 单点风险接受、C63/R104、U5 去耦、Q1 软启动、U6 OE、Q1/Q2/Q24 BOM。
  - `03_interface_bom.md`：J2/J3→PAD、J8 UART、J9 触发、BOM 纠错、IMU/PWM 防护。
- 用户补充需求已定：电池全直焊；4pin XH1.25 UART 调试口（线序照 C 型手册：Pin1=RXD→J1.5、Pin2=TXD→J1.4、Pin3=GND、Pin4=5V）；触发装置 5V 供电（3-Pin 带耳杜邦口，UART NC，掉电保存，仅运动点亮约 2.4W 峰值，5V_CORE 供电不改电源原理图，layout 增余量）。
- 用户授权自主决策，不再提问；所有未决按“安全优先、可制造、可验证”处理，并在文档记录残余风险。

## 2. 统一编号（解决三报告冲突）

- U11 = TLV3201AIDBVR（SOT-23-5）替代原 U11 TL431；U12 = SN74LVC1G32DBVR（SOT-23-5，OR 门）；U13–U16 = TPD4E1B06DCKR（SC70-6，4 通道 ESD）；U17 = LM66100DCKR（SC70-6，理想二极管）；U18 = REF3025AIDBZR（SOT-23-3）；U19 = TLV76701DRVR（WSON-6 2×2，含 PAD）。
- 新电阻：R106/R107 = UART TX/RX 33Ω；R108/R109 = UART 端口上拉 4.7k；R110–R112 = SPI SCLK/MOSI/MISO 33Ω；R113/R114 = 5V_IND LDO 反馈（49.9k/10k）。
- 新电容：C65/C66 = 触发 J9 10µF/100nF；C67 = U12 去耦 100nF；C68 = BMI088 VDDIO 100nF；C69 = UART_5V_IN 100nF；C70 = UART_5V 1µF；C71 = UART_5V 100nF；C72–C75 = 四路 PWM 本地 100nF；C76 = U19 输入 1µF；C77 = U11 VCC 100nF；C78 = U18 VIN 100nF；C79 = 47pF C0G DNP 跨 R12；C80 = U5 本地 100nF；C81 = Q1 栅-源软启动 1µF/25V（B-1 修正后）。
- 新器件：F1 = 1206L025YR；D5/D6 = PESD5V0F1BL,315；D8 = PESD5V0S1BL,315；J8 = Molex 53261-0471；J9 = HX25418-3A；PAD1/PAD2 = B+ / B− 直焊焊盘；PAD3 = BM 直焊焊盘。
- 删除：J2、J3、Q20、R82、R14。
- 预计最终约 327 个位号（J1 为 1 个位号/Qty2；PAD 三位号）。最终以重导网表/BOM 为准。
- 符号/封装：U11、U13–U16 自定义符号；U18 需将 `Reference_Voltage:REF3025`（extends REF3012）展平或自建；U12、U17、U19 用标准库；新增自定义封装 `BATT_PAD_MAIN_2xPTH`、`BATT_PAD_BM_1xPTH`、`SW_JS203011SCQN`、`HX25418-3A_1x03_P2.54mm_Vertical`；J8 用 KiCad 标准 Molex PicoBlade 封装；L2/L3 用 `Inductor_SMD:L_Coilcraft_XAL4030-XXX`；Q1/Q2 仍用 SOIC-8 封装；Q24/Q8–Q14/Q29 仍用 SOT-23。
- TPD4E1B06 正确脚位：1=IO1、2=IO2、3=GND、4=IO3、5=IO4、6=NC（SC70-6）；未用 IO 接地，pin6 NC（no-connect）。

## 3. 电路修改（详见三份分析报告，按统一编号）

### 3.1 接口与 BOM（03 报告）
- J2/J3 删除；PAD1=B+（2 个 PTH）、PAD2=B−/GND（2 个 PTH）、PAD3=BM（1 个 PTH）；网络 `B+`/`GND`/`BM`（原 `Net-(J3-Pin_2)` 加 BM 标签）；保留 TP1/TP18/TP27。焊盘尺寸/载流按 03 §1。
- J8 UART：`UART2_TX` = J1.4/TP79/R106.1；`UART2_RX` = J1.5/TP80/R107.1；`UART2_TX_PORT` = R106.2/J8.2/D5/R109；`UART2_RX_PORT` = R107.2/J8.1/D6/R108；`UART_5V_IN` = F1.2/U17.1/C69；`UART_5V` = U17.6/U17.3/C70/C71/D8/J8.4；J8.3=GND。R108/R109 上拉到 3V3_CORE。J8 Pin1=RXD、Pin2=TXD、Pin3=GND、Pin4=5V_OUT。保留 TP79/TP80。U17/F1/D8/C69–C71 按 03 §2.3。
- J9：Pin1=GND、Pin2=5V_CORE、Pin3=NC；C65/C66 本地 5V_CORE–GND。
- IMU：R59/R60/R61 → 4.7kΩ；SPI 网络拆分：`SPI_SCLK` (J1.7/TP70/R110.1) → `SPI_SCLK_IMU` (R110.2/U8.8/U9.14)；`SPI_MOSI` (J1.8/TP71/R111.1) → `SPI_MOSI_IMU` (R111.2/U8.9/U12.1)；`SPI_MISO_IMU` (U8.10/U8.15/U9.12/R112.1) → `SPI_MISO` (R112.2/J1.9/TP72)；U12.2=ADXL_CS、U12.4=ADXL_SDI→U9.13、U12.5=3V3_IMU、U12.3=GND；C67 100nF；U9.13 不再直接接 SPI_MOSI。U13/U14/U15 ESD 接线按 03 §5.3；C68 100nF 加 U8 VDDIO；其他去耦按 03 §5.4。新增 3V3_IMU 核算文档（03 §5.5）。
- PWM：R63/R66/R69/R72→270Ω 1206；R62/R65/R68/R71→10kΩ；U16 ESD 原四路 PWM 连接器侧；C72–C75 四路 V_SERVO 本地 100nF；J4–J7 pin1=PWM/pin2=V_SERVO/pin3=GND。
- BOM 纠错按 03 §4.2/§4.3 与 02 §6：J1→PPTC111LFBN-RC(Qty2)；U11 行换新 U11；U1 保留 -0000、删除 -000E 分支；L2/L3→XAL4030-332ME；R40 330Ω 1206；R28 单独 100Ω 0.5W 1206；R97 升级 1206 0.25W（RC1206FR-07470RL，峰值约 0.15W）；Q24 改 BSS138LT1G，Q8–Q14/Q29 均 2N7002LT1G（60V/115mA/7.5Ω），Q1/Q2→FDS4435BZ；D4 DNP+MMSZ4678T1G；CL* 厂牌 Samsung；TP36/37/38/41、通用 TP、J4–J7 Description 等按 03。

### 3.2 电源与安全（01/02 报告）
- 5V_IND：在 Q6.3 后新增 `5V_IND_IN`，Q6.3→U19.6/EN 短接（U19.Input），U19.1 OUT→5V_IND，U19.2 FB→R113(49.9k)/R114(10k) 分压，U19.3/5/PAD→GND；C76 1µF input；C77 100nF U11 VCC；C78 100nF U18 VIN；C40/C41 保持输出。目标 4.79V（防 MP2672 ACOK/STAT >5V）。Q6/OFF_N 逻辑不变。
- OVP_5V：删除 Q20、R82；U11 换 TLV3201 比较器，U18 REF3025：U11.1 OUT→R83(2.2k)→Q21 基极（Net-(Q21-B)）；U11.2 GND；U11.3 IN+=R80/R81/C61；U11.4 IN−=U18.2 OUT；U11.5 VCC=5V_CORE+C77；U18.1 IN=5V_CORE+C78；U18.3 GND；R80=1.13k 0.1%；C61=220pF C0G；R83=2.2k；R81 1.0k 不变。目标 5.325V typ（0–60°C 5.29–5.36V；−40–125°C 5.25–5.40V）。
- OVP_SERVO：R85=1.62k 0.1%；C62=10nF X7R 0603；U10 仍 TL431BL3T；阈值 6.54V typ（6.40–6.69V full temp）。保留 Q22/Q23/Q27/Q28/R87–R89/R95 等。
- 5V_CORE：R12=56.2k 0.1%、R13=10.2k 0.1%；C79 47pF C0G DNP 跨 R12；C24/C59/C9/C10 暂不变；反馈保持 Q3 后。删除 R14。VLIM：R24=102k 0.1%、R25=35.7k 0.1%；C? no.
- SW1：旧 SK-23D02 占位/封装弃用，改用 C&K JS203011SCQN（8-pad SMD，COM=3/7；a=BAT=3-4/7-8，b=USB=3-2/7-6，c=OFF=3-1/7-5）；SW1 新符号/脚名：1=OFF_N、2=USB_N、3=GND、4=BAT_N、5=NC、6=NC、7=AO_SRC、8=GND；封装 `SW_JS203011SCQN`；旧 SS_2P3T 占位封装删除。TP4/5/6/7 随网络。
- cutoff 单点：正式风险接受（不改冗余）+100% EOL 截止功能测试+故障注入+BMS 兜底；写入说明/需求（02 §2.5/§8.3）。
- RC/U5：C63=1µF/50V X7R 0805（Samsung CL21B105KBFNNNE），R104 不变；C80=100nF U5 本地去耦（V_CUT–GND）。100% EOL 6.20V 跳闸（板端；低于 U4 最坏 6.264V），t_TRIP 1.0–2.0s，6.85–6.90V 释放，负载关断在 3.0s 检查。
- Q1：R93=4.7kΩ、C81=1µF/25V 跨 AO_GATE–B+，R5/R6=100kΩ（B-1 修正：AO_GATE≈0.52–0.69V，Q1 VGS≈−5.88…−7.71V，Q29 正常关断、R97 不放电；Q1 通道关断约 32–67ms，负载关断约 0.15–0.18s；软启动 τ≈4.3ms、峰值约 2.5–3.2A 待样机/复仿）；Q1/Q2=FDS4435BZ（SO-8）；Q24=BSS138LT1G（SOT-23）；Q8–Q14/Q29=2N7002LT1G；D1 MPN=BAT54C-7-F。
- U6 OE：R90=10kΩ，R90.1 改接 EN_SV（新增 EN_SV 全局标签至 PWM_DRIVER）；R91=1MΩ 下拉；R92=10kΩ 保留；Q24=BSS138LT1G；U6.1/4/10/13 仍接 U6_OE；Q24 栅极由 EN_SV 驱动。
- 5V_IND LDO 的 U19 编号、C76/C77/C78、R113/R114 已统一；原 01 报告中的 U13/C65–C68/R106–R107 等编号按上表替换。

### 3.3 文档
- `原理图说明.md` 全面更新：A2 当前统计、各区元件/网络/TP 映射、新安全阈值与部件、BOM/TP 表、5V_IND/OVP/SW1/Q1/U6/cutoff FMEA 结论、风险接受、EOL 测试；删除旧 A1 数据（03/01/02 清单）。
- `飞镖视觉载板_需求单.md`：J1 MPN、D4 DNP、BAT-06 直焊、IF-04 TP 映射、PWR-04/05/06/07/13 新阈值/温度范围/VLIM、BAT-07 风险接受/EOL、IMU-02/05、SRV-07、D-02/D-03 等；保留 MUST 原文，风险接受用偏差/接受记录附加。
- `核心IC选型.md`：U11 比较器+基准、U10 6.54V、5V_IND LDO、R12/R13、VLIM、XAL4030、SW1、Q1/Q2/Q24、OR/ESD、3V3_IMU 预算。
- `核心板22pin_IO分配核对.md`：J8 线序与 TP79/80；UART2 共享。
- `飞镖视觉载板_补充需求单.md`：填写最终连接器/5V 保护/触发连接器方案，仍以最新确认为准。
- BOM 最终重新生成/校核；ERC 0/0；PDF/PNG/说明一致。
- 3D/装配：核心板投影下可放低矮器件；J8/J9/SW1/电池线与 3D 夹紧件；后续在布局阶段出 3D 检查报告。

## 4. 执行与验证顺序

1. 在临时副本修改原理图（`schpatch` 工具）→ ERC 0/0 → 导出网表 → diff 核对每个网络变化；不直接覆盖真实文件，先交 Lead 检查。
2. 更新符号库/封装库（自定义项）；确保 `.kicad_sch` 内嵌库、DartVision.kicad_sym、DartVision.pretty、Switch_Slide.pretty 一致。
3. 重导 BOM/网表/ERC/PDF/PNG，与计划核对：无 J2/J3/Q20/R82/R14；新增件全部在；MPN/厂牌/值/封装/网络正确。
4. 独立复审（新子代理，不复用旧结论）→ 修复复审发现 → 冻结原理图并提交。
5. 进入 PCB；30×50 可行性由 pcb-tooling 深入分析（J1 投影 courtyard 裁剪、TP 最小 courtyard、双面、可选件裁剪）；**不得擅自放宽 30×50 MUST**，如实测仍不可能，由 Lead 基于数据决策并记录。
6. PCB 布局/布线/DRC/独立复审/修正/最终 Gerber/钻孔/BOM/坐标/装配/3D/DRC/README；提交 Git。

## 5. 当前待决（技术阻塞）

- 30×50 面积：pcb-tooling 正在复核，禁止直接放宽；若仍不够，候选裁剪顺序见对话（UART 上拉/触发去耦/PWM ESD 等），最终由 Lead 决定并在报告记录。
- SW1/Q1/Q2/Q24、U11/U12/U13–U16/U18/U19、PAD、SW1 新封装等新 symbol/footprint 需制作与验证。
- 5V_CORE 全温 ±3%：fix-power 建议 0–60°C 工作范围；若要求 −40–125°C 需 0.05%/±10ppm 或改要求；当前按 0–60°C 记录（在需求/说明写明口径）。
- MP2672A 数据手册（项目仅有 MP2672 Rev1.0）、HM1162 VDD 4.79V 接受、R12 开路峰值 5.5V 实测、防护件采购与 3D/装配等作为样机/采购残余项。
