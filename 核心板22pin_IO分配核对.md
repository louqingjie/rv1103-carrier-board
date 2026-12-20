# 核心板 22-pin 排针 IO 分配核对（修复后更新）

> **集成状态（2026-12-21）**：本轮电气修复已提交到本仓库；原理图/网表/ERC/BOM/PDF/PNG 已同步。文中“工作副本/fix2/待复制/未提交/真实项目仍为基线”等表述为编制过程记录，当前以仓库文件为准。**30×50 与 327 件冲突待用户决策，PCB 布局未开始**；证据见 `修复分析/04b_pcb_30x50_final.md`。


- 日期：2026-12-21（修复后更新；原始核对为 2026-12-19）
- 核心板：Luckfox Pico Mini A/B（22-pin 排针，2×11、2.54mm、排距 17.78mm）
- 依据：`飞镖视觉载板_需求单.md`（含附录 F）、`原理图说明.md`、修复后工作副本 `原理图/飞镖视觉载板/`（327 位号 / 139 网络 / 73 TP；BOM 93 数据行 / Qty 328；ERC 0/0）
- 说明：官方图只列复用能力；本页把**本载板的实际分工**写在每脚旁边。标注图为官方图裁切后加注，不是原厂另版 pinout。
- **22-pin 映射本身未改**；本轮更新的是 UART2 共享/J8、ADC/D4、IMU 防护、J9 触发、J4–J7 pinout 与测试点说明。BAT/J8/J9 3D、BAT 档 USB 物理互锁、U17 ESD、cutoff EOL 等仍未关闭，见 `原理图说明.md` §10、`修复与验证报告.md`。

## 1. 标注图

![Pico Mini 22pin 本载板 IO 分配](开工资料/01_Luckfox_Pico_Mini/核心板22pin_IO分配_标注.png)

## 2. 官方原图（对照）

![Pico Mini 官方引脚图](开工资料/01_Luckfox_Pico_Mini/Luckfox_Pico_Mini_Pinout.webp)

## 3. 逐脚清单

