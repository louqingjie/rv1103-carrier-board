# 复审报告：接口、IMU、PWM 与相关 BOM 属性（review2_interface）

- 复审日期：2026-12-21（CST）
- 复审对象（修复后工作副本，非真实项目）：
  `/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板/`
- 版本锚点（本次复审实际读取）：
  - `飞镖视觉载板.kicad_sch` sha256 `ac73e950d103190bc09bc26798ee81de6025bce2c40df3d825f11cfceece8c56`（mtime 2026-12-21 03:12:45）
  - `飞镖视觉载板.net` sha256 `16110b8b4bb06ca44c3153da82faf1b76ee03fcf41740302b7268cb64de1e51d`（mtime 2026-12-21 03:12:52）
  - `DartVision.kicad_sym`、`DartVision.pretty/` 与 `.kicad_sch` 内嵌符号均已按当前文件核对。
- 参考（只读）：`00_master_plan.md`、`03_interface_bom.md`、`飞镖视觉载板_需求单.md`、`飞镖视觉载板_补充需求单.md`、`开工资料/`（BMI088、ADXL375、RV1103、Luckfox Pico Mini 资料）及公开数据手册。
- 复审方式：只读解析 KiCad 10 网表/原理图；在 `/tmp` 副本中用 `kicad-cli 10.0.9` 独立重跑 ERC、重导网表与 BOM；按位号逐项核对 MPN、封装、DNP、NC、网络节点；与基线 `703700a` 的 `baseline.net`（289 位号/124 网）对比。
- 声明：未修改任何项目/工作副本文件，未提交；仅本报告为输出。共享任务板上的 `sch-review-2` 不存在，本次按 Lead 消息中的范围执行。

---

## 1. 结论

**无阻断项。**

修复后工作副本的接口、IMU、PWM 功能连接和引脚编号总体通过独立核对：

- 独立 ERC：0 Errors / 0 Warnings（忽略项与项目设置一致：单次全局标签、四线交汇、SPICE、封装过滤）。
- 当前网表：327 个位号、139 个网络；基线 289 位号、124 个网络。范围内新增/删除与计划一致；无单节点新网、无重复引脚跨网、无范围相关旧网络（J2/J3、旧 UART/SPI/PWM 网名）残留。
- 数据手册核对：LM66100、TPD4E1B06、SN74LVC1G32、PESD5V0F1BL/S1BL、BMI088、ADXL375、PPTC111LFBN-RC、Molex 53261-0471、HX25418-3A、1206L025YR、XAL4030-332ME、2N7002LT1G、BSS138LT1G、MMSZ4678T1G、Samsung CL* 等引脚/规格与原理图一致。
- 基线行为保持：J1.4/5 的 UART2、SPI0 的 SCLK/MOSI/MISO 与三个 CS/中断、四路 PWM 与 J4–J7 线序、B−=GND 等均未被改坏；新增 33Ω/ESD/上拉/OR 门均未改变既有 SoC 侧网络的连通关系（详见 §4）。

**发现汇总：**

| 严重度 | 数量 | 条目 |
|---|---:|---|
| 阻断 | 0 | — |
| 重要 | 2 | I-1 U17 5V 口 ESD 钳位与 LM66100 绝对最大不匹配；I-2 TP36/TP37/TP41 的 BOM Description 仍与 LED 网络不符 |
| 建议 | 3 | S-1 J1 Qty=2 语义；S-2 L2/L3 订购包装后缀；S-3 U17.4/5 NC 与 03 报告不一致 |
| 已接受残余 | 若干 | J8/J9 机械互配、5V 输出容差/PTC、信号反灌、3V3_IMU 余量、5V_CORE 预算、PWM 舵机输入、BOM/文档/图面/真实项目同步等 |

> I-1 是连接器侧 ESD 鲁棒性/验证缺口，不是网表连接错误；I-2 是 BOM/测试点文本事实错误，不影响电气。两项均建议在 BOM 同步/样机 ESD 测试前关闭。若将“必须完成 ESD 实测”视为签核条件，I-1 应在投板后立即作为首测项。

---

## 2. 严重度发现

### 2.1 阻断（无）

未发现会阻止原理图冻结或导致接口/IMU/PWM 功能失效的阻断缺陷：

- 所有范围内连接器的引脚号与线序正确（J1/J8/J9/J4–J7/PAD）。
- 所有新网络的连接关系与计划一致，无漏接、无短路、无悬空输入。
- 数据手册引脚号（尤其 U12/U13–U17/J9/J8/PAD）与封装焊盘号一致。
- ERC 0/0；网表 327/139，与重导结果一致。

### 2.2 重要

#### I-1（重要）U17 5V 输出口的 ESD 钳位高于 LM66100 的绝对最大 6V，且 F1 在 VIN 侧不能限制连接器侧 ESD

**证据（网络）**

- `UART_5V`：`J8.4`、`U17.6 (VOUT)`、`U17.3 (CE)`、`D8.1`、`C70.1`、`C71.1`。
- `UART_5V_IN`：`F1.2`、`U17.1 (VIN)`、`C69.1`（另有不可见于网表的 PWR_FLAG）。
- `5V_CORE`：`F1.1`。
- 因此功率链为 `5V_CORE → F1 → UART_5V_IN → U17 → UART_5V → J8.4`；**F1 在 U17 的 VIN 侧，不在 J8.4 与 U17 的 VOUT/CE 之间**。

**证据（数据手册）**