| 脚 | 官方主要/复用功能 | 本载板分工 | 方向（相对核心板） | 备注 |
|---|---|---|---|---|
| 1 | VBUS / VSYS | **5V_CORE** | 电源输入/输出 | 与 USB-C VBUS 同网；BAT 档由载板 5V 供电，USB 档由 USB 供电；禁止两路同时 |
| 2 | GND | GND | — | 电源地 |
| 3 | 3V3(OUT) | **3V3_CORE → 3V3_IMU** | 输出 | 经 C50/C51 + FB1（BLM18PG600SN1D）给 BMI088/ADXL375/U12/上拉/ESD；不供 5V，不反灌；3V3_IMU 预算 15mA；核心板 3V3 余量/容性待确认 |
| 4 | UART2_TX_M1 / GPIO1_B2 | **调试 TX（UART2_TX）** | 输出 | 与固件调试共用；J8 Pin2=TXD 经 R106 33Ω 分接；TP79 保留在 SoC 侧；不接其他外设 |
| 5 | UART2_RX_M1 / GPIO1_B3 | **调试 RX（UART2_RX）** | 输入 | 与固件调试共用；J8 Pin1=RXD 经 R107 33Ω 分接；TP80 保留在 SoC 侧；不接其他外设 |
| 6 | SPI0_CS0_M0 / GPIO1_C0 | **BMI088 CS1（加速度）** | 输出 | **唯一的硬件 SPI0 CS**；R59=4.7k 上拉到 3V3_IMU；U13 ESD |
| 7 | SPI0_CLK_M0 / GPIO1_C1 | **IMU 共享 SCLK（SoC 侧）** | 输出 | 经 R110 33Ω 到 SPI_SCLK_IMU（BMI088+ADXL375）；mode 3、≤5MHz；TP70；U13 ESD |
| 8 | SPI0_MOSI_M0 / GPIO1_C2 | **IMU 共享 MOSI（SoC 侧）** | 输出 | 经 R111 33Ω 到 SPI_MOSI_IMU；U12 OR 门 A；TP71；U13 ESD |
| 9 | SPI0_MISO_M0 / GPIO1_C3 | **IMU 共享 MISO（SoC 侧）** | 输入 | 经 R112 33Ω 从 SPI_MISO_IMU 到 SoC；TP72；U13 ESD |
| 10 | UART4_RX_M1 / GPIO1_C4 | **BMI088 CS2（陀螺）** | 输出 | **GPIO 软件 CS**；需禁用/不使用 UART4；R60=4.7k 上拉；U14 ESD |
| 11 | UART4_TX_M1 / GPIO1_C5 | **ADXL375 CS** | 输出 | **GPIO 软件 CS**；需禁用/不使用 UART4；R61=4.7k 上拉；U12.B 输入；U14 ESD |
| 12 | UART3_TX_M1 / GPIO1_D0 | **BMI088 INT_A** | 输入 | GPIO 中断；需禁用/不使用 UART3；U14 ESD |
| 13 | UART3_RX_M1 / GPIO1_D1 | **BMI088 INT_B** | 输入 | GPIO 中断；需禁用/不使用 UART3；U14 ESD |
| 14 | PWM0_M1 / I2C3_SDA_M1 / GPIO1_D2 | **PWM S1** | 输出 | 需设备树启用；不使用 I2C3；R62 10k 下拉；U6 输入 |
| 15 | I2C3_SCL_M1 / SPI0_CS1_M0 / PWM11_IR_M2 / GPIO1_D3 | **ADXL375 INT1** | 输入 | GPIO 中断；**SPI0_CS1_M0 未使用**；U15 ESD |
| 16 | PWM10_M1 / UART4_RTS_M1 / GPIO1_C6 | **PWM S2** | 输出 | 默认 PWM；不使用 UART4；R65 10k 下拉 |
| 17 | PWM11_IR_M1 / UART4_CTS_M1 / GPIO1_C7 | **PWM S3** | 输出 | 默认 PWM；不使用 UART4；R68 10k 下拉 |
| 18 | PWM1_M0 / GPIO0_A4 | **PWM S4** | 输出 | 需设备树启用；R71 10k 下拉 |
| 19 | SARADC_IN0 / GPIO4_C0 | **BAT_SW 遥测** | 输入 | 6:1（100k/20k）+1k/100nF；Q1 高边开关后；仅 BAT 档；不参与保护；D4 可选、默认 DNP；R45 开路时无钳位，ADC 绝对最大待确认 |
| 20 | SARADC_IN1 / GPIO4_C1 | **NC** | — | 不用；不得接 3.3V/5V |
| 21 | GND | GND | — | 电源地 |
| 22 | 1V8(OUT) | **NC** | — | 1.8V 输出；本载板不用，不作 3.3V 供电 |

## 4. 核对结论（修复后）

- **4–18 共 15 个 3.3V GPIO 全部用满**：2 路调试 UART、6 路 SPI/CS、3 路中断、4 路 PWM。没有 I2C、CAN 或备用 UART；pin19 只占 ADC，不占 GPIO。
- **UART2 共享**：J1.4/5 仍为 UART2，与固件调试/调参共用；**J8 只是电气分接，不新增 UART 控制器**；默认 115200 8N1、无流控，3.3V TTL；软件可改。J8 分接点经 R106/R107 33Ω；TP79/TP80 在 SoC 侧。
- **SPI 只有 pin6 是硬件 CS0**；BMI088 CS2（pin10）和 ADXL375 CS（pin11）是 GPIO 软件 CS，Linux 侧需用 `cs-gpios`/GPIO 控制；pin15 的 `SPI0_CS1_M0` 没有使用。SPI 网络已拆分为 SoC 侧 `SPI_SCLK/MOSI/MISO` 与 IMU 侧 `SPI_SCLK_IMU/MOSI_IMU/MISO_IMU`，R110–R112=33Ω；U12 生成 `ADXL_SDI = SPI_MOSI_IMU OR ADXL_CS`，U9.13 不再直挂 MOSI；U13–U15 提供 ESD。
- pin10/11 原为 UART4_RX/TX，pin12/13 原为 UART3_TX/RX，pin15 原为 I2C3_SCL；这些复用均须禁用，避免驱动/调试占用。
- pin14（S1）和 pin18（S4）不是默认 PWM，需设备树/pinctrl；pin16/17（S2/S3）为默认 PWM。控制器：S1=PWM0_M1、S2=PWM10_M1、S3=PWM11_IR_M1、S4=PWM1_M0。
- pin19 仅作 **BAT_SW 电池电压遥测**（Q1=FDS4435BZ 后 6:1 分压）；pin20 ADC、pin22 1V8 均 **NC**；D4 默认 DNP；ADC 不参与 cutoff/4LED。
- pin1 VBUS 与 USB-C VBUS 同网、无隔离：BAT 档由载板 5V_CORE 供电，USB 档由 USB 供电；两路不得同时供电。**BAT 档 USB 物理互锁（结构/3D）当前未做，未完成不得签核/量产**（PWR-02/03）。
- J1 为两排 1×11 2.54mm 排母，**PPTC111LFBN-RC ×2（1 个位号 Qty=2）**，17.78mm 排距；原 PPTC101（1×10）不适用；核心板/排母高度、microSD 取放、BOOT 可压待 3D/实物。
- 3V3_IMU 由 pin3 3V3_CORE 经 FB1 供给；典型约 6.0mA、最坏约 8.7mA、按 15mA 预算；3V3_IMU 侧约 21.5µF、含 3V3_CORE 侧约 31.6µF；核心板 3V3 OUT 余量/EA3036C 容性/软启动待确认；详见 `3V3_IMU电源核算.md`。