- TI `LM66100`（DCK，SC70-6）数据手册：
  - 引脚：1=VIN，2=GND，3=CE（低有效；可接 VOUT 做反向阻断），4=N/C，5=ST（低有效开漏输出），6=VOUT。
  - 绝对最大：VIN −6…6 V；**VOUT −0.3…6 V；VCE −0.3…6 V；VST −0.3…6 V**；最大连续开关电流 1.5 A。
  - ESD 额定仅 HBM ±2000 V、CDM ±500 V，并非 IEC 61000-4-2 系统级额定。
  - 当前 `U17.3/6` 确实接 `UART_5V`，`U17.2` 接 GND；**CE=VOUT 的反向阻断接法符合数据手册**。
- Nexperia `PESD5V0S1BL,315`（D8）：5 V 双向 ESD/TVS，SOD-882，130 W，Vcl 约 **14 V @ Ipp=12 A（8/20 µs）**。
- 03 报告 §5.3 对 IMU ESD 的验证口径为“ESD 枪（接触 ±8 kV/±12 kV）或至少替代性测试”；若对 J8.4 采用同等系统级 ESD 口径，D8 钳位后的残压会明显高于 U17 的 6 V 绝对最大；U17 是 `UART_5V` 上唯一的主动器件，且没有串联限流器件。

**判断与影响**

- 外部 ESD 从 J8.4 进入时，D8 是 `UART_5V` 上唯一的专用对地 TVS 泄放器件（C70/C71 仅提供有限高频旁路）；F1 位于 VIN 侧，无法限制流入 U17.6/U17.3 的电流。U17 的 VOUT/CE 可能承受高于 6 V 的瞬态。LM66100 的 HBM ±2 kV 不能视为系统级 ESD 保证。
- 这是“方案/验证缺口”，不是原理图连线错误；若 ESD 测试等级仅按 HBM/替代性低等级验证，或通过实测证明 U17 残压可接受并书面接受，可作为残余关闭。

**建议**

1. 将 J8.4 的 IEC 61000-4-2 接触 ±4 kV/±8 kV（或项目适用等级）测试列为样机首测项；同时监测 U17.6/U17.3 波形。
2. 若实测超标：在 J8.4 与 U17 之间增加串联阻抗（需评估 5V 压降）、选用更低钳位/更高功率 TVS、或改用耐压/ESD 等级更高的理想二极管方案；仅在评估后接受。
3. 在原理图说明/BOM 中记录 D8 的 Vcl 与 U17 6 V 绝对最大的关系及验收方式，避免只写“已加 ESD”。

#### I-2（重要）TP36/TP37/TP41 的 Description 仍与 LED 实际网络不符（03 报告 B-11 未闭合）

**证据（网络与引脚）**

| 位号 | 实际网络节点 | 当前 Description | 正确含义（按 03 B-11） |
|---|---|---|---|
| TP36 | `Net-(LED1-A)`：U7.2、LED1.2(A)、LED2.1(K)、TP36.1 | `Test point LED1/2 anode (U7.2)` | U7.2（LED1.A / LED2.K） |
| TP37 | `Net-(LED3-A)`：U7.3、LED3.2(A)、LED4.1(K)、TP37.1 | `Test point LED3/4 anode (U7.3)` | U7.3（LED3.A / LED4.K） |
| TP38 | `Net-(U7-LED3)`：U7.5、R40.2、TP38.1 | `Test point LED3 drive (U7.5 side of R40)` | 与网络一致（保留） |
| TP41 | `Net-(LED1-K)`：R40.1、LED1.1(K)、LED2.2(A)、LED3.1(K)、LED4.2(A)、TP41.1 | `Test point LED common cathode node (R40.1)` | LED 公共节点（LED1.K / LED2.A / LED3.K / LED4.A），R40.1 |

- LED 符号的 pin1=K、pin2=A（由网络名与网表引脚一致）：TP36 节点包含 LED2 的**阴极**，TP37 节点包含 LED4 的**阴极**，TP41 节点包含 LED2/LED4 的**阳极**；当前把 TP36/37 写成“LED1/2、LED3/4 anode”、把 TP41 写成“common cathode”均不准确。
- 这是原理图 Description / BOM 属性的事实错误；网表、TP 连接和电气功能不受影响。

**建议**

- 将 TP36/TP37/TP41 的 Description 改为上表“正确含义”；TP38 保持。BOM 同步时逐项核对（当前 BOM.csv 仍为旧描述，范围外）。

### 2.3 建议

#### S-1（建议，BOM 同步必做）J1 的 Qty=2 语义

- **已验证**：J1 的 MPN 已改为 `PPTC111LFBN-RC`，与 Sullins 1×11、2.54 mm、3 A、8.51 mm 高度规格一致；J1 是 22 pin 符号（两排 1×11），Description 明确写 “2x 1x11 … (two rows, 17.78mm row spacing)”，当前值/封装/厂牌正确。
- **风险**：我用 `kicad-cli sch export bom` 重导（327 行）时，KiCad 按 1 个位号聚合，**J1 的 Qty=1**；而现有 `飞镖视觉载板_BOM.csv` 第 20 行（旧 MPN `PPTC101LFBN-RC`）的 Qty=2 才是正确的物理件数。BOM 尚未同步（范围外）。
- **建议**：BOM 同步时务必保留 J1 的 Qty=2（并在 Description 或专用字段加 “Qty=2 (2 pcs)” 以免生成器/采购只下 1 条 1×11）；验收脚本对 J1 做“Qty=2 例外”检查。

#### S-2（建议，采购/BOM）L2/L3 的 Coilcraft 订购码宜补包装后缀

- L2/L3 现为 `XAL4030-332ME`、3.3 µH、DCR 28.6 mΩ max、Isat 5.9 A、Irms 5.0 A @20 °C / 6.6 A @40 °C、约 4.3×4.3×3.1 mm；与 Coilcraft XAL40xx 数据一致，替换原无效 `XAL4020-332ME` 正确。
- Coilcraft 数据表把 `XAL4030-332ME` 作为基本表项（表项写作 `XAL4030-332ME_`，下划线为后缀占位），并注明“When ordering, please specify termination and packaging codes”，可订购码示例为 `XAL4030-332MEC`（7 英寸卷带）或 `MEB`（不足整卷）。建议 BOM/采购写带包装后缀的完整订购码，避免询价/收货歧义。

#### S-3（建议，一致性）U17.4 / U17.5 标 NC 与 03 报告的 ST→GND、NC→GND 不一致

- 当前：`U17.4` = no_connect，`U17.5 (ST)` = no_connect；Description 写 “ST=NC (unused; left open), NC=NC”。03 报告 §2.3/§4.3 写 U17.4=NC→GND、U17.5=ST→GND。
- 数据手册：pin4 N/C 可接 GND 或悬空；pin5 ST 是低有效**开漏输出**，“Connect to GND if not required”。当前 NC 不会造成输入悬空或功能错误（ST 为输出，使能时 Hi-Z）；但与报告/BOM 描述不一致。
- 建议二选一并统一：按数据手册将 ST 接地，或保留 NC 并在 03 报告/BOM Description/说明中明确“ST 悬空接受”。不影响当前电气功能。

### 2.4 已接受残余（范围内设计/项目已接受或需样机/后续阶段关闭）

以下不作为本轮原理图缺陷；均为项目计划中已记录或必须由样机/3D/文档/采购关闭的事项：

1. **J8 机械互配**：Molex 53261-0471 是 1.25 mm 4P PicoBlade，线与 C 型板原装 `1.25T-7-4AW` 同间距但不同系列，锁扣/防呆未必兼容。要求如必须沿用 C 型原装线，应首件实插或重做线束；当前按 03 §2.1 选 Molex 并保留首件确认。3D 插拔/高度另验。
2. **J9 机械互配**：HX25418-3A 为 3P 2.54 mm 立式公针带锁扣（11.8 mm 高）；触发装置排线的公母、Pin1=a 方向、锁扣方向及 3D 高度需首件/结构核对。Pin1=a=GND、Pin2=b=+5V、Pin3=c=NC 的网络已正确。
3. **5V 输出不是独立稳压**：Pin4 跟随 5V_CORE，经 F1（0.25 A hold，约 0.55 Ω min）和 U17（约 79 mΩ）后，0.25 A 时约 4.84 V（5.0 V 输入）/4.59 V（4.75 V 输入）；PTC 在 60 °C 会降额到约 0.15–0.2 A。调试器/外设需接受约 4.6–5.1 V，且应在说明/丝印标明“5V OUT ≤0.25 A（20 °C），高温降额；不可反灌”。短路时 PTC 0.5 A trip 与 U17 1.5 A 额的配合、PTC 动作时间需样机短路验证。
4. **UART 信号反灌**：若外部 USB-UART 在载板断电时仍带电，其 TX 可经 R107 33 Ω 向 SoC RX 反灌，并经 R108 4.7 kΩ 向 3V3_CORE 微弱反灌（约 0.7 mA/路）；本接口无电气隔离。03 §2.4 已将此列为使用限制，说明/丝印应写“先给载板上电再插线，或使用断电不输出高电平的适配器”。
5. **3V3_IMU 余量/文档**：本报告独立按当前值核算——BMI088 加速度计 0.15 mA + 陀螺 5 mA、ADXL375 0.145 mA、R59–R61 上拉最坏 2.1 mA（三路同时低）、U12 <10 µA、ESD 漏电 nA 级，合计约 **6.0 mA 典型**；若按 03 报告采用的陀螺 6 mA、加速度 0.3 mA、ADXL 0.25 mA、三路 CS 低 2.1 mA 的最坏口径，约 **8.7 mA**；按 15 mA 预算。相对核心板官方原理图 3V3 标注 “max:0.4A Ip” 约 3.8%。但核心板自身 3V3 负载未知；3V3_IMU 侧电容约 21.5 µF（含 3V3_CORE 侧 C50/C51 共约 31.6 µF），核心板 3V3 稳压器的容性负载上限/软启动未确认。工作副本中未见 3V3_IMU 核算文件（说明/需求单未同步，范围外）；需补文档并实测纹波/上电。
6. **5V_CORE USB 预算**：触发 J9 0.48 A + UART Pin4 最大 0.25 A，叠加核心板/充电器；USB 5V/3A 适配器可能不足，需实测/适配器规格关闭（03 §2.2/§3.2）。不影响接口拓扑。
7. **PWM 270 Ω 条件**：R63/66/69/72=270 Ω 1206 依赖舵机输入为高阻；若舵机为光耦/低阻输入，高电平压降可能不足。按 03 §6.1 需首件测 J4–J7 pin1 高/低电平；当前 6 V 短路 22.2 mA < U6 ±25 mA、0.133 W < 0.25 W 计算成立。
8. **J4–J7 无机械防反**：裸 2.54 mm 排针；Pin1=PWM/Pin2=V_SERVO/Pin3=GND 已固定并由丝印区分，但反插风险由装配/丝印/首件控制（项目已接受残余）。
9. **BMI088 初始化**：加速度计上电默认 I2C，需 CSB1 上升沿才切 SPI；固件需执行占位 SPI 读（03 §5.1/§5.2 已述）。原理图 R59 4.7 kΩ 仅保证 CS 高，不替代固件时序。
10. **MISO 空闲电平**：SPI_MISO 无弱上下拉；U8.10/15 与 U9.12 在 CS 高时高阻，依赖从机三态。03 §5.3 已记录可选 100 kΩ 下拉未加；如需可在样机确认。
11. **D4 DNP 的 ADC 故障保护**：D4 已 DNP + MMSZ4678T1G；R45 开路时 ADC 节点可被 101 kΩ 上拉，需确认核心板 J1.19 绝对最大/ESD 结构（03 §4.2 已列）。属 ADC 区残余，本轮仅核对 D4 标志/属性正确。
12. **BOM.csv/说明书/需求单未同步**；20 区图面整理未完成；30×50 面积与可选新 TP 未做；真实项目未改（仍为基线）。均范围外，不作为本轮缺陷。
13. **J8 的 MP 固定焊盘**：KiCad 封装含 2 个 MP 焊盘，原理图仅 4 个电气引脚；MP 焊盘在布局时建议接 GND/固定铜皮以增强机械强度（非电气必需，布局阶段处理）。