## 5. UART2 共享与 J8 线序（Molex PicoBlade 53261-0471）

- **J8 连接器**：Molex PicoBlade **53261-0471**（4P、1.25mm、卧式 SMT、带摩擦锁扣、1A/125V、插合高度约 3.4mm）。补充单原写 XH1.25；实选 Molex 与 XH1.25/原装 1.25T-7-4AW 同为 1.25mm 4P，但锁扣/防呆未必兼容，**与 XH1.25/原装线束的兼容性待首件实插确认**；不得写成已用 XH1.25。若必须沿用原装线，改选 1.25T-7-4AW 并重核封装/1 脚。
- **J8 线序**：**Pin1=RXD→J1.5（UART2_RX）经 R107 33Ω；Pin2=TXD→J1.4（UART2_TX）经 R106 33Ω；Pin3=GND；Pin4=5V_OUT**。J1 的 4=TX、5=RX 与 J8 的 Pin1=RXD/Pin2=TXD 相反，必须交叉，不能直连。TP79=UART2_TX、TP80=UART2_RX 在 SoC 侧。
- **信号/防护**：3.3V TTL；R108/R109=4.7k 上拉到 3V3_CORE（不是 3V3_IMU）；D5/D6=PESD5V0F1BL（5V，0.4pF）在连接器侧；47pF 不贴；不新增 UART；TX/RX 不得接 5V/RS-232。若载板断电而外部 USB-UART 仍带电，TX 可经 33Ω 向 SoC RX 反灌，调试时应先给载板上电或使用断电不输出高电平的适配器。
- **Pin4 5V**：5V_CORE→F1 1206L025YR（0.25A hold/0.5A trip/16V）→U17 LM66100（VIN=1、GND=2、CE=3=VOUT、VOUT=6、NC=4、ST=5；CE=VOUT 反灌阻断；ST/NC 悬空）→UART_5V→J8.4；C69=100nF 在 UART_5V_IN；C70=1µF/C71=100nF 在 UART_5V；D8=PESD5V0S1BL。输出是跟随 5V_CORE 的限流 5V（0.25A 时约 4.84V@5.0V/4.59V@4.75V；60°C PTC 降额约 0.15–0.2A），不是独立稳压；丝印“5V OUT ≤0.25A（20°C），高温降额；不可反灌/仅输出”；0.25A 计入 5V_CORE/5V/3A 输入预算。
- **未关闭**：J8 与 XH1.25/原装线兼容性/首件；J8 插头 3.4mm 高度/线缆弯折/板边出线/3D 夹紧；U17 ESD 残余（D8 Vcl≈14V@12A vs LM66100 6V 绝对最大；F1 在 VIN 侧）待样机 IEC 61000-4-2；PTC 短路配合/高温降额/反灌/0.25A 压降待样机。

## 6. 触发 5V（J9）与舵机接口（J4–J7）