---

## 3. 关键证据

### 3.1 连接器线序与引脚

| 连接器 | 引脚→网络 | 独立核对结论 |
|---|---|---|
| J1（Pico Mini 22P，2×1×11） | 1=5V_CORE，2=GND，3=3V3_CORE，4=UART2_TX，5=UART2_RX，6=BMI_CS1，7=SPI_SCLK，8=SPI_MOSI，9=SPI_MISO，10=BMI_CS2，11=ADXL_CS，12=BMI_INT_A，13=BMI_INT_B，14=PWM_S1，15=ADXL_INT1，16=PWM_S2，17=PWM_S3，18=PWM_S4，19=ADC_BAT，20=NC，21=GND，22=1V8(NC) | 与官方 Pico Mini 22-pin 图及《核心板22pin_IO分配核对》一致；封装焊盘 1–11 左排上→下、12–22 右排下→上（1/22 同端），与官方图一致 |
| J8（Molex 53261-0471，4P 1.25 mm） | 1=UART2_RX_PORT→R107→J1.5；2=UART2_TX_PORT→R106→J1.4；3=GND；4=UART_5V | 满足补充单 Pin1=RXD→J1.5、Pin2=TXD→J1.4、Pin3=GND、Pin4=5V；Pin1/2 交叉正确，未直连；TP79/80 留在 SoC 侧 |
| J9（HX25418-3A，3P 2.54 mm） | 1=GND（a）；2=5V_CORE（b）；3=NC（c，no_connect） | 与补充单 a=GND、b=+5V、c=UART NC 一致；C65/C66 在 5V_CORE–GND |
| J4–J7（PZ254V-11-03P，3P） | 1=PWM_CONN1…4；2=V_SERVO；3=GND | Pin1=PWM、Pin2=+V、Pin3=GND；四路分别对应 S1–S4 |
| PAD1/PAD2 | 1、2 均接 B+ / GND（B−=GND） | 双焊盘、双网络正确；无独立 B− 网 |
| PAD3 | 1=BM | BM 仅 PAD3.1/R28.1/TP27.1，≤50 mA |

> 官方引脚图（`开工资料/01_Luckfox_Pico_Mini/核心板22pin_IO分配_标注.png`）确认：左排 1→11、右排 12→22（12 在右下，22 在右上），J1.4/5 在左排为 UART2_TX/RX。与封装焊盘坐标一致。

### 3.2 UART/5V 防护网络

| 网络 | 节点（网表） | 核对 |
|---|---|---|
| UART2_TX | J1.4、TP79.1、R106.1 | SoC 侧保留 |
| UART2_RX | J1.5、TP80.1、R107.1 | SoC 侧保留 |
| UART2_TX_PORT | R106.2、J8.2、D5.1、R109.1 | 33 Ω 后 TxD；D5 连接器侧；R109 4.7 k 到 3V3_CORE |
| UART2_RX_PORT | R107.2、J8.1、D6.1、R108.1 | 33 Ω 后 RxD；D6 连接器侧；R108 4.7 k 到 3V3_CORE |
| UART_5V_IN | F1.2、C69.1、U17.1；PWR_FLAG（不可见网表） | 5V_CORE→F1→U17 VIN；C69 输入旁路 |
| UART_5V | U17.6、U17.3、C70.1、C71.1、D8.1、J8.4 | U17 VOUT、CE=VOUT（反向阻断）；D8/C70/C71 输出侧 |
| GND | J8.3、D5.2、D6.2、D8.2、C69.2、C70.2、C71.2、U17.2 等 | 完整 |

- `U17` 数据手册引脚（DCK）：1 VIN、2 GND、3 CE、4 N/C、5 ST、6 VOUT；当前连接与引脚号一致（详见 I-1）。
- `TPD4E1B06`（DCK）数据手册引脚：1 IO1、2 IO2、3 GND、4 IO3、5 IO4、6 NC；当前 U13–U16 均按此接线。U15 未用 IO2/3/4 接地，pin6 全部 no_connect。
- `PESD5V0F1BL`：5 V 双向、0.4 pF、SOD-882；`PESD5V0S1BL`：5 V 双向、SOD-882（Vcl 约 14 V）；D5/D6/D8 的 1/2 脚分别接信号/5V 与 GND，方向对双向器件不敏感。
- J8.1/2 仅 3.3 V TTL：上拉 R108/R109 接 3V3_CORE（不是 3V3_IMU、不是 5 V），无 5 V 电平转换/RS-232 器件；Pin4 才是 5 V 电源。UART2 仅作调试/调参分接，未新增 UART 控制器，J1.4/5 的原固件调试串口用途不变。

### 3.3 IMU 网络/引脚

| 网络/器件 | 节点与引脚 | 核对 |
|---|---|---|
| SPI_SCLK | J1.7、TP70.1、R110.1、U13.1 | SoC 侧，经 U13 ESD；R110 串阻 |
| SPI_SCLK_IMU | R110.2、U8.8、U9.14 | BMI088 SCK、ADXL375 SCLK |
| SPI_MOSI | J1.8、TP71.1、R111.1、U13.2 | SoC 侧 |
| SPI_MOSI_IMU | R111.2、U8.9、U12.1 | BMI088 SDI、OR 门 A 输入 |
| SPI_MISO | J1.9、TP72.1、R112.2、U13.4 | SoC 侧 |
| SPI_MISO_IMU | R112.1、U8.10、U8.15、U9.12 | BMI088 SDO1/SDO2、ADXL375 SDO |
| ADXL_SDI | U12.4、U9.13 | OR 门 Y→ADXL375 SDI；U9.13 已不再接 SPI_MOSI |
| BMI_CS1 | J1.6、R59.1、TP73.1、U13.5、U8.14 | R59 4.7 k 到 3V3_IMU |
| BMI_CS2 | J1.10、R60.1、TP74.1、U14.1、U8.5 | R60 4.7 k |
| ADXL_CS | J1.11、R61.1、TP75.1、U12.2、U14.2、U9.7 | R61 4.7 k；U12 B 输入 |
| BMI_INT_A | J1.12、TP76.1、U14.4、U8.16 | BMI088 INT1（加速度） |
| BMI_INT_B | J1.13、TP77.1、U14.5、U8.12 | BMI088 INT3（陀螺） |
| ADXL_INT1 | J1.15、TP78.1、U15.1、U9.8 | ADXL375 INT1 |
| U12 | 1=A=SPI_MOSI_IMU，2=B=ADXL_CS，3=GND，4=Y=ADXL_SDI，5=VCC=3V3_IMU | SN74LVC1G32DBVR 引脚 1/2/3/4/5 与数据手册一致；C67 100 nF |
| U8 BMI088 | 1 INT2 NC、2 NC=GND、3 VDD、4 GNDA、5 CSB2、6 GNDIO、7 PS=GND、8 SCK、9 SDI、10 SDO2、11 VDDIO、12 INT3、13 INT4 NC、14 CSB1、15 SDO1、16 INT1 | 与 BMI088 DS Table 14 完全一致；PS=GND 为 SPI；未用 INT2/INT4 DNC |
| U9 ADXL375 | 1 VDDIO、2 GND、3 RESERVED=3V3_IMU、4/5 GND、6 VS、7 CS、8 INT1、9 INT2 NC、10 NC NC、11 RESERVED=GND、12 SDO、13 SDI、14 SCLK | 与 ADXL375 DS Table 5 一致（pin3 可接 VS 或悬空；pin11 可接 GND 或悬空） |
| U13–U15 ESD | U13: 1 SCLK/2 MOSI/4 MISO/5 BMI_CS1；U14: 1 BMI_CS2/2 ADXL_CS/4 BMI_INT_A/5 BMI_INT_B；U15: 1 ADXL_INT1、2/4/5 GND | 与 TPD4E1B06 DCK 正确脚位一致；未用 IO 接地，pin6 NC |
| 3V3_IMU | U8.3/11、U9.1/3/6、U12.5、R59/60/61.2、C52–C57/C67/C68、TP69.1、FB1.2 | 从 J1.3→C50/C51→FB1→3V3_IMU，不从舵机轨取电 |

- **OR 门逻辑**：`ADXL_SDI = SPI_MOSI_IMU OR ADXL_CS`。ADXL375 CS=1（未选中/访问 BMI088）时 SDI 被拉高，避免 SPI 总线流量被 ADXL375 当作 I²C START；CS=0 时 SDI 跟随 MOSI，SPI 正常。U12 为 74LVC1G32（OR），A/B 对称，输入 3.3 V 逻辑；VCC=3V3_IMU、C67 就地去耦。ADXL375 数据手册 Figure 24 正是该推荐接法。
- **BMI088**：PS=GND（SPI）、CSB1/CSB2 独立并各有 4.7 k 上拉、SDO1/SDO2 共 MISO、VDD/VDDIO 均 3V3_IMU、未用 INT DNC；与数据手册一致。
- **ADXL375**：4 线 SPI、CS 独立、SDI 经 OR 门、SCLK ≤5 MHz；pin3/11 RESERVED 处理符合数据手册。
- **上拉计算独立核对**：RV1103 数据手册 Table 3-3 给出 Rpd 16/25/43 kΩ、VIH 2.0 V；4.7 k 上拉在 3.3 V 下最小高电平 3.3×16/(4.7+16)=**2.55 V**，高于 RV1103 VIH 2.0 V，也高于 BMI088/ADXL375 的 0.7×VDDIO≈2.31 V（最小余量 0.24 V）。三路 CS 低时总电流 2.1 mA，属 3V3_IMU 预算。

### 3.4 PWM 网络/引脚