- **J9**：HX25418-3A（3P、2.54mm、板端公针、直插、带锁扣/耳、3A/250V、约 11.8mm 高）；**Pin1=a=GND、Pin2=b=5V_CORE、Pin3=c=NC**（触发装置 UART 悬空，甲方已确认可接受）；C65=10µF/16V 0805、C66=100nF 本地 5V_CORE–GND。触发装置按 2.4W/0.48A、约 5s、可重触发；5V_CORE 电路不变、不新增开关/稳压器；layout 按峰值提升 5V_CORE 走线/铜箔/过孔/热余量；USB 档也带电、OFF 档断电；3D/线束/首件（公母、锁扣、Pin1、11.8mm 高度）待做。
- **J4–J7**：PZ254V-11-03P（2.54mm、3A、3P）；**Pin1=PWM、Pin2=V_SERVO、Pin3=GND**；J4=S1、J5=S2、J6=S3、J7=S4。R63/R66/R69/R72=270Ω 1206、R62/R65/R68/R71=10k、R64/R67/R70/R73=100k；U16 TPD4E1B06 在连接器侧；C72–C75=100nF 每路；U6 由 EN_SV 门控。270Ω 依赖舵机高阻输入；首件测 J4–J7 pin1 高/低电平；Q2 4V 档 VGS 余量（I-4）待样机。
- **TP**：TP84–87=PWM_S1–S4（U6 输入）；TP88–91=PWM_CONN1–4（连接器侧，270Ω 后）。电流型/舵机大电流不用 TP。

## 7. 测试点摘要（73 个完整映射见 `原理图说明.md` §7）

- TP68=3V3_CORE（FB1 前）、TP69=3V3_IMU（FB1 后）；TP70/71/72=SPI_SCLK/MOSI/MISO（SoC 侧）；TP73/74/75=BMI_CS1/BMI_CS2/ADXL_CS；TP76/77/78=BMI_INT_A/BMI_INT_B/ADXL_INT1；TP79/80=UART2_TX/UART2_RX（SoC 侧）。
- TP1=B+、TP18=GND/B−、TP27=BM；TP31=5V_IND；TP56=TRIP；TP57=ARM_SET_N（高阻，≥100MΩ/低容探头）；TP65=CUT_RC（高阻，1MΩ 探头可能不翻转）；TP88–91=J4–J7 PWM 连接器侧。
- 当前 73 个 TP；TP95–98 为甲方 2026-12-20 有意删除；TP36/37/38/41 描述已按实际反并联节点修正（TP36=U7.2/LED1.A/LED2.K；TP37=U7.3/LED3.A/LED4.K；TP38=U7.5/R40 U7 侧；TP41=LED 公共节点 R40.1/LED1.K/LED2.A/LED3.K/LED4.A）。
- 无专用 IMU GND TP、U6_OE/EN_SV/OVP_5V 节点 TP；以探针/夹具测试，若新增需甲方同意（本轮未加）。

## 8. 相关更新与未关闭项

- 电源/安全：B-1 最终修正 R93=4.7kΩ、C81=1µF（R5/R6 100kΩ），正常 BAT AO_GATE≈0.52–0.69V、Q1 VGS≈−5.88…−7.71V、Q29 VGS 低于 1.0V min Vth（可保证关断）/R97 不放电、Q15 基极约 52–70µA；软启动 τ≈4.3ms、峰值约 2.5–3.2A、B+ 跌落约 0.4–0.5V；Q1 通道关断约 32–67ms、负载完全关断约 0.15–0.18s（均待样机/复仿/评审）。EOL 拟用板端 6.20V 跳闸（源精度/线损<64mV）、6.80V 保持/复位、释放 6.85–6.90V（板端）、AO_GATE<0.8V（或 Q29 VGS<1.0V）、R97 电流≈0、t_TRIP 只按 TP65/TP56、3.0s 负载检查；cutoff 单点风险接受/EOL/FI 未执行/未签核；OVP_5V fail-dangerous 单点（I-1）、R12 开路峰值 5.45–5.51V（I-2）、Q2 4V 档 VGS（I-4）见需求单附录 F；BOM 93 数据行/327 位号/Qty 328。
- 未关闭：30×50 与 327 件待 Lead 决策（未放宽）；BAT 档 USB 物理互锁未做；D-13 20 区重排未完成；U17 ESD 待样机；3V3_IMU 核心板余量/容性待确认；J8/J9/PAD/3D/线束/首件待办；LCSC 36 行/67 位号待核；U1 MP2672A 数据手册待补。
- 本文件未执行任何测试；未修改真实项目/工作副本；仅生成 `_工作区/docs/` 下的 Markdown 草稿；未 commit。