| 网络 | 节点 | 核对 |
|---|---|---|
| PWM_S1…S4 | J1.14/16/17/18、R62/65/68/71.1、TP84–87、U6.2/5/9/12 | 10 k 下拉；U6 输入 |
| PWM_RAW1…4 | U6.3/6/8/11、R63/66/69/72.1 | U6 1Y–4Y 输出 |
| PWM_CONN1…4 | R63/66/69/72.2、R64/67/70/73.1、TP88–91、J4–J7.1、U16.1/2/4/5 | 270 Ω 后、连接器侧；U16 ESD 通道正确 |
| V_SERVO | J4–J7.2、C72–C75.1、C26/C27/C28/C29、D3 等 | C72–C75 每路 100 nF 本地去耦 |
| GND | J4–J7.3、C72–C75.2 等 | 与 pinout 一致 |

- U6（SN74AHCT125，SOIC-14）核验：1/4/10/13=OE 均接 `Net-(Q24-D)`（U6_OE）；2/5/9/12=S1–S4；3/6/8/11=1Y–4Y（PWM_RAW1–4）；14=5V_CORE；7=GND。Q24（BSS138LT1G）由 EN_SV 经 R90 10 k 驱动，R91 1 M 下拉，R92 10 k 上拉 U6_OE；与安全修复计划一致。
- **270 Ω 计算**：5 V/270=18.5 mA；6 V/270=22.2 mA < SN74AHCT125 ±25 mA 绝对最大；电阻 6²/270=0.133 W < 1206 0.25 W；正常舵机高阻输入压降 270 Ω×100 kΩ 分压可忽略。1206 0.25 W 选型正确。
- **J4–J7 引脚**：1=PWM、2=V_SERVO、3=GND，四路一一对应 J4=SERVO1/S1、J5=SERVO2/S2、J6=SERVO3/S3、J7=SERVO4/S4；与需求 SRV-02 的“暂按 PWM/+/GND”一致。

### 3.5 BOM 属性、DNP 与 NC

- **D4**：`lib_id=Device:D_Zener`，Value=`1.8V Zener (DNP)`，MPN=`MMSZ4678T1G`，Manufacturer=`onsemi`，Footprint=`SOD-123`；原理图 `(dnp yes)`；网表 `D4.1(K)=ADC_BAT`、`D4.2(A)=GND`；`kicad-cli` BOM 导出 DNP=“不作装配 (DNP)”。**通过**。
- **Q8–Q14、Q29**：8 个全部 `2N7002LT1G`/onsemi；**Q24**：`BSS138LT1G`/onsemi；封装 SOT-23，pin1=G、2=S、3=D 与 SOT-23 封装一致。**通过**。
- **R40**：330 Ω、1206、`RC1206FR-07330RL`、0.25 W（0.148 W 最坏=59%），替换原 0603。**通过**。
- **R28**：100 Ω、1206、`RC1206FR-7W100RL`、0.5 W；0.17 W 最坏。**通过**。
- **R97**：470 Ω、1206、`RC1206FR-07470RL`、0.25 W；峰值约 0.15 W。**通过**。
- **L2/L3**：3.3 µH、`XAL4030-332ME`、Footprint `Inductor_SMD:L_Coilcraft_XAL4030-XXX`（库中存在）；规格与 Coilcraft 一致（另见 S-2 包装后缀）。**通过（建议补后缀）**。
- **CL\* 电容**：所有以 CL10/CL21/CL31 开头的 MPN 的 Manufacturer 均为 Samsung Electro-Mechanics；无 Murata CL* 残留（唯一 Murata 是 FB1 磁珠 BLM18PG600SN1D，非电容）。**通过**。
- **TP36/37/38/41**：TP38 正确；TP36/TP37/TP41 描述错误（I-2）。**未通过**。
- **J4–J7 Description**：四条均为 “Pin1=PWM, Pin2=V_SERVO, Pin3=GND”，并含 MPN/3A/250V/THT。**通过**。
- **J1**：MPN=`PPTC111LFBN-RC`、Sullins、Description “2x 1x11 … (two rows, 17.78mm row spacing)… 3A, 8.51mm”；Qty 语义见 S-1。**MPN 通过，Qty 需 BOM 同步保留 2**。
- **J8**：MPN=`53261-0471`、Molex、Footprint `Connector_Molex:Molex_PicoBlade_53261-0471_1x04-1MP_P1.25mm_Horizontal`（库中存在，焊盘 1–4+MP）；Description 写明 Pin1/2/3/4。**通过**。
- **J9**：MPN=`HX25418-3A`、HX(红星)、自定义封装 `DartVision:HX25418-3A_1x03_P2.54mm_Vertical`（焊盘 1/2/3，pin1 方形、丝印 a/b/c）；Description 写明 a=GND/b=+5V/c=NC。**通过**。
- **U12**：`SN74LVC1G32DBVR`、TI、SOT-23-5；**U13–U16**：`TPD4E1B06DCKR`、TI、SC70-6；**U17**：`LM66100DCKR`、TI、SC70-6；**F1**：`1206L025YR`、Littelfuse、1206；**D5/D6**：`PESD5V0F1BL,315`、Nexperia、SOD-882；**D8**：`PESD5V0S1BL,315`、Nexperia、SOD-882。**全部通过**。
- **C65–C75**：C65 10 µF/16 V 0805 `CL21B106KOQNNNE`；C70 1 µF/25 V 0603 `CL10B105KA8NNNC`；其余 100 nF/50 V 0603 `CL10B104KB8NNNC`；Samsung。**通过**。
- **R59–R61**：4.7 k、`RC0603FR-074K7L`、Yageo，分别接 BMI_CS1/BMI_CS2/ADXL_CS 到 3V3_IMU。**通过**。
- **R106/R107/R110–R112**：33 Ω、`RC0603FR-0733RL`；**R108/R109**：4.7 k；**R62/R65/R68/R71**：10 k、`RC0603FR-0710KL`。**通过**。
- **PAD1–PAD3**：MPN=`PCB pad (no purchased part)`、Manufacturer=`-`、in_bom=yes；自定义封装 `BATT_PAD_MAIN_2xPTH`（2×4.5 mm 焊盘/2.2 mm 孔/7.62 mm 间距）与 `BATT_PAD_BM_1xPTH`（3.0 mm/1.5 mm）。**通过**。
- **NC 标志**：J1.20/22、J9.3、U13–U16.6、U17.4/5、U8.1/13、U9.9/10 均在网表中为 `unconnected-(…)` 且 pintype 含 no_connect；U15 未用 IO2/3/4 接地。**通过**（U17.5 ST 的 NC 见 S-3）。
- **DNP**：仅 D4、C79 为 `(dnp yes)`（C79 属电源范围外）；D4 正确。

### 3.6 ERC、网表与结构

- 独立 ERC（`/tmp` 副本，`kicad-cli sch erc --format report`）：`** ERC messages: 0 Errors 0 Warnings`；忽略项与项目一致（single_global_label、four_way_junction、SPICE、footprint_filter）。
- 项目 ERC 设置：`power_pin_not_driven=error`、`pin_not_connected=error`；0/0 说明 UART_5V_IN 的 PWR_FLAG 与各 no_connect 均被正确识别（原理图中 UART_5V_IN 标签处确有 PWR_FLAG）。
- 重导网表（`kicad-cli sch export netlist --format kicadsexpr`）与工作副本 `.net` 除 source/date 外逐行一致。
- 当前网表 327 位号/139 网；基线 289/124；无重复位号、无重复引脚跨网、无非 unconnected 单节点网。
- 当前 `.net` 无 `Net-(J1-UART2_TX/RX)`、`Net-(J3-Pin_2)`、`Net-(J4..J7-Pin_1)`、`unconnected-(J3-…)` 等旧网络；`J2`/`J3` 位号不存在；`PPTC101`、`XAL4020`、`BZT52` 均无残留。
- 当前 BOM 重导 327 行；D4/C79 带 DNP；J1 Qty=1（见 S-1）；J1/J8/J9/新器件字段齐全。

---

## 4. 与基线的行为对照

基线：Git `703700a`，`/home/lou/文档/RV1103载板_工作区/sch/baseline/baseline.net`（289 位号/124 网，ERC 0/0）。
当前：工作副本 `.net`（327 位号/139 网，ERC 0/0）。范围内差异如下：

| 功能块 | 基线行为 | 当前行为 | 结论 |
|---|---|---|---|
| 电池接口 | J2.1→B+、J2.2→GND；J3.2→`Net-(J3-Pin_2)`（仅 R28.1/TP27.1）；J3.1/3 悬空 | J2/J3 删除；PAD1.1/2→B+；PAD2.1/2→GND；PAD3.1→BM（R28.1/TP27.1）；TP1/18/27 保留 | 主回路/中点极性与网络正确；B− 仍为 GND，无独立 B− 网；无其他 B+/GND 节点变化 |
| UART 调试 | J1.4/5 仅接 TP79/80（网名 `Net-(J1-UART2_*)`） | J1.4/5 保留 TP79/80，并经 R106/R107 33 Ω 接到 `UART2_TX_PORT/RX_PORT`；J8.2/1、D5/D6、R108/R109（4.7 k 到 3V3_CORE）；J8.3 GND；J8.4 5V（U17/F1/D8/C69–C71） | SoC 侧原节点保留、无新增 UART 控制器；仅连接器侧新增负载；Pin1/2 交叉正确 |
| 5V 输出 | 无 | 5V_CORE→F1→UART_5V_IN→U17→UART_5V→J8.4；CE=VOUT；D8 输出侧 ESD；C69 输入、C70/C71 输出 | 防反灌/限流/网络正确；ESD 鲁棒性见 I-1 |
| IMU SPI | U8/U9 直接接 SPI_SCLK/MOSI/MISO；U9.13（SDI）直接接 SPI_MOSI；CS/INT 不变 | 拆分 SPI_SCLK/MOSI/MISO 与 _IMU，R110–R112 33 Ω；U9.13 改接 U12.Y/ADXL_SDI；U12=A/B/Y 为 SPI_MOSI_IMU/ADXL_CS/ADXL_SDI；CS/INT 仅新增 ESD/上拉 | 既有 SPI 功能保持；OR 门解决 ADXL CS 高时 I²C 误判；U8/U9 所有 SPI 引脚一一对应 |
| IMU 上拉/去耦 | R59–R61 100 k；C52–C57 原去耦；无 C67/C68（按基线） | R59–R61 4.7 k；新增 C67（U12）、C68（U8 VDDIO）；U13–U15 4 通道 ESD 覆盖 9 条 SPI/CS/INT | 上拉高电平 2.55 V min 满足；3V3_IMU 预算见 §2.4 第 5 项 |
| PWM | R63/66/69/72=100 Ω；R62/65/68/71=100 k；无 U16/C72–C75；J4–J7.1→`Net-(J4-Pin_1)`…（R64/TP88–91） | R63…=270 Ω 1206；R62…=10 k；U16 在连接器侧；C72–C75 在 V_SERVO；J4–J7 线序不变 | U6 输入/输出映射与 J4–J7 线序未变；新增保护/去耦；U6 短路电流/电阻功率计算通过 |
| BOM 属性 | J1 PPTC101；L2/L3 XAL4020-332ME；D4 BZT52C1V8 默认贴；R40 0603；R28 与 R63 等共用 100 Ω 行（Rating 文本误写 0603 0.1 W）；R97 0805；Q8–Q14/Q24/Q29=2N7002；CL* 12 行 Murata；TP36/37/38/41 旧描述；J4–J7 无 pinout | J1 PPTC111；L2/L3 XAL4030-332ME；D4 DNP+MMSZ4678T1G；R40 1206 0.25 W；R28 0.5 W；R97 1206；Q8–Q14/Q29=2N7002LT1G；Q24=BSS138LT1G；CL* Samsung；TP/J4–J7 描述更新；J1/J8/J9/PAD 等新件属性 | 除 I-2（TP 文本）、S-1（Qty）、S-2（包装后缀）外，属性修正通过 |
| 电源/安全（范围外） | U11 TL431B、Q20/R82、无 U18/U19 等 | U11 TLV3201、U18 REF3025、U19 TLV76701、Q1/Q2 FDS4435BZ、SW1 JS203011SCQN 等 | 不在本轮范围，未复审功能；仅确认未破坏上述接口网络 |

**范围内无回归**：B+ / GND / BM 拓扑、J1.4/5 UART2、SPI 三线+三 CS+三中断、四路 PWM/J4–J7 线序、TP1/18/27/70–80/88–91 均保持；新增网络均 ≥2 节点且节点与计划一致。

---

## 5. 未覆盖项

1. `飞镖视觉载板_BOM.csv`、`原理图说明.md`、需求单/补充需求单尚未同步——本报告不把其旧内容当作原理图缺陷；BOM 行数/Qty/LCSC/Alternate/Description（尤其 J1 Qty=2、TP 描述、L2/L3 订购码）需在 BOM 同步时按本报告核对。
2. 20 区图面整理、新增器件右侧暂存区、30×50 面积/布局、可选新 TP（如 IMU GND TP）——范围外；未做 PCB/DRC/3D。
3. 3D/机械：J8/J9 插头与板边/核心板/3D 夹紧件干涉、J8 插头 3.4 mm 高度、J9 11.8 mm 高度/锁扣、J1 17.78 mm 排距、PAD 电池线应力释放、L2/L3 3.1 mm 高度——未做 3D/结构验证（03 报告已列首件/3D 项）。
4. USB 5V/3A 适配器预算、5V_CORE 温升/压降、3V3_CORE 源余量/容性负载/软启动、U1 MP2672A 数据手册与 OTP、R97 脉冲/温升、PWM 舵机输入特性、D4 ADC 绝对最大——需样机/供应商资料；本报告仅做拓扑/计算核对。
5. 全板 ESD/EMC 实测（含 I-1 的 J8.4）、SPI 5 MHz 眼图/过冲、UART 115200 波形、3V3_IMU 纹波/上电时序、ADC 精度——未实测。
6. 电源/安全范围（U11 TLV3201/U18 REF3025/U19/OVP/5V_CORE/Q1/Q2/SW1/ILIM 等）未在本轮复审；仅确认这些改动未改变本范围网络。
7. 真实项目 `/home/lou/文档/RV1103载板` 仍为基线 `703700a`，未改；本报告只针对修复后工作副本。
8. 标准库符号/封装的 3D/装配属性、J8 Molex MP 焊盘布局、HX25418-3A 与实物引脚 1 的最终核对——未做。
9. 本报告未覆盖 J2/J3 删除后 PAD 丝印/装配文件/首件测压流程的落地（03 §1.5），只在原理图层面确认网络/焊盘正确。

---

## 6. 复现命令与文件哈希

```bash
cd "/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板"
sha256sum 飞镖视觉载板.kicad_sch 飞镖视觉载板.net
# ac73e950d103190bc09bc26798ee81de6025bce2c40df3d825f11cfceece8c56  飞镖视觉载板.kicad_sch
# 16110b8b4bb06ca44c3153da82faf1b76ee03fcf41740302b7268cb64de1e51d  飞镖视觉载板.net

# 以下在 /tmp 副本执行，避免改动工作副本
cp -a "/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板/." /tmp/rev2/schcopy/
cd /tmp/rev2/schcopy
kicad-cli sch erc --format report --output /tmp/rev2/erc_report.txt 飞镖视觉载板.kicad_sch
# 0 Errors / 0 Warnings
kicad-cli sch export netlist --format kicadsexpr -o /tmp/rev2/regen.net 飞镖视觉载板.kicad_sch
kicad-cli sch export bom --fields 'Reference,Value,MPN,Manufacturer,Footprint,QUANTITY,DNP,DESCRIPTION' \
  --labels 'Refs,Value,MPN,Manufacturer,Footprint,Qty,DNP,Description' \
  -o /tmp/rev2/regen_bom.csv 飞镖视觉载板.kicad_sch
```

- 网表解析结果：327 components / 139 nets；基线 289 / 124。
- 基线 ERC：`/home/lou/文档/RV1103载板_工作区/sch/baseline/baseline_erc.txt` 同样 0/0。
- 工具：KiCad CLI 10.0.9（Eeschema 10.0.9-10.0.9~ubuntu26.04.1）。

---

## 7. 签核意见

- 若只问“接口/IMU/PWM 原理图能否冻结”：**网络与引脚层面可以冻结**，无阻断；I-2 是文本修正（改 3 个 Description 即可），S-1/S-2/S-3 是 BOM/一致性事项。
- 若问“投板前是否还需动作”：建议在投板前完成 I-2 文本修正、明确 S-3 的 ST 处理并存档；将 I-1 列为投板后首测/样机 ESD 验证项（或在投板前加固），并在 BOM 同步时保留 J1 Qty=2。
- 本报告只读完成；未修改工作副本，未提交。
