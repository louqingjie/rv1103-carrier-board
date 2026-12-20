# 飞镖视觉载板 硬件安全链/模式开关修复方案（02_safety）

- **对象**：RoboMaster 制导飞镖视觉模块载板（30×50 mm）的 6.4 V 硬件截止安全链、SW1 模式开关、Q1 高边开关、U6 PWM 使能及直接相关的 BOM/额定值。
- **基线**：Git `703700a`；基线文件：`原理图/飞镖视觉载板/飞镖视觉载板.kicad_sch`、`飞镖视觉载板.net`（124 网络/289 位号）、`飞镖视觉载板_BOM.csv`（130 数据行）、`飞镖视觉载板_ERC.txt`、`原理图说明.md`、根目录 `飞镖视觉载板_需求单.md`、`核心IC选型.md`、`飞镖视觉载板_补充需求单.md`。
- **审阅依据**：`/home/lou/文档/RV1103载板_逐区审阅/` 下 `cutoff-logic.md`、`cutoff-u5.md`、`cutoff-uv.md`、`cutoff-timer-reset.md`、`power-mode.md`、`power-main.md`、`pwm-driver.md`、`pwm-conn.md`。
- **性质**：只读分析，未修改任何项目文件；本文件写入 `/home/lou/文档/RV1103载板_修复分析/02_safety.md`。文中“改原理图/BOM”为给原理图负责人的可直接实施清单。
- **日期**：2026-12-21。
- **位号说明**：本报告只新增 2 个无源位号 **C76、C77**（避开并行报告 01/03 已占用的 C65–C75 等），其余全部复用现有位号；如全板统一重编号，以最终 BOM 为准。与 `01_power.md`（5V_CORE/OVP/触发负载）、`03_interface_bom.md`（J8/J9、R63 等串阻、U16 ESD、BOM 全表）合并时，本报告的安全链结论不变，接口/BOM 细节以合并后的表为准。

---

## 0. 决策摘要表

| # | 议题 | 最终决策（推荐） | 关键改动（位号/值/型号/网络） | 关闭条件/残余风险 |
|---:|---|---|---|---|
| 1 | SW1 实际器件与封装 | **弃用 SK-23D02/占位封装；改用 C&K `JS203011SCQN`（SMD 8-pad，DP3T/2P3T，3 档）** | 新符号 `SW_2P3T`：1=OFF_A、2=USB_A、3=COM_A、4=BAT_A、5=OFF_B、6=USB_B、7=COM_B、8=BAT_B；COM=3/7；位置 a=BAT、b=USB、c=OFF。网表：SW1.1=OFF_N、.2=USB_N、.3=GND、.4=BAT_N、.5=NC、.6=NC、.7=AO_SRC、.8=GND；新封装 8 pad 1.2×3.0 mm、2/4/2 mm、排距 5.0 mm、本体 13.0×3.6×3.5 mm、总高 5.5 mm、行程 2.0 mm。BOM 第 108 行：C&K/JS203011SCQN/LCSC C2799350 | 来料/SW1 样件逐档通断+切换时序抽测；3D 夹持/加长拨柄；若 3D 无法夹持或 2 mm 柄高不够，改 THT `OS203011MS1QP1` |
| 2 | 6.4 V cutoff 单点失效/FMEA | **路径 B：正式风险接受（不增加第二独立通道）+ 100% EOL 截止功能测试 + 故障注入抽测 + BMS 兜底**。接受范围含 D1、R76、Q19、Q18、Q8、Q1、R5、R57、R75、U4/Q30/C63/R104、U5 自身 | 不改 cutoff 拓扑；只做本报告 §3/§4 的 RC/去耦/软启动等非冗余加固。接受依据、逐点 FMEA、签核条款见 §2；100% EOL 测试见 §9.2 | 条件：EOL 100% 执行；3–5 台故障注入；BMS 过放阈值低于 6.0 V 并确认；甲方/项目负责人签核。残余：单点失效可使 cutoff 不动作/不锁存，电池可能过放到 BMS 阈值 |
| 3 | RC 延时 1–2 s 与 U5 去耦 | **改 C63：1 µF/25 V X7R 0603 → 1 µF/50 V X7R 0805（Samsung CL21B105KBFNNNE，LCSC C28323）；R104 保持 1.5 MΩ 1% 0603。新增 U5 本地去耦 C76=100 nF/50 V X7R 0603（V_CUT–GND，紧贴 U5.14/U5.7）** | C63 0805；C76 0603；R104 不变；U5.14=V_CUT、U5.7=GND。τ≈1.35 s（有效 0.9 µF），典型延时≈1.5 s | 100% EOL 在 B+=6.30 V 测 t_TRIP=1.0–2.0 s（目标 1.2–1.8 s）；−40/+85 °C 抽测；全温不保证 1–2 s，需实测/筛选。若客户要求解析保证，需改比较器定时（未采用） |
| 4 | Q1 开通浪涌（BAT_SW 84.3 µF） | **加最简软启动：R93 100 Ω→47 kΩ 1% 0603（RC0603FR-0747KL），新增 C77=100 nF/50 V X7R 0603 跨 AO_GATE–B+（Q1 栅-源）**。不需要二极管分离开通/关断 | R93 47 kΩ（Q8 漏极→AO_GATE）；C77（AO_GATE–B+）；R5/R6/Q15 不变。仿真峰值≈2.8 A（无软启动约 50–150 A、μs 级）；B+ 跌落≈0.41 V；Q1 关断≈9 ms；cutoff 总延时 1–2 s + <20 ms | 8.4 V/6.4 V、高低温实测 B+/BAT_SW/I_D/BMS；C77 开路时 R93 仍限流（峰值约 20–30 A），需样机确认 Q1/BMS；Q1 D-S 短路仍为单点（接受） |
| 5 | U6 PWM 使能逻辑 | **Q24 栅极改由 EN_SV 驱动（不再用 BAT_SW 分压）：R90 100 kΩ→10 kΩ，R90.1 由 BAT_SW 改接 EN_SV；R91 100 kΩ→1 MΩ 保留为栅极下拉；R92 10 kΩ 保留为 OE 上拉；Q24 换 BSS138LT1G（LCSC C82045）。不删除 R90/R91/R92** | R90.1=EN_SV、R90.2=Q24.1；R91.1=Q24.1、R91.2=GND；R92.1=U6_OE、R92.2=5V_CORE；U6.1/4/10/13=U6_OE。EN_SV 加全局标签引入 PWM_DRIVER 区。Q24 栅压≈3.03–3.98 V（EN_SV 3.06–4.02 V，因 R90+R91 轻载） | BAT 正常使能；USB/OFF/OFF+USB、BAT+V_SERVO OVP、cutoff 时 OE 高/失电高阻；U11 5V_CORE OVP 时 U6 失电高阻。Q24 D-S 短路仍会常使能（单点，接受+EOL U10 锁存测试）；U6 失电钳位反灌见 §5.4 |
| 6 | Q24/Q1/AO4407A/2N7002 等 BOM/额定 | **Q1/Q2：AO4407A（NRND）→ FDS4435BZ（onsemi，SO-8，-30 V/-8.8 A/20 mΩ@-10 V，LCSC C23931），AO4407A 仅作已核库存替代；Q24：2N7002→BSS138LT1G；2N7002 行：MPN 补 2N7002LT1G（60 V/115 mA/7.5 Ω，LCSC C16338），额定 300 mA 改 115 mA；D1 补 BAT54C-7-F；SW1 换料；C63/C76/C77 补料；R97 Alternate 0805（建议 1206 0.25 W 见 §6）** | 见 §6 逐行清单 | 采购按完整 MPN/LCSC；AO4407A 不得作为唯一料；FDS4435BZ 栅压最低 -4.99 V（B+=6.4 V）/Q2 -4.1 V 需实测 RDS/温升 |
| 7 | 其他 layout 前安全事项 | **SW1 第二极/脚位：由新料真值表关闭，余样件确认；BAT 档 USB 物理互锁：结构/3D 必做（不可风险接受替代）；Q12 单点禁充：风险接受+EOL 全模式禁充测试（可选硬件加固不充分）；切换时序：来料抽测 BBM；SW3 复位条件/残余 0.2 mA/TP 高阻/VCUT 清除等：文档+实测** | 见 §7；不改原理图的项逐项列明 | BAT 物理互锁未完成前不得签核/量产；Q12/Q11/Q4 失效后果见 §7；不无限扩大范围 |

---

## 1. SW1：实际器件、真值表、封装与网络映射

### 1.1 SK-23D02 的公开证据与结论

核对溪榜 `XB-SK-23D02-SMD-L` 公开图纸（`SK23D02 TR`，2023-07-08，[XB-SK-23D02-SMD-L 图纸](http://www.xbswitch.com/Data/switchsmd/upload/image/20240309/XB-SK-23D02-SMD-L.pdf)）：

- 图纸给出：8-pin、2P3T、3 档，本体 16×6.7×7.6 mm，行程 4 mm，焊盘约 1.2×3.1 mm、横向间距与两排净距约 2.5 mm，手柄长度 L=2–15 mm 可选，额定 0.3 A/0.5 A、12 V/30 V DC，寿命 10,000 次。
- **关键缺口**：右上角 “SCHEMATIC” 只有 2P3T 滑动触点示意，**没有电气脚号、COM 脚、三档对应关系**；另一张 “PCB LAYOUT” 只给 8 个焊盘尺寸/间距。无法由公开资料确认 1/2/3/4 与 5/6/7/8 哪些是 COM、哪些是 BAT/USB/OFF，也无法确认切换时序（shorting/non-shorting）。
- 当前 BOM 第 108 行：`SW1,BAT/USB/OFF,SK-23D02,Generic,Switch_Slide:SW_2P3T_SK-23D02,1,...,DPDT 3-pos slide switch (pinout/footprint UNVERIFIED),verify before order,待核（采购前补）,N`；`原理图说明.md:194` 仍列为“M4 未核实”；现有占位封装 `Switch_Slide:SW_2P3T_SK-23D02` 为 8 个 1.5×1.5 mm 焊盘、x=-4.5/-1.5/+1.5/+4.5（3.0 mm 等距）、y=±2.54（5.08 mm 排距），**与 Xibang 图纸不符**。
- **结论**：SK-23D02 的公开资料不能满足“1–8 脚真值表 + 受控封装”的签核要求；且现有占位封装与同系列图纸不符。**不采用 SK-23D02 作为量产/投板料**。若以后要恢复，必须取得原厂受控规格书（含脚号/真值表/时序）并逐档实测，重新做符号/封装；本轮不再为它保留占位。

### 1.2 选定替代料：C&K `JS203011SCQN`

- **MPN**：`JS203011SCQN`
- **制造商**：C&K（现 Littelfuse, Inc.；LCSC 同时有 Littelfuse 同型号 C23769578）
- **描述**：JS Series sub-miniature slide switch；DP3T（2 极 3 掷，即 2P3T）；3 档 ON-ON-ON；SMD 鸥翼（SC termination，vertical）；8 端子；2.0 mm 行程；2.0 mm 柄高；本体 13.0×3.6×3.5 mm，总高 5.5 mm；柄宽 1.5 mm；工作温度 −40…+85 °C。
- **额定**：0.3 A @ 6 VDC 或 0.1 A @ 30 VDC（JS 系列双额定；C&K JS 2019 数据表首页写 6 VDC@0.3 A，TTI/Mouser 与 2016 数据表同时列 30 VDC@0.1 A；按 0.1 A/30 VDC 档使用）；接触电阻 70 mΩ max；绝缘 100 MΩ min@500 V；耐压 500 VAC；电气寿命 5,000 次；工作温度 −40…+85 °C。
- **采购**：LCSC **C2799350**（页存约 2,575 只）；Littelfuse 同型号 C23769578；DigiKey `CKN10849TR-ND` / `CKN10849CT-ND`；Mouser `611-JS203011SCQN`；TTI/Arrow 有库存。替代：C&K `JS203011JCQN`（J-lead 同系列，需改封装）或 THT `OS203011MS1QP1`（见 §1.5）。
- **数据表/图纸**：[C&K JS Series 数据表（LCSC 存档）](https://datasheet.lcsc.com/datasheet/pdf/6b3e64be1d585daee883fec39a25dec7.pdf?productCode=C2799350)；[LCSC C2799350](https://www.lcsc.com/product-detail/C2799350.html)；[DigiKey JS203011SCQN](https://www.digikey.com/en/products/detail/c-k/JS203011SCQN/7056055)；[TTI JS 系列说明](https://www.tti.com/content/ttiinc/en/manufacturers/c-k-components/products/ck-js-series-sub-miniature-slide-switches.html)。

### 1.3 引脚、真值表与档位

C&K JS 数据表（DP3T 图，bottom view）与同系列 DP3T/SPDT 真值表（JS207011CQNR/JS102011AQNR）给出：

- **脚号**：下排 1、2、3、4；上排 5、6、7、8；1 脚在左下（TERMINAL No.1）。
- **公共端（COM）**：**3（A 极）与 7（B 极）**；“C: COMMON PIN”。
- **导通端子**：

| 物理位置 | A 极（COM=3） | B 极（COM=7） | 本设计定义 | 本设计 A 极网络 | 本设计 B 极网络 |
|---|---|---|---|---|---|
| **a** | 3–4 | 7–8 | **BAT** | GND ↔ BAT_N | AO_SRC ↔ GND |
| **b** | 3–2 | 7–6 | **USB** | GND ↔ USB_N | AO_SRC ↔ NC |
| **c** | 3–1 | 7–5 | **OFF** | GND ↔ OFF_N | AO_SRC ↔ NC |

> 说明：C&K JS 数据表没有单独的 “CONNECTED TERMINALS” 表给 JS203011SCQN，但同系列 JS207011/JS102011 的表给出 `POS c: 1-3,5-7；POS b: 2-3,6-7；POS a: 3-4,7-8`，DP3T 电路图也标 C=公共端。**来料/首件必须用万用表逐档验证 1/2/4 与 5/6/8 的通断，确认 COM=3/7 与 a/b/c 顺序**；若实物 COM/档位不同，按实测修正符号/丝印，不得沿用假设。
>
> 切换时序：JS 数据表未给 “shorting/non-shorting” 条款；DigiKey 系列产品页列 “非短路（BBM）”，但单页属性为 “Contact Timing: Not Specified”。**按 BBM 设计，但必须来料抽测**；若实测为 MBB（先接后断），按 §7 评估/换料。

### 1.4 与现有电路的映射（需改符号/网表）

现有占位符号：1/5=COM、2/6=BAT、3/7=USB、4/8=OFF；网表：SW1.1=GND、.2=BAT_N、.3=USB_N、.4=OFF_N、.5=AO_SRC、.6=GND、.7/8=NC。

新符号/网表（保持功能语义不变，只改脚号映射）：

| 新脚号 | 新符号名 | 新网络 | 旧脚号/旧网络 | 说明 |
|---:|---|---|---|---|
| 1 | OFF_A | OFF_N | 旧 4 / OFF_N | 位置 c（OFF）A 极掷端 |
| 2 | USB_A | USB_N（Net-(Q12-G)） | 旧 3 / USB_N | 位置 b（USB）A 极掷端 |
| 3 | COM_A | GND | 旧 1 / GND | A 极公共端（COM） |
| 4 | BAT_A | BAT_N | 旧 2 / BAT_N | 位置 a（BAT）A 极掷端 |
| 5 | OFF_B | NC（no-connect） | 旧 6 / GND | 位置 c（OFF）B 极掷端，空 |
| 6 | USB_B | NC（no-connect） | 旧 7 / NC | 位置 b（USB）B 极掷端，空 |
| 7 | COM_B | AO_SRC | 旧 5 / AO_SRC | B 极公共端（COM） |
| 8 | BAT_B | GND | 旧 8 / NC | 位置 a（BAT）B 极掷端，接地 |

- 功能核对：
  - BAT（a）：COM_A(3)=GND ↔ BAT_N(4)；COM_B(7)=AO_SRC ↔ GND(8) → Q8 源极接地，允许 Q1 导通。
  - USB（b）：COM_A(3)=GND ↔ USB_N(2)，Q12 栅极拉低→Q12 截止→USB_EN 高→Q11/Q4 导通（充电）；COM_B(7)=AO_SRC ↔ 6(NC) → 悬空，Q8 无源极回路，Q1 关断。
  - OFF（c）：COM_A(3)=GND ↔ OFF_N(1)，Q9/Q10 关断→4LED 关，OFF_N 低；COM_B(7)=AO_SRC ↔ 5(NC) → 悬空，Q1 关断。
- 测试点：TP4（AO_SRC）随 SW1.7；TP5（BAT_N）随 SW1.4；TP6（USB_N）随 SW1.2；TP7（OFF_N）随 SW1.1。TP4 在 USB/OFF 仍浮空（原语义不变）。
- 需要在 KiCad 中重画的符号：`DartVision:SW_2P3T` 的 8 个 pin（类型 passive，编号 1–8，名称按上表）；`SW_2P3T` 的图形可保留 2P3T 框，但 pin 名称/脚号必须改；更新 `DartVision.kicad_sym` 与 `.kicad_sch` 内嵌 `lib_symbols`。不要只在 footprint 里改 pad 号。
- 位号仍为 SW1；`Value` 改为 `JS203011SCQN`（或 `BAT/USB/OFF` 保留为功能名时，MPN 列必须写 JS203011SCQN；建议 Value 直接写 JS203011SCQN，Description 写功能与档位）。

### 1.5 封装、焊盘、本体、柄高、安装孔

C&K JS203011SCQN（SC 鸥翼 SMD）：

- **焊盘**：8 个 SMD 矩形焊盘，**1.2×3.0 mm**；横向中心距 **2/4/2 mm**（中心 x=−4.0、−2.0、+2.0、+4.0 mm）；两排中心距 **5.0 mm**（y=±2.5 mm；外沿跨距 8.0 mm）；下排 1–4（左→右）、上排 5–8（左→右）；1 脚在左下，丝印/封装需 1 脚标记。
- **本体/高度**：13.0×3.6 mm，本体高 3.5 mm；柄 1.5 mm 宽×2.0 mm 高（总高 5.5 mm）；行程 2.0 mm。
- **安装孔**：**无**。纯 SMD 8 焊盘固定；**必须用 3D 夹紧件/拨柄帽夹持本体并承受拨动力**，不能只靠焊盘承受反复拨动；建议 3D 件做滑槽+压盖，使拨柄帽行程 2 mm、可标注 BAT/USB/OFF；若 3D 无法夹持或 2 mm 柄高不够，改用 THT `OS203011MS1QP1`（C&K OS 系列，8-pin，30 V/0.3 A，4 mm 柄高，本体约 12.6×4.3×4.7 mm，THT 8 孔，−30…+70 °C，DigiKey CKN9546-ND，Mouser 611-OS203011MS1QP1，Farnell 2435093）。
- **占位封装对比**：现有 `SW_2P3T_SK-23D02`（1.5×1.5、3.0 等距、5.08 排距）**必须删除/替换**，不能沿用；新封装建议命名为 `Switch_Slide:SW_JS203011SCQN`（或 `DartVision:SW_JS203011SCQN`），加 courtyard（约 13.6×5.0 mm）、1 脚丝印、装配极性。
- **3D**：JS 无 3D 模型时需建简易 STEP（本体+柄）用于 30×50/3D 夹紧检查；拨柄帽为 3D 打印件，高度/形状需保证手感与面板开孔。
- **BOM/Rating**：BOM 第 108 行改为：
  - Reference(s) `SW1`；Value `JS203011SCQN`；MPN `JS203011SCQN`；Manufacturer `C&K`；Footprint `Switch_Slide:SW_JS203011SCQN`；Qty 1；Description `DP3T (2P3T) 3-pos slide switch; 8-pin SMD gull-wing; COM=3/7; a(BAT):3-4/7-8, b(USB):3-2/7-6, c(OFF):3-1/7-5; 2mm travel/2mm actuator; 13x3.6x5.5mm`；Rating `0.1A 30VDC / 0.3A 6VDC; -40..+85C; 8-pad SMD`；Alternate `Littelfuse JS203011SCQN (same); C&K OS203011MS1QP1 (THT, 30V 0.3A, 4mm actuator, footprint change)`；LCSC `C2799350`；DNP `N`。
- **采购注意**：LCSC 单页只标 6 V/300 mA；JS 系列规格书/TTI 明确 0.3 A@6 VDC 或 0.1 A@30 VDC；本设计工作电压 8.4 V、电流 <1 mA，按 30 V/0.1 A 档满足。采购规格书/来料承认需写明“30 VDC/0.1 A 档适用于本设计”。

### 1.6 SW1 验证

1. 首件/来料抽测：万用表通断（或 1 mA/5 V 测试）逐档测 3-1/3-2/3-4、7-5/7-6/7-8，确认 3/7 为 COM、a/b/c 顺序；同时测非相邻端子不导通。
2. 切换时序：用示波器/电阻监测在 a↔b、b↔c 切换过程中相邻掷端是否短接（MBB）或先断后接（BBM）；记录。若 MBB，评估 BAT_N/USB_N 同时接地（BAT 模式下 Q12 短暂导通→充电器使能）的瞬态；在结构互锁未完成前不得签核。
3. 模式功能：BAT 档 AO_SRC 对 GND <1 Ω；USB/OFF 档 AO_SRC 对 GND 高阻；USB 档 USB_N 对 GND <1 Ω；OFF 档 OFF_N 对 GND <1 Ω；BAT 档 BAT_N 对 GND <1 Ω；其余档对应高。
4. 整板三模式（含带线/不带线、B+=0/正常）按需求 PWR-02/PWR-03；物理互锁另见 §7。
5. 3D/装配：30×50 包络、阀柄行程、面板开孔、与核心板/排母/电池线/舵机插头/UART 口/触发线干涉。

---

## 2. 6.4 V cutoff 单点失效：FMEA 与处置

### 2.1 链路与逻辑（按当前网表核对）

- `V_CUT`（BAT 档由 Q31 从 B+ 供电）→ U4 TPS3700 VDD。
- UV 支路：`R77=16.2k + R47=1.02M` / `R48=68.1k` 分压 → U4.3 INA+；U4.1 OUTA 开漏 → `CUT_UV_N`（R101 100k 上拉 V_CUT）→ R102 100k/R103 100k → Q30 基极；Q30 集电极 `CUT_RC`；`R104=1.5M` 上拉 V_CUT、`C63=1µF` 对地；`CUT_RC` → U5.1/2（CD4093 门1 反相）→ `CUT_SET_N`=U5.3 → 门2/3 SR 锁存 → `TRIP`=U5.4/U5.8（D1.2、R76、TP56）。
- GOOD/ARM 支路：`R78=13.7k + R49=1.00M` / `R50=64.9k` 分压 → U4.4 INB−；U4.6 OUTB 开漏 → `CUT_GOOD_N`（R100 100k 上拉）→ D1.1；`ARM_SET_N`=D1.3（共阴）+R57 1M 下拉；D1.2=TRIP。
- 反馈：`ARM_SET_N` → U5.12（门4 4A）；`FB`=Q18.3/R75 100k 上拉 V_CUT → U5.13（4B）；ALLOW=U5.11（4Y=NAND(4A,4B)）→ Q8 栅极；Q8 源极 `AO_SRC`（BAT 档经 SW1.7–8 接地）；Q8 漏极经 `R93` → `AO_GATE`（R5 100k 上拉 B+、Q1 栅极、Q29 栅极）；Q1 高边 P-MOS B+→BAT_SW。
- 控制关系：
  - `ARM_SET_N ≈ OR(CUT_GOOD_N, TRIP)（经 D1 压降）`；`FB` 由 Q18 拉低（Q18 由 ALLOW 经 R74 驱动，受 Q19 反相）或 R75 拉高；
  - `ALLOW = NAND(ARM_SET_N, FB)`；只有 ARM_SET_N=1 且 FB=1 时 ALLOW=0（Q8 关、Q1 关）；
  - TRIP=1 → Q19 导通 → Q18 截止 → FB=1；D1.2 拉高 ARM_SET_N → ALLOW=0；Q18 的 FB 低反馈在 ARMED 时保持 ALLOW=1。
- 正常 BAT（B+>6.65 V，TRIP=0）：CUT_GOOD_N=0 → ARM_SET_N=0；Q18 导通 → FB=0；ALLOW=NAND(0,0)=1 → Q1 导通。
- 6.4 V 跳闸：B+<6.40 V（典型）→ U4 OUTA 拉低 → CUT_UV_N 低 → Q30 截止 → C63 经 R104 充电到 CD4093 门1 Vp → CUT_SET_N=0 → TRIP=1 → 锁存；Q1 关断。延迟 1–2 s。
- 恢复：B+>6.65 V 时 CUT_GOOD_N=0，但 TRIP 锁存保持到 SW3 手动复位或 USB/OFF 使 V_CUT 掉电清锁存。

### 2.2 逐点 FMEA（只列直接导致 cutoff 失效/锁存失效/误跳的项）

> 失效判定：**致命**=Q1 不能关断或不能保持锁存（电池可继续放电/自动重启）；**安全**=误跳/无输出（不会过放，但失去可用性）；**降级**=阈值/初态/延时变化但 cutoff 仍可动作；**热/应力**=不直接失去 cutoff 但器件应力超限。可检测性：`EOL-1`=6.30 V 跳闸测试；`EOL-2`=跳闸后升至 6.80 V 验证保持锁存；`EOL-3`=6.30 V 复位/6.80 V 释放测试；`FI`=样机故障注入；`T`=高低温/湿热/漏电抽测；`AOI`=装配检查。

#### A. 检测/定时上游

| # | 失效点/模式 | 对 cutoff 的后果 | 可检测性 | 缓解/验证 | 结论 |
|---:|---|---|---|---|---|
| A1 | U4 OUTA 恒高/高阻（U4 VDD 开路、R48 开路、R77/R47 短路） | CUT_UV_N 被 R101 拉高 → Q30 恒导通 → CUT_RC 恒低 → TRIP 永不置位 → Q1 不能关断 | EOL-1；FI 可检出 | 100% EOL-1；0.1% 分压电阻；U4 降额（8.4 V/18 V）；AOI | 致命，接受 |
| A2 | U4 OUTA 恒低（U4 故障、Q30 C-E 开路、Q30 B-E 开路/短路、R102 开路、R103 短路）；R101 开路 | Q30 截止 → CUT_RC 充电 → B+>6.4 V 也 1.5 s 后 TRIP → Q1 关断（误跳/无输出） | EOL-1 前的 6.8 V/3 s 保持测试；FI | EOL 6.80 V 先运行 >3 s 不跳 | 安全（误跳），接受 |
| A3 | **Q30 C-E 短路；Q30 B-C 短路** | C-E 短路：CUT_RC 恒低；B-C 短路（二极管接法）：CUT_RC 被钳在约 0.6–0.7 V（CD4093 VIL 以下）；两者均使 TRIP 永不置位 → Q1 不能关断 | EOL-1；FI | EOL-1；Q30 40 V/200 mA 降额；AOI | 致命，接受 |
| A4 | C63 短路；R104 开路（或 R104 高漂） | CUT_RC 恒低/不能充电 → TRIP 永不置位（R104 高漂：延时长/不翻转） | EOL-1/EOL 延时；FI；T | EOL-1/延时；R104 1% 0603；C63 换 50 V 0805；三防/清洗 | 致命，接受（C63 漏电见 A5） |
| A5 | C63 漏电/ESR 大/直流偏压有效容量低；CUT_RC 受助焊剂/湿气漏电 | 充电电流被漏电吞噬 → 延时超 2 s 或不翻转；cutoff 不动作 | 仅 T（高低温/湿热/污染前后）；EOL 延时在 25 °C 可部分检出 | 更换 C63 为 1 µF/50 V X7R 0805；CUT_RC 清洗+三防；EOL 延时 1–2 s；高低温/湿热样机 | 致命/降级，残余接受 |
| A6 | R104 短路；C63 开路 | CUT_RC 恒高/立即高 → 误跳（Q1 关断） | EOL-1/6.8 V 保持；FI | EOL | 安全（误跳），接受 |
| A7 | U4 OUTB 恒低/开路、R100 开路（D1.1 好） | CUT_GOOD_N 恒低 → 6.65 V 释放/初态 cut 失效（低 B+ 可先允许，至 1.5 s 后 TRIP 经 D1.2 关断）；cutoff 与锁存（TRIP 经 D1.2）仍可工作 | EOL-3（6.30 V 复位后应先 cut）；FI | EOL-3；FI | 降级，接受 |
| A8 | D1.1 短路（CUT_GOOD_N 与 ARM_SET_N 短接） | B+>6.65 V 时 CUT_GOOD_N 被 OUTB 拉低，钳住 ARM_SET_N；TRIP 无法维持 ARM_SET_N → 6.30 V 跳闸后升 6.80 V 时 **AUTO-RESTART（锁存失效）**；误跳发生在 >6.65 V 时直接不关断 | EOL-2；FI | EOL-2：6.30 V 跳闸后升 6.80 V 不得重启；FI | 致命（锁存/自动重启），接受 |
| A9 | R100 短路、D1.1 开路（D1.2 好） | R100 短路：CUT_GOOD_N 恒高 → ARM_SET_N 恒高 → ALLOW 恒低 → Q1 恒关断（无输出，安全）。D1.1 开路：初态 cut 失效（低 B+ 可先允许 1.5 s，至 TRIP 经 D1.2 关断）；cutoff/锁存仍可工作 | EOL-3；FI | EOL-3；FI | 安全/降级，接受 |
| A10 | R101 短路（CUT_UV_N 直接接 V_CUT） | U4 OUTA 过流/节点不确定：若 CUT_UV_N 被钳高 → Q30 恒通 → TRIP 永不置位（致命）；若 OUTA 能拉低 → 误跳（安全）；需故障注入确认；长期可能损坏 U4 | FI（EOL 可能表现为不跳或误跳）；AOI | 100% EOL-1/6.8 V 保持；FI；R101 1% 0603；U4 输出限流核对 | 不确定/潜在致命，接受并 FI |

#### B. 组合逻辑/输出（D1、Q19、Q18、Q8、Q1 等）

| # | 失效点/模式 | 对 cutoff 的后果 | 可检测性 | 缓解/验证 | 结论 |
|---:|---|---|---|---|---|
| B1 | **D1.3（公共阴极）开路** | ARM_SET_N 被 R57 拉低；D1.1/D1.2 都不能抬高 → ALLOW=NAND(0,FB)=1 → Q1 不能关断 | EOL-1；FI | EOL-1；BAT54C 30 V/200 mA 降额；AOI | 致命，接受 |
| B2 | **D1.2（TRIP 阳极）开路** | 6.4 V 初次跳闸仍可经 CUT_GOOD_N 高电平（B+<6.65 V）使 ARM_SET_N 高而关断；但 B+ 回升 >6.65 V 后 CUT_GOOD_N 变低，ARM_SET_N 失去 TRIP 维持 → **自动重启/锁存失效**，极限环耗电 | EOL-2；FI | EOL-2（6.30 → 6.80 V 保持）；FI | 致命（锁存），接受 |
| B3 | D1.1 短路（与 A8 同一失效模式，不重复计数） | 同 A8：B+>6.65 V 时 CUT_GOOD_N（OUTB 拉低）钳住 ARM_SET_N；恢复后自动重启/锁存失效；误跳发生在 >6.65 V 时直接不关断 | EOL-2；FI | 见 A8 | 致命（锁存），接受 |
| B4 | D1.1 开路（与 A9 同一失效模式，不重复计数） | 同 A9：初态 cut 失效（低 B+ 可先允许 1.5 s，至 TRIP 经 D1.2 关断）；cutoff/锁存仍可工作 | EOL-3；FI | 见 A9 | 降级，接受 |
| B5 | D1.2 短路 | TRIP 直接接 ARM_SET_N；正常/跳闸多可工作，但 TRIP 节点被 ARM_SET_N/R57 加载，锁存/时序可能异常 | EOL-1/2；FI | EOL；FI | 降级/需 FI，接受 |
| B6 | **R76 开路；Q19 B-E 开路/短路；Q19 C-E 开路；Q19 B-C 短路** | TRIP=1 不能拉低 Q18 基极（B-E 开路/C-E 开路为 Q19 不能导通；B-C 短路使 Q18 基极经 Q19 B-E 钳在约 0.7 V、Q18 仍导通）→ FB 保持低 → ALLOW=1 → Q1 不能关断 | EOL-1；FI | EOL-1；R76 1% 0603；Q19 40 V/200 mA；AOI | 致命，接受 |
| B7 | **Q19 C-E 短路** | Q18 恒截止 → FB 恒高；ALLOW=NAND(ARM_SET_N,1)；正常 BAT（ARM=0）ALLOW=1；TRIP 时 ARM=1 → ALLOW=0；cutoff/锁存仍可工作（失去 Q18 反馈，静态 R75 电流） | EOL-1/2；FI | EOL；FI | 降级，接受 |
| B8 | **Q18 C-E 短路；Q18 B-C 短路** | FB 被拉低（C-E 短路直接拉低；B-C 短路使 Q18 二极管接法，ALLOW 经 R74 使基极/集电极约 0.7 V，FB 低）→ ALLOW=NAND(ARM_SET_N,0)=1 → Q1 不能关断 | EOL-1；FI | EOL-1；AOI | 致命，接受 |
| B9 | Q18 B-E 开路/短路；Q18 C-E 开路；Q18 开路 | Q18 截止 → FB 高；ALLOW=NAND(ARM_SET_N,1)；B+>6.65（ARM=0）ALLOW=1，TRIP（ARM=1）ALLOW=0；cutoff 仍工作，仅失去 FB 低自保持 | EOL-1/2；FI | EOL；FI | 降级，接受 |
| B10 | **R75 短路；R75 开路（FB 浮空/被拉低）** | FB 恒低/可能浮低 → ALLOW=1 → Q1 不能关断（R75 开路若 FB 浮高则仍工作，但不确定；按致命处理） | EOL-1；FI | EOL-1；R75 1% 0603；AOI | 致命，接受 |
| B10a | R74 开路（Q18 基极仅剩 Q19 集电极） | 正常 BAT TRIP=0 时 Q18 截止、FB=1 → ALLOW=NAND(ARM_SET_N,1) 仍=1；TRIP=1 时 D1.2 拉高 ARM_SET_N、ALLOW=0，锁存仍成立；仅 Q18 反馈失效（FB 恒高，静态 R75 84 µA） | EOL-1/2；FI | EOL；FI | 降级，接受 |
| B11 | **R57 短路** | ARM_SET_N 恒低 → D1 无法抬高 → ALLOW=1 → Q1 不能关断；初态 cut 失效 | EOL-1/3；FI | EOL；FI | 致命，接受 |
| B12 | R57 开路 | ARM_SET_N 浮空/漏电；初态/释放可能异常；TRIP 仍可经 D1.2 抬高（若 D1.2 好），cutoff 可能仍动作 | EOL-3；FI；T | EOL；FI | 降级/安全，接受 |
| B13 | **Q8 D-S 短路** | AO_GATE 被持续拉低 → Q1 恒导通，cutoff 失效 | EOL-1；FI | EOL-1；Q8 2N7002LT1G 60 V/115 mA，电流 <0.3 mA；AOI | 致命，接受 |
| B14 | Q8 G-S 开路；R93 开路 | Q8 不能拉低 AO_GATE → Q1 永远不能导通（无输出）；不危险 | EOL-3/上电；FI | EOL；FI | 安全（无输出），接受 |
| B14a | Q8 G-D 短路（栅漏短接，二极管接法） | ALLOW 低（cutoff）时 Q8 仍截止、R5 可拉高 AO_GATE → 仍可关断；ALLOW 高时 Q8 与 U5 输出/R5 争夺，AO_GATE 被钳在阈值附近、Q1 半导通/发热，U5 输出可能过流；若 U5 被损坏可演变为 C3（ALLOW 恒高） | FI；EOL 正常 BAT 5V 跌落/温升；U5 输出电流 | FI；U5 输出限流/温升；R93 47 kΩ 限流后争夺电流 <1 mA（但 ALLOW 为推挽输出，短路电流需确认）；EOL 正常 5V/温升 | 降级/潜在致命，FI 后接受 |
| B15 | **R5 开路** | AO_GATE 失去上拉（Q1 关断时栅极浮空）→ Q1 可能保持导通；cutoff 失效/默认关断失效 | EOL-1；FI | EOL-1；R5 1% 0603；AOI | 致命，接受 |
| B16 | R5 短路 | AO_GATE 恒 B+ → Q1 永远关断（无输出） | 上电/EOL-3 | EOL | 安全（无输出），接受 |
| B17 | **Q1 D-S 短路** | B+→BAT_SW 直通；cutoff 与模式隔离均失效，电池可经两路 Buck 持续放电 | EOL-1（BAT_SW/5V 仍高）；FI | EOL-1；Q1 软启动限应力（§4）；AOI；BMS | 致命，接受 |
| B18 | Q1 G-S 短路/开路；Q1 开路 | Q1 不能导通（无输出） | 上电/EOL | EOL | 安全（无输出），接受 |
| B19 | R93 短路 | 软启动失效（C77 仍在），Q8 峰值/开通浪涌上升；cutoff 仍可动作 | 上电浪涌抽测；FI | 软启动 C77 仍在；Q1 SOA/浪涌抽测 | 热/应力，接受/测试 |
| B20 | Q29 D-S 短路；R97 短路/开路 | Q29 D-S 短路：Q1 导通时 R97 持续承受 B+（8.4 V/470 Ω=17.9 mA，P≈0.15 W，0805 0.125 W 过额定）；BAT_SW 被持续拉低，可能影响 U2/U3 输入；不直接失去 cutoff。Q29 开路/R97 开路：主动放电失效，模式切换清锁存变慢/不确定 | 上电电流/温升；FI；EOL 模式清除 | 建议 R97 升 1206 0.25 W（§6）；Q29/R97 故障注入；模式清除测试 | 热/应力，接受/测试 |

#### C. U5 自身与供电

| # | 失效点/模式 | 对 cutoff 的后果 | 可检测性 | 缓解/验证 | 结论 |
|---:|---|---|---|---|---|
| C1 | U5 门1 输出恒高（CUT_SET_N=1）；门2/3 锁存不能置位 | TRIP 永不置位 → Q1 不能关断 | EOL-1；FI | EOL-1；FI | 致命，接受 |
| C2 | U5 门1 输出恒低；门2/3 锁存恒置位 | TRIP 恒 1 → Q1 关断（误跳/无输出） | EOL-1 前 6.8 V 保持；FI | EOL | 安全（误跳），接受 |
| C3 | U5 门4 输出恒高（ALLOW=1） | Q8 恒导通 → Q1 恒导通，cutoff 失效 | EOL-1；FI | EOL-1；FI | 致命，接受 |
| C4 | U5 门4 输出恒低（ALLOW=0） | Q1 恒关断（无输出） | 上电/EOL | EOL | 安全（无输出），接受 |
| C5 | U5 VCC 开路 | U5 失电；R58 100k 将 ALLOW 拉低 → Q8 关断 → Q1 关断（无输出）；TRIP 定义不确定 | 上电/EOL | EOL；AOI | 安全（无输出），接受 |
| C6 | U5 GND 开路 | 输出可能不确定（经 ESD/衬底）；可能 ALLOW 高/低 | 上电/EOL；AOI | EOL；AOI/X-ray | 不确定，接受/装配控制 |
| C7 | U5 电源/输入漏电（高温高湿） | CUT_RC 1.5 MΩ 节点漏电影响延时/翻转；ARM_SET_N/FB 100 k–1 M 高阻节点漏电影响阈值 | T；EOL 延时 | C76 本地去耦；三防/清洗；R57/R75/R100 维持 1%/0603；高低温样机 | 降级/致命（极端），接受/测试 |
| C8 | CUT_UV_N/Q30 基极网络（R101/R102/R103） | R101 开路：CUT_UV_N 浮低 → Q30 截止 → 误跳；R102 开路/R103 短路：Q30 截止 → 误跳；R103 开路：UV 时 CUT_UV_N 低仍可关断 Q30，影响小 | EOL-1/6.8 V；FI | EOL；FI | 安全（误跳）为主，接受 |

> **FMEA 结论**：真正使 cutoff 不动作/不锁存的单点集中在：U4 OUTA/UV 路径、Q30、C63/R104、U5 门1/锁存/门4、D1.3/D1.2/D1.1 短路、R76/Q19 开路、Q18 C-E 短路、R75、R57 短路、Q8 D-S、R5、Q1 D-S；共 17+ 项。任一发生即可能使电池持续放电至 BMS 阈值；**没有一项可由现有电路自恢复或在线自检**。

### 2.3 路径选择：推荐正式风险接受

**推荐：路径 B（正式风险接受）+ 强制 EOL/故障注入 + BMS 兜底；不增加第二独立通道。**

理由（权衡）：

1. **全冗余的代价与复杂度**：要让“任一单点失效仍能 cutoff”，必须增加第二路独立检测（第二颗 TPS3700 或比较器）+ 第二 RC 延时 + 第二锁存 + 与 Q1 串联的第二高边开关（或独立拉高 AO_GATE 的冗余关断）。**具体（若甲方坚持）**：U12=TPS3700DDCR（SOT-23-6，VDD=V_CUT），独立 0.1% 三电阻分压（6.40 V 跳闸）→ OUTA 开漏 + R/C（1.5 MΩ/1 µF，1–2 s）→ U18=CD4093 门1 反相 + 门2/3 SR 锁存（TRIP2，独立于 U5）→ 驱动 **Q32=FDS4435BZ（SO-8）串联在 B+ 与 Q1 源极之间**：Q32 源极=B+、漏极=Q1 源极、栅极经 100 kΩ 上拉 B+（默认关断），NPN/N-MOS 把栅极拉低才导通；Q32 体二极管方向须阻断 B+→Q1 源；第二通道还应有自己的 SW3 复位或 USB/OFF 清除。**成本**：1×SOT-23-6 + 1×SOIC-14 + 1×SO-8 + 约 10 个 0603 阻容（含 0.1% 分压/第二 RC/下拉/门极驱动），面积约 40–50 mm²，BAT 静态 +0.05–0.1 mA（U12 13 µA + 分压 ~6 µA + 第二 CD4093 静态）+ 第二串联 P-MOS 的 RDS 压降；**复杂度/风险**：新增一条可能误跳/误关断的路径（飞行中误关断同样危险），且 Q32 自身 D-S 短路仍是单点（除非再做第三级）；本板 30×50、现有 290 个位号，没有经过验证的余量；+2–3 周验证。**本轮不采用**，仅作为“不接受单点风险”时的备选。
2. **现有失效概率低**：所有 cutoff 链器件工作在额定值很低的比例（见 §2.4），无热/过压/过流应力；失效以随机/装配缺陷为主，100% EOL 可筛出测试时存在的缺陷。
3. **BMS 为最后一级保护**：需求 BAT-05 明确 BMS 是最后一级；BAT-01 绝对最低 6.0 V。单点失效的后果是 5V 两路继续带电、电池过放到 BMS 过放阈值（常见 2.4–3.0 V/节，即 4.8–6.0 V），不是立即起火；但可能损伤电池，且违反“6.0 V 绝对最低”的保证。**这是本接受的核心残余风险，必须由甲方书面知情**。
4. **EOL 的强筛选**：6.30 V 跳闸 + 6.80 V 保持/复位测试可直接检出上述致命项中“测试时已存在”的全部（A1/A3/A4/A8、B1/B2/B3/B6/B8/B10/B11/B13/B15/B17、C1/C3）；A5（漏电/偏压）和 B20（Q29/R97）另用抽测/波形覆盖。
5. **低成本加固已纳入**：C63 50 V 0805、C76 本地去耦、Q1 软启动、U6 EN_SV 使能（后两者不直接修复 cutoff 单点，但分别消除浪涌/反灌新风险）。这些都是“防止新增失效”，不宣称冗余。

**不推荐的路径 A（全冗余）**：若甲方拒绝接受单点风险，建议的最小方案是第二颗 TPS3700 + 第二 RC + 第二锁存 + 串联 P-MOS（不是简单并两个 Q1）；需重新做 30×50 布局、静态/热/误跳评估；本报告不实施。

### 2.4 接受依据（可写入签核）

- **器件应力**：链上无源件功耗 <1 mW（0603 0.1 W）；D1 BAT54C 30 V/200 mA 用于 8.4 V/≤10 µA；Q18/Q19/Q30 40 V/200 mA 用于 ≤8.4 V/≤100 µA；U5 CD4093B 3–18 V 用于 6.4–8.4 V；U6 SN74AHCT125 4.5–5.5 V；U4 TPS3700 18 V；Q8 2N7002LT1G 60 V/115 mA 用于 8.4 V/≤0.3 mA；Q1 FDS4435BZ 30 V/8.8 A 用于 ≤3.5 A（软启动后）；R5/R57/R75/R76 1% 0603 <1 mW。无过压、过流、热过应力，失效以随机/装配为主。
- **可检测性**：无在线自检；100% EOL 截止功能测试 + 模式/禁充测试；样机故障注入 3–5 台；高低温/湿热抽测；AOI/X-ray。
- **BMS 条件**：确认电池包/1S 保护板过放阈值 ≤6.0 V（建议 4.8–5.4 V）且不会在 6.4 V 正常 cutoff 前动作；BMS 只作最后一级，不承担正常 cutoff。
- **接受范围**：仅 §2.2 的 cutoff 链；不覆盖 Q12/Q11/Q4 禁充单点（§7.2）、SW1/结构互锁（§7.1/7.3）、U6 反灌（§5.4）等，另行签核。
- **限制**：EOL 测试未执行、BMS 阈值未确认、或更换 cutoff 链任一器件/参数/布局，本接受自动失效，需重新 FMEA/验证；不得以本接受替代需求 BAT-07 的 EOL 验证。

### 2.5 签核条款（建议原文）

> **6.4 V cutoff 单点失效风险接受（BAT-07 偏差）**
>
> 1. 乙方已按 `02_safety.md` §2.2 对 6.4 V 硬件 cutoff 链完成单点 FMEA；确认任一单点失效可能导致 6.4 V cutoff 不动作或不锁存，电池可能继续放电至 BMS 过放阈值，低于 BAT-01 的 6.0 V 绝对最低值。
> 2. 乙方已按用户授权接受上述残余风险，不增加第二独立检测/第二串联开关；接受依据为：器件低应力、100% EOL 截止功能测试、样机故障注入、BMS 最后一级保护、以及 30×50/进度约束下的成本-收益。
> 3. 强制条件：① 每块板 100% 执行 §9.2 EOL（6.30 V 跳闸/6.80 V 保持/6.30 V 复位/6.80 V 释放）；② 3–5 台样机按 §9.3 做故障注入并留存记录；③ 电池包/保护板过放阈值文件确认 ≤6.0 V 且不低于正常 cutoff 动作；④ 出货前 AOI/X-ray 与三防/清洗记录。
> 4. 本接受不覆盖：Q12/Q11/Q4 单点禁充、BAT 档 USB 物理互锁、SW1 时序/封装、U6 失电反灌、5V_CORE/OVP 其他区域；分别按本报告 §5/§7 与其他报告关闭。
> 5. 甲方/项目负责人确认已知悉上述后果并同意放行；若甲方要求“单点失效仍保证 cutoff”，则本接受无效，需改硬件冗余并重新评审。
>
> 乙方硬件负责人（签字/日期）：__________（本报告作者按用户授权接受）  
> 甲方/项目负责人（签字/日期）：__________

### 2.6 验证计划（对应 §9.2/§9.3）

- 每块板：EOL 6.30 V/6.80 V/复位/释放 + 模式禁充 + U6 OE；记录 TRIP/ALLOW/AO_GATE/BAT_SW/5V_CORE/V_SERVO/V_CUT/CUT_RC。
- 3–5 台：故障注入 D1 各脚、R76、Q19、Q18、R75、R57、Q8、Q1、R5、C63、R104、Q30、U4 OUTA、U5 门；确认 EOL 能检出所有致命项。
- 高低温/湿热：CUT_RC 漏电、ARM_SET_N/FB 高电平、延时、阈值；−40/+85 °C 与 25 °C/85%RH（或三防前后）。
- BMS/电池：过放阈值、Q1 软启动浪涌不误触发 BMS、cutoff 后残余电流。

---

## 3. Cutoff RC 延时（1–2 s）与 U5 本地去耦

### 3.1 CD4093B 的 Vp 与延时公式

TI CD4093B（SCHS115D）静态特性，条件 b（门1 两个输入 1/2 并接；其余输入接 VDD）的 **V_P（正向触发阈值）**：

| VDD | min | typ | max | Vp/VDD（min/typ/max） |
|---:|---:|---:|---:|---|
| 5 V | 2.6 V | 3.3 V | 4.0 V | 0.52 / 0.66 / 0.80 |
| 10 V | 5.6 V | 7.0 V | 8.2 V | 0.56 / 0.70 / 0.82 |
| 6.4 V（插值） | ≈3.4 V | ≈4.4 V | ≈5.3 V | ≈0.53 / 0.68 / 0.83 |

- 延时：`t = −τ·ln(1 − Vp/VDD)`，`τ = R104·C63_eff`。
- VDD=V_CUT≈6.4 V 时，`t/τ` 典型 1.14、最小 0.76、最大 1.77（按 0.53/0.68/0.83）。
- C63 为 X7R，存在直流偏压降容；25 V 0603 1 µF 在 6.4 V 下有效值可能仅 0.65–0.80 µF（需原厂曲线/实测）；50 V 0805 1 µF 在 6.4 V 下降容明显较小（约 0.85–0.95 µF，仍需确认）。

### 3.2 方案选择与计算

**方案：改 C63 规格，R104 保持 1.5 MΩ；新增 C76 本地去耦。**

- C63：`CL10B105KA8NNNC` 0603 1 µF 25 V X7R ±10%（Samsung）→ **`CL21B105KBFNNNE` 0805 1 µF 50 V X7R ±10%（Samsung，LCSC C28323）**。Footprint `Capacitor_SMD:C_0805_2012Metric`；描述/额定同步。
- R104：保持 `RC0603FR-071M5L` 1.5 MΩ 1% 0603（不换值）。
- 计算（按 C_eff=0.85–0.95 µF，R=1.5 MΩ）：
  - τ = 1.28–1.43 s；
  - Vp 0.53/0.68/0.83 → t = 0.97–2.53 s；典型 1.46–1.63 s；
  - 若 C_eff=0.9 µF（τ=1.35 s）：t_min≈1.02 s、t_typ≈1.54 s、t_max≈2.39 s；
  - 叠加 C ±10%、R ±1%：最坏约 0.9–2.7 s。**单靠 RC 无法在 CD4093 Vp 全离散范围内解析保证 1–2 s**（Vp 比 0.53–0.83 本身即 2.2 倍时间跨度；没有 τ 能同时满足 min≥1 s 与 max≤2 s）。
- 结论：**1–2 s 作为设计目标 + 100% EOL 实测筛选**；EOL 在 25 °C、B+=6.30 V 台阶下测 `t_TRIP`（CUT_RC 上升至 TRIP 置位），接受 1.0–2.0 s（目标 1.2–1.8 s，给全温留余量）；超差板更换 U5（Vp）或 C63/R104 后复测。全温用 −40/+85 °C 样机记录；若客户要求“全温解析保证 1–2 s”，需改比较器+基准定时（未采用，成本见 §3.4）。

**为什么不改成 0603 25 V 保留 + 调 R104**：25 V 0603 的偏压不确定度更大（约 0.65–0.80 µF），虽可把 R104 调到 1.2–1.3 MΩ 让典型值接近 1.3 s，但最坏/批次漂移更差；50 V 0805 把偏压不确定度压到约 10%，代价只是 0805 面积/高度（1.25 mm 高，板面可容纳）。

**替代（仅当客户要求保证）**：用第二颗 TPS3700（或 TLV3691/比较器 + 基准）对 CUT_RC 分压比较，取 0.4 V 基准/0.1% 分压；阈值离散可压到 ±2%，RC 仍决定延时，但可把 Vp 离散消除；估算 +1 SOT-23-6 + 3 电阻 + 10 mm² + 约 15 µA；本报告不实施，因为 EOL 筛选已能满足当前“默认目标”。

### 3.3 U5 本地去耦

- **需要**：U5 是 6.4 V cutoff 安全逻辑 IC；V_CUT 上现有 C44 1 µF/C45 100 nF 在 CUTOFF_UV 区（与 U4 同区），未直接接到 U5.14；U5 的 VDD 走线较长，Q8/Q18 翻转会在 V_CUT 上引起瞬态。CD4093 阈值/锁存对 VDD 噪声敏感，且 `原理图说明.md` 对 U4 有本地去耦、对 U5 无。
- **改法**：新增 **C76 = 100 nF 50 V X7R 0603**（Samsung `CL10B104KB8NNNC`），pin1 接 `V_CUT`（U5.14），pin2 接 `GND`（U5.7）；放在 U5 附近（≤2 mm），先用短宽线到 U5.14，再就近过孔到 GND 平面；不替代 C44/C45，C44/C45 仍在 U4 侧。
- **网络**：C76.1=V_CUT（与 Q31.3/C44.1/C45.1/R104.1 等同网）；C76.2=GND。
- **静态/时序影响**：V_CUT 直接电容由 1.1 µF 增至 1.2 µF；USB/OFF 清锁存经 R99 470 kΩ 的 τ 由约 0.52 s 增至约 0.56 s，仍 <1 s；需在 USB→BAT 快速切换测试中确认。
- **BOM**：C76 加入 100 nF 组（与 03 报告 BOM 合并时按最终组 Qty）；Manufacturer Samsung Electro-Mechanics；若整组已改 0603 50 V X7R，C76 同组。

### 3.4 验证/验收

- EOL：B+=6.30 V 台阶，TP56 TRIP 从低到高的时间；接受 1.0–2.0 s（目标 1.2–1.8 s）；记录 CUT_RC（TP65）波形，确认单调充电、无提前翻转。
- 6.80 V 稳态 >5 s 不误跳；6.30 V 复位后不释放；B+ 缓慢下降（1 mV/s 级）与阶跃两种。
- −40/+85 °C 样机各 3 台：延时、Vp、C63 偏压；若超出 1–2 s，记录并评估是否筛 U5/换 C63。
- 湿热/污染：CUT_RC 节点漏电（清洗/三防前后）、TP65 高阻测试条件。
- U5 去耦：在 U5.14 用短地弹簧测 VDD 纹波/翻转瞬间尖峰；与 C44/C45 同时存在。

---

## 4. Q1 高边开关开通浪涌、软启动与 SOA

### 4.1 无软启动时的估算

- BAT_SW 电容：C5/C6/C12/C13 4×10 µF + C21/C22 2×22 µF + C7/C14/C23 3×100 nF = **84.3 µF 标称**；8.4 V 偏压下 MLCC 有效值约 50–65 µF。
- 储能：`0.5×84.3 µF×8.4² ≈ 2.97 mJ`。
- 现 Q1 栅极仅经 R93=100 Ω（Q8 漏极）拉低，Q1 Ciss≈2.6 nF/Qg≈39 nC（AO4407A 级别），栅极时间常数约 0.26 µs；Q8 导通后 Q1 在 μs 级进入完全导通。
- 峰值电流由 B+ 侧 44.2 µF 电容、MLCC ESR、Q1 R_DS(on)（~16–22 mΩ）、封装/走线电感与电池/BMS 内阻共同限制。按现有参数估算（不是实测）：
  - 若 B+ 侧电容与 Q1 沟道主导，峰值可达 **数十至 >100 A**、持续亚 μs–数 μs；若仅按电池内阻 0.1–0.2 Ω，则约 40–80 A；
  - 简化仿真（B+=8.4 V、Rs=0.15 Ω、Cb=44.2 µF、Cl=84.3 µF、k=10 A/V²、Vth=1.6 V）给出峰值约 **150 A**、t95≈60 µs（实际受 ESR/电感限制，不能当作电路实测；但方向明确）；
  - FDS4435BZ SOA（Fig.12）：8.4 V 下 100 µs 约 30 A、1 ms 约 10 A、10 ms 约 3–4 A；无软启动的亚 μs 脉冲可能超过 100 µs SOA，且可能触发 BMS/造成地弹/EMI。
- **结论**：不加软启动而仅靠“电池/BMS 会限流”不可接受；采用最简栅极 RC 软启动。

### 4.2 最简软启动方案

**改动**：

- **R93**：`100 Ω 1% 0603` → **`47 kΩ 1% 0603`**（`RC0603FR-0747KL`）。仍接 Q8 漏极→AO_GATE，作为 Q1 栅极充电限流。
- **C77**：新增 **100 nF 50 V X7R 0603**（`CL10B104KB8NNNC`），跨接 **AO_GATE（Q1 栅极）–B+（Q1 源极）**，即 Q1 栅-源电容；靠近 Q1（power_main 区）放置，回路短。
- 不加二极管/PNP 分离开通关断路径：关断经 R5 100 kΩ（及 Q15 基极+R6 支路）给 C77 充电，时间常数约 5–10 ms；相对 1–2 s cutoff 延时完全可接受。若后续要求 Q1 更快关断，可在 R5 上并 PNP/二极管辅助，但本轮不需要。

**为什么 R93 不能任意大（关键）**：Q15 是 PNP，发射极 B+、基极经 R6 100 kΩ 接 AO_GATE；Q15 导通时其基极电流（约 50–70 µA）经 R6 注入 AO_GATE，再经 R93 到 Q8。若 R93 过大，该电流在 R93 上形成直流压降，使 AO_GATE 无法降到足够低、Q1 VGS 不足。按 `V_G ≈ (B+ − 0.7 V)×R93/(R6+R93)`（忽略 Q8 Vds）：

| R93 | AO_GATE 终值 @6.4 V | VGS @6.4 V | AO_GATE 终值 @8.4 V | VGS @8.4 V | 评价 |
|---:|---:|---:|---:|---:|---|
| 100 Ω | ≈0.01 V | ≈−6.39 V | ≈0.01 V | ≈−8.39 V | 原值，无软启动 |
| 10 kΩ | ≈0.52 V | ≈−5.88 V | ≈0.70 V | ≈−7.70 V | 栅驱好，但浪涌仍较大 |
| 22 kΩ | ≈1.03 V | ≈−5.37 V | ≈1.42 V | ≈−6.98 V | 可用 |
| **47 kΩ** | **≈1.41 V** | **≈−4.99 V** | **≈1.91 V** | **≈−6.49 V** | **推荐：浪涌最低、栅驱仍足** |
| 100 kΩ | ≈2.27 V | ≈−4.13 V | ≈3.07 V | ≈−5.33 V | VGS 偏低，慢/热，不取 |

> 表中为直流终值近似；仿真含 Q15 基极电流模型，R93=47 kΩ、C77=100 nF 时：峰值≈**2.77 A**，B+ 最低≈**7.99 V**（跌落≈0.41 V），BAT_SW 到 95% 约 **1.66 ms**；R93=22 kΩ 时峰值≈4.4 A、B+ 跌≈0.65 V。**推荐 47 kΩ**。

### 4.3 软启动对时序/驱动的影响

- **开通浪涌**：峰值由 >50 A/亚 μs 降至约 **2.8 A**、持续约 1.7 ms（仅 BAT_SW 电容的仿真；实际受 C77 容差/偏压、Q15、Q1 参数影响，可能 2–4 A）；B+ 跌落约 0.4 V（8.4 V 时），6.4 V 时同量级；在 1.5 s 延时面前不触发 U4 翻转（U4 OUTA 可能瞬时低但 C63 只充 1–2 ms，恢复后 Q30 立即放电）。**叠加 5V_CORE/V_SERVO 两路 Buck 启动负载（约 3–4 A 峰值）时，Q1 总峰值约 5–6 A**，仍低于 FDS4435BZ 8.8 A 与 1 ms SOA（约 10 A@8.4 V），但必须样机实测 B+ 跌落与 BMS 状态。
- **关断速度**：Q8 关断后，R5 100 kΩ（及 Q15/R6 约 100 kΩ 并助）对 C77 充电；Q1 VGS 从导通终值（−5.9 V@8.4 V；最坏按 −8.4 V 计）升到阈值（约 1.6 V）约 **6–9 ms**（仿真上限 9.3 ms，C77=100 nF）；BAT_SW 由负载/Q29 放电，Q29 栅极（AO_GATE）在约 3–5 ms 后导通，R97×84.3 µF≈39.6 ms；cutoff 总关断 <20 ms + 放电，远小于 1–2 s，不改变锁存/延时验收。
- **AO_GATE 驱动**：Q8 峰值电流 = 8.4 V/47 kΩ≈0.18 mA（加上 Q15 基极约 70 µA，合计 <0.3 mA），2N7002LT1G（115 mA）裕量 >300×；R93 峰值功耗 <2 mW；C77 8.4 V/50 V 降额 17%。
- **Q15/R6**：软启动不改变 Q15 的开关逻辑；Q15 基极电流被 R93 限制，Q15 仍饱和，Q13/Q14 驱动不变。
- **Q29/R97**：AO_GATE 上升变慢 → Q29 导通延迟约 3–5 ms；BAT_SW 主动放电略晚，仍 <0.2 s 放至 ~1 V。
- **5V 启动**：BAT 档合闸到 5V_CORE/V_SERVO 建立增加约 1–2 ms；不影响核心板上电/复位（Buck 自身软启动约 1.7 ms 量级）。

### 4.4 Q1（FDS4435BZ）额定/热/SOA 核对

- **选型**：Q1/Q2：AO4407A（DigiKey 标 “Not For New Designs”；`verify before order`）→ **FDS4435BZ**（onsemi，SO-8，−30 V，−8.8 A，RDS(on) max 20 mΩ@−10 V/35 mΩ@−4.5 V，VGS ±25 V，Pd 2.5 W，RθJA 约 50–125 °C/W，LCSC C23931 约 1.4 万库存）。引脚 1–3=S、4=G、5–8=D，与现有 SO-8 符号/占位封装兼容。
- **电流**：按补充单（5V_CORE 触发装置 0.48 A）与 PWR-04/05：B+≥6.8 V 满负载 5V_CORE（核心 1 A+触发 0.48 A≈1.48 A，峰值 1.5–2 A）+ V_SERVO 2 A；总输出约 17.4 W；6.8 V/90% 输入约 **2.8–3.3 A**；8.4 V 约 2.3–2.7 A；6.4–6.8 V 降额（≤1 A 舵机/核心）约 2–2.5 A。FDS4435BZ 8.8 A 额定，余量约 2.7×。
- **RDS(on)**：B+=6.4 V 时 VGS≈−5.0 V，RDS≈23–30 mΩ（25–125 °C）；6.8 V 时 VGS≈−4.85 V，RDS≈25–30 mΩ；8.4 V 时 VGS≈−6.5 V，RDS≈18–24 mΩ。按 3.3 A、30 mΩ 计 P≈0.33 W；RθJA 50 °C/W 时温升约 16 °C；按 125 °C/W 约 41 °C；40 °C 环境至结温约 81 °C，<150 °C。
- **SOA**：软启动峰值 2.8 A/1.7 ms 在 8.4 V 下位于 Fig.12 的 1 ms–10 ms 曲线内（1 ms 约 10 A、10 ms 约 3–4 A），裕量约 1.5–3×；无软启动 50–150 A/亚 μs 会超出 100 µs 曲线，故软启动为必要。
- **栅极**：VGS 最小 −4.99 V（6.4 V）/最大 −6.49 V（8.4 V），在 ±25 V 内；Q1 阈值 max −3 V，过驱动 2–3.5 V；R5 在关断时 VGS=0（默认关）；C77 失效开路时 R93 47 kΩ 仍把 μs 级开通拖到约 85 µs（Ciss 1.8 nF），峰值约 20–30 A，需样机确认 Q1/BMS；C77 短路时 Q1 不能开通（安全）。
- **Q2**：同样 FDS4435BZ；源极=V_SERVO（4.1–6.0 V），栅极由 Q14 拉低（Q15→Q13/Q14），VGS≈−4.1…−6.0 V（不是 Q1 的 −5…−6.5 V）；V_SERVO 2 A 时 P≈0.14–0.18 W（按 RDS 35–45 mΩ@−4…−4.5 V），SOT 热见 Q2 热清单；C77 通过延迟 Q15 使 Q2/Q3 使能也晚 1–2 ms，Buck 软启动仍主导；Q2 需按 −4 V 档 RDS/温升复核。
- **Q1 D-S 短路**：仍为单点（§2 B17），软启动不能解决，按风险接受 + EOL。

### 4.5 验证

- 8.4 V/6.4 V/6.8 V、25 °C/−40 °C/+85 °C 各 3 台：B+、BAT_SW、AO_GATE、Q1 栅极、Q1 漏极电流（分流器/电流探头）、BMS 状态；峰值 <5 A、B+ 跌落 <1 V、无 BMS 动作；Q1 温升。
- 100% EOL 抽测（或 10% 抽测）5V 启动波形；R93/C77 开路/短路故障注入（确认 C77 开路仍有限流、不损坏 Q1）。
- 与 01 报告的 5V_CORE 负载（触发 0.48 A）联合测：BAT 档点亮触发 5 s/可重触发，B+ 跌落、Q1 温升；6.4 V cutoff 时带触发负载/卸载。
- 与 03 报告的 J8/J9、J4–J7 负载联合：BAT 档满负载启动 Q1 不触发 BMS；USB 档不启动 Q1。

---

## 5. U6 PWM 驱动使能逻辑（EN_SV 门控）

### 5.1 问题确认

- 现网表：Q24.1 栅极 = `Net-(Q24-G)` = Q24.1+R90.2+R91.1；R90.1=BAT_SW、R91.2=GND（100 k/100 k 分压）；Q24.2=GND、Q24.3=`Net-(Q24-D)`；R92 10 k 从 `Net-(Q24-D)` 上拉到 5V_CORE；`Net-(Q24-D)` = U6.1/4/10/13（OE，低有效）。
- 结果：BAT_SW 存在（BAT 档）→ Q24 导通 → OE 低 → U6 使能；USB/OFF/cutoff 时 BAT_SW=0 → Q24 截止 → OE 被 R92 拉高 → U6 高阻（正常三态已满足）。
- 缺口：**BAT 档 V_SERVO OVP 锁存（U10）** 时，Q23 把 `EN_SV` 拉低、U3 关断，但 BAT_SW 仍存在、Q24 仍导通、OE 仍低 → U6 仍输出 5 V PWM 到已失电舵机；不满足 SRV-06 的“关断：PWM 低或高阻”。另外若舵机输入有上拉，U6 输出钳位可能向 5V_CORE 反灌（见 §5.4）。
- `EN_SV` 是 U3 的使能（R15 100 k 从 BAT_SW、R16 100 k 到 GND；Q23 集电极拉低；高有效，3.2–4.2 V 正常 BAT）；它天然是“BAT 且 V_SERVO 已使能且无 U10 锁存”的条件，比 BAT_SW 更完整。

### 5.2 精确改法

- **Q24 栅极改由 EN_SV 驱动，不再用 BAT_SW 分压**：
  - **R90**：由 100 kΩ 改 **10 kΩ 1% 0603**（`RC0603FR-0710KL`）；R90.1 由 `BAT_SW` 改接 **`EN_SV`**（在 PWM_DRIVER 区加全局标签 `EN_SV`，跨区到 POWER_SERVO 的 R15.2/R16.1/Q23.3/U3.5）；R90.2 仍接 `Net-(Q24-G)`。
  - **R91**：由 100 kΩ 改 **1 MΩ 1% 0603**（`RC0603FR-071ML`）；R91.1 仍接 `Net-(Q24-G)`、R91.2 仍接 GND，作为 Q24 栅极默认下拉（EN_SV 浮空/开路时 Q24 关断→U6 禁用）。
  - **R92**：保持 10 kΩ 1% 0603，R92.1=`Net-(Q24-D)`（U6_OE），R92.2=5V_CORE；OE 默认高（禁用）。
  - **不删除 R90/R91/R92**；只改 R90 源/值、R91 值；Q24 仍为 SOT-23 N-MOS。
- **Q24 型号**：`2N7002`（onsemi，VGS(th) max 2.5 V）→ **`BSS138LT1G`**（onsemi，SOT-23，50 V/200 mA，VGS(th) 0.5–1.5 V，RDS(on) 5.6 Ω@2.75 V，LCSC C82045）。原因：EN_SV 经 R90/R91 后 Q24 栅压约 3.03–3.98 V（见下），2N7002 的 VGS(th) max 2.5 V 在低温/低 BAT 下余量不足；BSS138 保证导通。
- **EN_SV 负载核算**：原 R15/R16（100 k/100 k）对 BAT_SW 分压，EN_SV=0.5×BAT_SW=3.2–4.2 V。新增 R90+R91=1.01 MΩ 到 GND，与 R16 100 kΩ 并联→约 91.8 kΩ；EN_SV≈0.479×BAT_SW=**3.06–4.02 V**；Q24 栅压≈R91/(R90+R91)×EN_SV≈0.99×EN_SV=**3.03–3.98 V**。U3 EN 阈值（TPS563201 EN 高有效）仍满足；Q24 BSS138 VGS(th) max 1.5 V，过驱动 >1.5 V，RDS 在 3 V 下约 5–6 Ω，Q24 电流 0.5 mA，OE 低电平 <5 mV。
- **U6 OE 极性**：SN74AHCT125 的 1OE–4OE **低有效**；OE=0 使能（输出=输入同相，5 V 域）；OE=1 输出高阻。当前网表 OE 并接 `Net-(Q24-D)` 不变。
- **U6 符号/描述**：建议将 1OE/2OE/3OE/4OE 名称改为 `~{1OE}` 等（或 Description 明确 “OE active-low；OE high=Hi-Z”）；引脚电气类型若改 input 会触发 ERC “输入未驱动”（因 Q24 漏极/R92 为 passive），项目 ERC 有其 Ignore 口径，**不要为了改类型而破坏 0/0**；保持 passive 并在 Description/说明写明低有效与真值表即可。
- **与 03 报告接口改动的关系**：03 报告将 R63/R66/R69/R72 由 100 Ω 改 270 Ω（保护 U6 输出），并加 U16 ESD；本报告只改使能逻辑，两者兼容；若 270 Ω 被采纳，U6 失电反灌电流更低（见 §5.4）。

### 5.3 真值表（改后）

| 工况 | BAT_SW | EN_SV | 5V_CORE | Q24 栅 | Q24 | U6 OE (U6.1/4/10/13) | U6 VCC | U6 输出 | J4–J7 pin1 |
|---|---:|---:|---:|---:|---|---:|---:|---|---|
| BAT 正常（B+ 6.4–8.4 V，无 OVP） | 6.4–8.4 V | 3.06–4.02 V（≈0.48×BAT_SW） | 4.85–5.15 V | 3.03–3.98 V | 导通 | **低（<5 mV）** | 5 V | 使能，跟随 PWM_S1–S4（5 V/0 V） | PWM |
| USB（BAT_SW=0） | 0 | 0（R16 下拉） | 4.5–5.5 V（USB） | 0 | 截止 | **高（R92→5V_CORE）** | 5 V | 高阻 | R64 等 100 k 下拉→低 |
| OFF 无 USB | 0 | 0 | 0 | 0 | 截止 | 0（R92 到 0） | 0 | 未上电高阻 | 低 |
| OFF+USB | 0 | 0 | 5 V（USB） | 0 | 截止 | **高（5 V）** | 5 V | 高阻 | 低 |
| BAT + V_SERVO OVP 锁存（U10） | 6.4–8.4 V | Q23 拉低至约 0.1–0.25 V | 5 V（U2 仍开） | 0.1–0.25 V | 截止 | **高（R92→5 V）** | 5 V | **高阻** | 低 |
| BAT + 5V_CORE OVP 锁存（U11） | 6.4–8.4 V | 3.06–4.02 V（U3 仍开） | 0（U2 关） | 3.03–3.98 V | 导通 | **低（0 V）** | 0（失电） | **未上电高阻** | 低（R64 到 GND） |
| cutoff（BAT，TRIP=1，Q1 关） | 0（BAT_SW 放电） | 0 | 0 | 0 | 截止 | 0 | 0 | 未上电高阻 | 低 |
| U11 锁存清除/模式回 BAT | 恢复 | 恢复 | 恢复 5 V | 恢复 | 导通 | 低 | 5 V | 使能（上电瞬间可能残缺脉冲，测试） | PWM |
| BAT→USB | 0 | 0 | 5 V（USB 随后） | 0 | 截止 | 高 | 5 V | 高阻 | 低 |
| USB→BAT | 上升 | 跟随 BAT_SW 上升 | 5 V→BAT Buck | 上升 | 导通 | 低 | 5 V | 使能；可能残缺脉冲（测试） | PWM |

> 说明：`BAT + V_SERVO OVP` 时 U10 锁存、Q23 拉低 EN_SV，U6 输出立即高阻；V_SERVO 由 U3 关断+负载放电，J4–J7 信号由 100 k 下拉保持低，满足 SRV-06。`BAT + 5V_CORE OVP` 时 U6 失电，输出高阻；EN_SV 仍高（Q24 导通，OE 低）但 U6 VCC=0 不输出；5V_CORE 恢复（清锁存/模式循环）后 U6 立即使能，需测上电瞬间 PWM 状态。

### 5.4 U6 失电高阻、反灌与串阻/钳位

- **失电输出**：SN74AHCT125 在 VCC=0 时输出级无供电，输出高阻；但输出端存在到 VCC 的 ESD/钳位二极管（绝对最大 VO −0.5 V…VCC+0.5 V，钳位电流 ±20 mA）。因此“高阻”不等于“可外部加 5 V 不反灌”。
- **反灌路径**：若实际舵机 PWM 输入内部上拉到舵机 V+（或含输入保护二极管到 V+），当 U6 VCC=0（U11 锁存/cutoff/OFF）而 V_SERVO 仍有电/残压时，可能 `V_SERVO → 舵机上拉 → J4–J7 pin1 → R63 等串阻 → U6 输出钳位 → U6 VCC（5V_CORE）`。
  - 现有 100 Ω：电流约 (5−0.7)/100≈43 mA，超过 ±20 mA 钳位；风险。
  - 若按 03 报告改为 **270 Ω**：约 (5−0.7)/270≈16 mA <20 mA，钳位电流在额定内；但高电平带载能力下降，需按实际舵机输入阻抗确认 VOL/SRV-03。
  - 低电平反灌（V_SERVO 上拉、U6 输出低）：100 Ω/270 Ω 同样限制；U6 输出低时钳位到 GND，电流由舵机 V+ 经上拉/串阻流入 U6 输出，可能超过 IOL 连续 ±25 mA（270 Ω 时约 18 mA，<25 mA）。
- **结论**：**不新增由本报告决定的钳位/串联器件**；保留现有串阻（按 03 报告最终值 100 Ω 或 270 Ω），并在舵机选型时把“PWM 输入不得有到 V+ 的上拉/箝位，或输入高阻、允许 V+=0 时 5 V 信号”作为选型条件。若实际舵机有上拉：
  - 优先按 03 报告用 270 Ω（反灌 ≤16 mA，在 ±20 mA 内）；
  - 或增加 4 路串联肖特基（BAT54，Vf≈0.3 V，高电平降至 4.7 V，需确认舵机 VIH）/在 U6 VCC 串 P-MOS 理想二极管（AO3401A 方案，低 Vf，需额外栅极电阻，防止 5V_CORE→VCC 反向）；不要在未确认舵机前直接加，避免改变 VOL/VIH。
- **测试**：按实际舵机/等效输入网络（含上拉）测 U11 锁存、cutoff、OFF+USB、U6 失电时 J4–J7 pin1 与 5V_CORE 的反灌电流/电压；5V_CORE 不得被抬高/反向供电；V_SERVO 残压、U6 VCC 波形。
- **与 01 报告 5V_CORE OVP 的衔接**：U11 锁存时 5V_CORE=0、U6 VCC=0；若 01 报告改 U11 比较器/基准，EN_5V 语义不变（拉低 U2 EN），本表仍成立；需在 01 的新阈值/锁存时间下复测。

### 5.5 U6 验证/测试点

- EOL：BAT 档 U6 OE<0.3 V；USB/OFF/OFF+USB U6 OE>0.8×5V_CORE；U10 锁存（样机/注入 EN_SV 低）U6 OE>0.8×5V_CORE；U11 锁存时 U6 VCC≈0。
- 样机：U10 锁存、U11 锁存、cutoff、USB→BAT、BAT→USB、OFF→BAT、BAT→OFF；示波器同时抓 EN_SV/U6_OE/PWM_S/PWM_RAW/V_SERVO/J4–J7 pin1；重点看残缺脉冲（50 Hz 相位多采）。
- TP：现有 TP84–87（PWM_S）、TP88–91（连接器侧）；U6_OE/Q24 栅无 TP，可用 U6 pin1/4/10/13 或 Q24 引脚探。若合并后允许新增 TP，建议 TP96（U6_OE）、TP97（EN_SV），但 TP95–98 曾被甲方明确删除，**本轮不强制加 TP**，以探针/夹具测试为准。
- Q24 D-S 短路故障注入：U10 锁存时 U6 仍使能 → EOL U10 锁存测试可检出；接受为单点（§7）。

---

## 6. BOM/额定值/栅极驱动余量

### 6.1 必须修正的 BOM 条目（按基线行号）

| 基线行 | 位号 | 现状（问题） | 改为 | 说明 |
|---:|---|---|---|---|
| 5 | 100 nF 组 | 24 只，`CL10B104KB8NNNC`，Manufacturer `Murata`（错，CL10B 为 Samsung） | 加入 **C76、C77**（Qty 24→26）；Manufacturer **Samsung Electro-Mechanics**；Rating `0603 X7R 100nF 50V` | C76=U5 去耦；C77=Q1 软启动；与 03 报告 BOM 合并时按最终组 |
| 9 | 1 µF 组 | `C33 C44 C56 C63,1uF,CL10B105KA8NNNC,Murata,...,0603 X7R 1uF 25V` | 拆出 C63；本组改为 `C33 C44 C56`（Qty 3）、Manufacturer Samsung、Rating `0603 X7R 1uF 25V`；新增行 **C63**：`CL21B105KBFNNNE`/Samsung/`C_0805_2012Metric`/Qty1/Description `1uF 50V X7R 0805 CUT_RC timing cap`/Rating `0805 X7R 1uF 50V ±10%`/LCSC `C28323` | 降低直流偏压不确定度；C63 仍在 CUTOFF_TIMER_RESET 区 |
| 16 | D1 | MPN `BAT54C`、Manufacturer `Diodes Inc`、Alternate `verify before order`（无完整可订购料号） | MPN `BAT54C-7-F`；Manufacturer `Diodes Incorporated`；Rating `30V 200mA dual Schottky common-cathode SOT-23`；Alternate `BAT54CLT1G (onsemi) or equivalent pin-compatible`；LCSC 补 | 引脚 1/2=阳极、3=共阴不变 |
| 30 | Q1 Q2 | `AO4407A`、Alpha & Omega、Alternate verify；**NRND** | MPN **`FDS4435BZ`**；Manufacturer `onsemi`；Footprint 仍 `SOIC-8_3.9x4.9mm_P1.27mm`；Rating `P-MOS -30V -8.8A 20mOhm@-10V SO-8, VGS ±25V, Pd 2.5W`；Alternate `AO4407A (NRND, only if stock verified) / FDS4435BZ-F085`；LCSC `C23931` | Q1 高边/Q2 舵机高边；引脚兼容；需热/浪涌验证 |
| 31/55 | Q3/Q31 | `AO3401A`、Alternate verify（无二供） | 保留 `AO3401A`；Rating `P-MOS -30V -4A SOT-23`；Alternate `DMP3099L-7 (Diodes, verify RDS/current) or equivalent`；LCSC 补 | Q3 5V_CORE 1–1.5 A 热核算；Q31 栅 VGS −8.4 V/±12 V 余量 3.6 V |
| 35–39,53 | Q8/Q9/Q10/Q11/Q12/Q13/Q14/Q29 | MPN `2N7002`（不完整）、Rating `60V 300mA`（onsemi 2N7002 实为 **115 mA**） | MPN **`2N7002LT1G`**；Manufacturer onsemi；Rating `N-MOS 60V 115mA 7.5Ohm@10V SOT-23, VGS(th) max 2.5V`；Alternate `2N7002K (60V/300mA, verify)`；LCSC `C16338` | 额定值纠正；Q8 软启动后电流 <0.3 mA；Q29 17.9 mA；均安全 |
| 48 | Q24 | MPN `2N7002`、Rating `60V 300mA`；栅压 3.2–4.2 V 余量不足 | MPN **`BSS138LT1G`**；Manufacturer onsemi；Rating `N-MOS 50V 200mA SOT-23, VGS(th) 0.5–1.5V, RDS 5.6Ohm@2.75V`；Alternate `BSS138-7-F (Diodes)`；LCSC `C82045` | EN_SV 栅压 3.03–3.98 V；Q24 0.5 mA |
| 97 | R90 | 100 kΩ，R90.1=BAT_SW | **10 kΩ 1% 0603 `RC0603FR-0710KL`**；R90.1=**EN_SV**；R90.2=Net-(Q24-G)；Description `10k 1% EN_SV -> Q24 gate series` | 与 R91 组成 10 k/1 M 分压/限流；不删除 |
| 98 | R91 | 100 kΩ，Q24 栅→GND | **1 MΩ 1% 0603 `RC0603FR-071ML`**；Description `1M 1% Q24 gate pull-down (default off)` | 默认关断；EN_SV 浮空时安全 |
| 99 | R92 | 10 kΩ，Q24 漏→5V_CORE | 保持 10 kΩ；Description 明确 `U6_OE pull-up; OE high=Hi-Z; U6 enabled only EN_SV high & Q24 on` | 不删除 |
| 100 | R93 | 100 Ω 1% 0603；Description “limits Q8 peak <100 mA” | **47 kΩ 1% 0603 `RC0603FR-0747KL`**；Description `47k 1% Q8 drain series; with C77 100nF Q1 soft-start; Q15 base ~70uA sets AO_GATE ~1.4-1.9V` | Q8 峰值 <0.3 mA；软启动 |
| 101 | R97 | 0805 0.125 W；Alternate `same value/tolerance 0603`（错） | Alternate 改 `same value/tolerance 0805 0.125W`；**建议升级为 1206 0.25 W `RC1206FR-07470RL`**（Q29 D-S 短路时 0.15 W 连续超过 0805 0.125 W）；若保持 0805，需在说明中记录该故障工况短时过载接受 | 与 03 报告的 R97 行合并时择一；不强制 1206 但推荐 |
| 108 | SW1 | `SK-23D02`/`Generic`/占位封装/LCSC 待核 | **`JS203011SCQN`/`C&K`/`Switch_Slide:SW_JS203011SCQN`/LCSC `C2799350`**；Rating/Alternate 见 §1.5 | 删除旧占位封装 |
| 12/13/5/9/其他 | C58/C59/CL10B/CL21B 组 | Manufacturer 写 Murata（CL* 实为 Samsung） | 全表 CL10B/CL21B 行 Manufacturer 改 **Samsung Electro-Mechanics**；或换真正 Murata GRM 料并同步 MPN | 系统性 BOM 错误；与 03 报告合并 |
| 110 | TP 组 | TP 行 Rating/Description 通用；TP95–98 已删 | 无需为本报告新增 TP；若 03 报告加 TP92–95，按合并表；保持“Test point”与网络映射说明 | 本报告不改变 TP 总数 |

> **不改变但需确认的条目**：Q15/Q17/Q25/Q27 `MMBT3906LT1G`（40 V/200 mA，LCSC 仍待核）；Q18/Q19/Q21/Q23/Q26/Q28/Q30 `MMBT3904LT1G`（40 V/200 mA）；U5 `CD4093BDR`；U6 `SN74AHCT125DR`；U4 `TPS3700DDCR`；R5/R57/R75/R76/R74/R58 1% 0603 值不变。上述料号本身额定足够，LCSC/Alternate 需采购补齐（不列为“必须改值”）。

### 6.2 栅极驱动/额定余量

| 器件 | 工作点 | 额定/驱动 | 余量/结论 |
|---|---|---|---|
| Q1 FDS4435BZ | VDS ≤8.4 V；ID ≤3.3 A；VGS −5.0…−6.5 V | −30 V、−8.8 A、VGS ±25 V、RDS 20 mΩ@−10 V/35 mΩ@−4.5 V | VDS 28%，ID 38%，VGS 26%；RDS/热见 §4.4；**满足** |
| Q2 FDS4435BZ | VDS ≤6.0 V；ID ≤2 A；VGS −4.1…−6.0 V（源=V_SERVO） | 同上 | 电流 23%；RDS 35–45 mΩ@−4…−4.5 V，P 0.14–0.18 W；**需热实测** |
| Q3 AO3401A | VDS ≤5.15 V；ID 1–1.5 A；VGS 0/−5 V | −30 V、−4 A、±12 V、RDS 65 mΩ@−4.5 V | 电流 25–38%；P 0.11–0.15 W；SOT-23 热需铜箔/实测（非本报告主改） |
| Q31 AO3401A | VDS ≤8.4 V；ID <0.5 mA；VGS −8.4 V（BAT） | −30 V、−4 A、±12 V | VGS 余量 3.6 V；建议样机测 B+ 热插拔瞬态；无 TVS 为甲方取舍 |
| Q8 2N7002LT1G | VDS ≤8.4 V；ID ≤0.3 mA（含 Q15 基极）；VGS 0–6.4 V | 60 V、115 mA、VGS ±20 V、RDS 7.5 Ω@10 V | 电流 0.26%；**满足** |
| Q9/Q10/Q11/Q12/Q13/Q14/Q29 2N7002LT1G | VDS ≤8.4 V；ID ≤18 mA（Q29 最坏） | 60 V、115 mA | 满足；Q29 17.9 mA/16% |
| Q24 BSS138LT1G | VDS ≤5 V；ID 0.5 mA；VGS 3.03–3.98 V | 50 V、200 mA、VGS(th) 0.5–1.5 V、RDS 5.6 Ω@2.75 V | 过驱动 >1.5 V；**满足**（原 2N7002 不满足低栅压保证） |
| Q15/Q17 MMBT3906LT1G | VCE ≤8.4 V；IC ≤0.1 mA | 40 V、200 mA | 满足；Q15 强迫 β≈1.1 需低 hFE 实测（01/其他报告已列） |
| Q18/Q19/Q30 MMBT3904LT1G | VCE ≤8.4 V；IC ≤0.1 mA | 40 V、200 mA | 满足；高低温漏电/饱和需实测 |
| Q21/Q23/Q26/Q28 MMBT3904LT1G | VCE ≤8.4 V；IC ≤0.2 mA | 40 V、200 mA | 满足 |
| D1 BAT54C-7-F | VR ≤8.4 V；IF ≤10 µA | 30 V、200 mA | 满足 |
| U5 CD4093BDR | VDD 6.4–8.4 V；输入 ≤VDD；输出电流 µA | 3–18 V | 满足；C76 本地去耦 |
| U6 SN74AHCT125DR | VCC 4.5–5.15 V；输入 3.3 V；输出 100 Ω/270 Ω+高阻 | 4.5–5.5 V 推荐、7 V 绝对 | 满足；5V_CORE OVP 上限按 01 报告 ≤5.5 V；反灌见 §5.4 |
| SW1 JS203011SCQN | 8.4 V/≤1 mA | 0.1 A@30 VDC / 0.3 A@6 VDC；−40…+85 °C | 满足（30 V 档）；来料/时序抽测 |

### 6.3 其他 BOM 一致性（不属安全链主改）

- `R63/R66/R69/R72` 100 Ω 1206 的 Rating/Alternate 写 0603 0.1 W（03 报告已改 270 Ω/1206 0.25 W）；`R97` Alternate 写 0603（本报告 §6.1）；`C58/C59`/CL* Manufacturer；`R63` 短路保护等见 03 报告。**这些不改变本报告安全链结论**。
- 采购：所有 `LCSC=待核（采购前补）` 的安全链行（Q1/Q2、Q18/Q19、Q30、Q8、Q24、D1、SW1、U5、C63、C76/C77 等）必须在投板前补；本报告已给主要 LCSC；未给的按同封装/同额定/同引脚二供确认。
- **BOM 完整可采购**：D-02 要求位号/MPN/厂商/封装/额定/DNP/替代料/LCSC；本报告只关闭安全链相关行，其他行由 03 报告/采购统一收口。

---

## 7. 其他安全相关、必须在 layout 前关闭/确认的事项

| # | 事项 | 分类 | 结论/建议 | 接受/验证 |
|---:|---|---|---|---|
| 1 | SW1 第二极（AO_SRC）未核实 | **改硬件（已选料）+ 样件确认** | C&K JS203011SCQN COM=3/7；a=BAT 7-8 接 GND、b=USB 7-6 NC、c=OFF 7-5 NC；按 §1.4 改符号/网表/封装 | 按 §1.6 逐档测；不依赖旧 SK-23D02 假设 |
| 2 | BAT 档 USB 物理互锁/挡盖 | **结构/3D 必做 + 样机测试（不能仅文档/电子）** | PWR-02 明确不接受仅电子检测/用户记忆；必须做到：BAT 档 Type-C 插头物理不能插入；USB 档带线不能切到 BAT（或切换瞬态不形成双 5V）；与 SW1 拨柄联动挡片/滑盖；3D 夹紧件设计 | 3D/结构报告 + “BAT 强行插 USB”“USB 带线切 BAT”“USB 拔插/模式切换”实测；5V_CORE/VBUS 不得同时有源。**未完成前不得签核/量产**；不得以风险接受替代 |
| 3 | SW1 切换时序（BBM/MBB） | **样件测试 + 可能改料** | JS 数据表未明确；DigiKey 系列列 BBM；来料抽测 a↔b/b↔c 是否短接相邻掷端。若 MBB：BAT→USB 过渡可能同时拉低 BAT_N/USB_N（Q31 通+Q12 截止→充电器短暂使能）；评估瞬态，必要时改非短路料或调整结构 | 样机测 3-1/3-2/3-4、7-5/7-6/7-8 过渡；记录；若不合格换料/重评 |
| 4 | Q12/Q11/Q4 单点禁充（Q12 开路/栅极丢失、Q11 D-S 短路、Q4 D-S 短路） | **风险接受 + EOL 全模式禁充测试**（可选硬件加固不充分） | 失效后果：USB_EN 被 R4 470 k 拉高→Q11/Q4 导通→CHG_VIN 接 5V_CORE：BAT 档电池→Q1→U2→Q4→MP2672→电池形成升压环路（净放电+发热）；OFF+USB 档 USB 5V→充电器（违反 OFF 禁充）；OFF 无 USB 5V_CORE=0 安全。Q11/Q4 短路同理；Q12 短路/栅极常高则“不充电”（安全）。**不增加第二串联 P-MOS/三管冗余**；理由与 cutoff 相同（低应力、EOL 可筛、BMS/充电器自身保护、面积/进度） | 100% EOL：BAT 档 CHG_VIN<0.1 V/U1 无充电电流；OFF+USB（B+=0）CHG_VIN<0.1 V；USB 档 CHG_VIN≈5V_CORE 且充电电流>0；OFF 无 USB CHG_VIN=0。3–5 台故障注入 Q12/Q11/Q4。可选 Q32 并联只覆盖 Q12 开路，不覆盖 Q11/Q4，**不推荐单独加**；若客户要求冗余需第二串联开关+独立驱动，另行评审/签核 |
| 5 | Cutoff 单点 | **风险接受 + EOL/FI** | §2 | 见 §2.5/§9 |
| 6 | Q1 开通浪涌/软启动 | **改硬件** | R93 47 kΩ+C77 100 nF；见 §4 | B+ 跌落/峰值/BMS/SOA 实测 |
| 7 | U6 OE / V_SERVO OVP 关断 | **改硬件** | EN_SV→Q24；见 §5 | U10/U11/cutoff/模式切换实测 |
| 8 | U6 失电反灌/舵机输入上拉 | **选型条件 + 样机测试 + 条件性钳位** | 见 §5.4；选舵机时确认 PWM 输入无到 V+ 上拉或允许 V+=0 时 5 V；若 03 的 270 Ω 采纳，反灌 ≤16 mA 在钳位内；否则需 4 路 BAT54/P-MOS 理想二极管 | 实际舵机/等效网络测 U11 锁存、cutoff、OFF 时 5V_CORE 反灌；5V_CORE 不被抬升 |
| 9 | Cutoff 后残余电池电流（约 0.15–0.2 mA） | **文档/验收口径 + 实测** | 锁存必须由 V_CUT（Q31 从 B+）供电；5V 两路关闭但 V_CUT 域 U4/U5/R99/R100/R101/R104/R75 等仍耗 ~0.15–0.2 mA；无法做到“零放电”。需求“切两路后电池不再放电”应改为“5V_CORE 与 5V_SERVO 两路关断；锁存逻辑残余 ≤0.25 mA（实测），锁存保持到 USB/OFF/SW3”；说明 §5/§12 补实测 | 25 °C/高低温测 B+ 电流、V_CUT、锁存保持；550 mAh 下 0.2 mA 理论 >2500 h，但不可长期存放；写入需求/说明/测试判据 |
| 10 | SW3 复位条件（欠压时无效） | **文档/实测 + 接受** | SW3 仅当 CUT_UV_N 高（B+ 约 >6.49 V）能清 TRIP；清后还需 B+ >约 6.65 V（CUT_GOOD_N 低）才能解除 cut；B+ 6.4–6.65 V 时复位无效/保持 cut。与旧说明“SW2 欠压时无效”一致；写入说明/丝印/测试 | 6.8 V 复位有效；6.3 V 复位无效；6.5 V 复位保持 cut；记录 |
| 11 | V_CUT 清锁存时间/USB/OFF 最短停留 | **文档/实测** | V_CUT 直接电容 C44 1 µF+C45 100 nF+C76 100 nF=1.2 µF，经 R99 470 kΩ τ≈0.56 s；U5 掉电复位需 V_CUT 降到约 3 V 以下（约 0.6 s），并考虑 U4 UVLO 1.7 V；USB/OFF 停留 <~0.6 s 可能不清锁存；说明/测试规定最短停留（建议 ≥1 s）并实测 | 快速 USB→BAT、cutoff 后立即切模式；测 V_CUT/TRIP/ALLOW |
| 12 | TP57/TP65 高阻节点测试 | **测试规程/文档（不改电路）** | TP57 在 1 MΩ ARM_SET_N 节点、TP65 在 1.5 MΩ CUT_RC 节点；1 MΩ/10 MΩ 探头会改变电平/延时（TP65 用 1 MΩ 探头可能永不翻转）。测试规程要求 ≥100 MΩ、低输入电容探头/缓冲；或仅在功能验证时用高阻缓冲；TP 焊盘清洗/三防。BOM TP 描述补网络名/测试条件 | 测试规程评审；样机用高阻探头复测；TP57/TP65 污染前后漏电 |
| 13 | 高阻偏置（R57 1 MΩ、R75/R100 100 kΩ）高温/漏电 | **接受 + 高低温/湿热实测** | 25 °C 余量尚可；高温 BAT54C I_R、MMBT3904 I_CEO、CD4093 输入漏电会增大。保持 R57 1 M/100 k 不变（降低 R100/增大 R57 会增静态/改阈值）；要求 CUT_RC/ARM_SET_N/FB/TP 清洗+三防；样机 −40/+85 °C/湿热测 ARM_SET_N/FB 高电平、6.4/6.65 V 阈值；异常再改 R100 10 k/R75 47 k/R57 10 M 并重算 | 高低温/湿热抽测；若 ARM_SET_N 高电平 <V_IH 或 FB 不足，按说明整改；不预先改值 |
| 14 | U4/TPS3700 最坏迟滞 0.07 V、跳闸 6.264–6.499 V | **已有接受/实测项（非本报告新增）** | cutoff-uv 报告已列；本报告不重复改分压；EOL 跳闸/释放只做 6.30/6.80 功能，阈值分布另按 cutoff-uv 筛选/实测 | 按 cutoff-uv/说明；6.6 V 附近弱电池行为实测 |
| 15 | Q31 栅 VGS 瞬态/无 TVS | **接受 + 样机** | B+ 8.4 V、VGS ±12 V，余量 3.6 V；无输入 TVS/保险是甲方取舍（BAT-06/PWR-07）；电池热插拔/线束电感可能尖峰；样机测 Q31 VGS/B+ 瞬态；若超 ±12 V 需加栅极钳位（5.1 V 稳压/串联电阻） | 样机测；当前不改 |
| 16 | R97/Q29 主动放电 | **建议 R97 1206 0.25 W + 故障注入** | Q29 D-S 短路时 17.9 mA/0.15 W 连续；0805 0.125 W 过额定；建议 1206 0.25 W；Q29/R97 开路时 BAT_SW 放电变慢、模式清锁存不确定；样机测 | 上电/模式切换/故障注入；R97 温升 |
| 17 | 5V_CORE 新增触发装置 2.4 W/0.48 A（补充单） | **Layout/热/预算（跨区）** | 5V_CORE 连续 1 A+0.48 A≈1.48 A、峰值约 2 A；Q1/Q3/U2/L2 热/压降/效率需按 6.8 V 满负载核算；Q1 总电流约 3.3 A（见 §4.4）；5V_CORE 走线/铜箔/过孔按峰值；触发仅在检测运动时 5 s/可重触发；OFF 档 5V_CORE=0（触发不工作） | 01 报告 5V_CORE/热/预算 + layout 载流；样机点亮触发 5 s 测 B+/5V_CORE/温升；cutoff 带触发负载；USB 档触发也可工作（5V_CORE=USB） |
| 18 | 电池直焊（补充单删 J2/J3） | **Layout/装配/测试（跨区）** | 无连接器→电池回路阻抗更低，Q1 无软启动时浪涌更严重（本报告软启动更必要）；PAD 需应力释放/极性丝印/首件逐节测压；B+/B−/BM 测试点保留；EOL 测试用 PAD 或 TP | 03 报告/结构；样机首件测压；Q1 软启动实测 |
| 19 | 4LED/OFF 静态/其他 | **其他报告** | 01/03/led-test 已覆盖；本报告不扩 | — |

> **不扩大范围**：以上仅列“直接安全链/模式开关/U6/Q1/Q12/互锁/高阻节点/EOL”相关；Q3 热、LDO、UART、IMU、连接器防反等由 01/03/其他报告处理。

---

## 8. 需要改原理图/BOM/说明的清单

### 8.1 原理图（`飞镖视觉载板.kicad_sch` + 符号/封装库）

| 项 | 位号/网络 | 修改 |
|---|---|---|
| SW1 符号 | `DartVision:SW_2P3T`（库+内嵌） | pin 1=OFF_A、2=USB_A、3=COM_A、4=BAT_A、5=OFF_B、6=USB_B、7=COM_B、8=BAT_B；pin 类型 passive；补齐 Value/Description/Footprint/MPN/Manufacturer |
| SW1 网表 | SW1.1–.8 | .1=OFF_N、.2=USB_N、.3=GND、.4=BAT_N、.5=NC、.6=NC、.7=AO_SRC、.8=GND；TP4/5/6/7 随网络；移除旧 .7/.8 NC，新增 .5/.6 NC |
| SW1 封装 | `Switch_Slide:SW_2P3T_SK-23D02` | 删除/替换为 `Switch_Slide:SW_JS203011SCQN`（8 pad 1.2×3.0、x=−4/−2/+2/+4、y=±2.5、courtyard、1 脚标记） |
| Q1/Q2 | Q1/Q2、B+/BAT_SW、SV_BUCK/V_SERVO | Value/MPN=FDS4435BZ、Manufacturer=onsemi、Rating/Description；符号/封装不变（1–3 S、4 G、5–8 D） |
| Q1 软启动 | R93、C77、AO_GATE–B+ | R93=47 kΩ；新增 C77=100 nF，C77.1=AO_GATE（Q1.4/Q29.1/R5.1/R6.1/R93.2/TP3.1）、C77.2=B+（Q1 源极/R5.2 等）；靠近 Q1 |
| U6 OE | Q24、R90、R91、R92、EN_SV、U6_OE | R90=10 kΩ，R90.1=EN_SV、R90.2=Q24.1；R91=1 MΩ，Q24.1–GND；R92=10 kΩ，U6_OE–5V_CORE；Q24=BSS138LT1G；PWM_DRIVER 区加 EN_SV 全局标签；U6.1/4/10/13 仍接 U6_OE |
| R104/C63 | CUT_RC | C63=1 µF/50 V 0805（CL21B105KBFNNNE，C_0805_2012Metric）；R104=1.5 MΩ 不变 |
| U5 去耦 | C76、V_CUT、GND | 新增 C76=100 nF 50 V 0603，C76.1=V_CUT（U5.14/Q31.3/C44.1/C45.1/R104.1 等）、C76.2=GND（U5.7）；紧贴 U5.14/U5.7 |
| D1 | D1 | MPN=BAT54C-7-F、Manufacturer=Diodes Incorporated、Rating/Alternate/Description 更新；连接不变（1=CUT_GOOD_N、2=TRIP、3=ARM_SET_N） |
| 2N7002 行 | Q8/Q9/Q10/Q11/Q12/Q13/Q14/Q29 | Value/MPN=2N7002LT1G、Rating 60 V/115 mA；Q8 Description 改软启动；其余描述按实际 |
| SW1 旧封装库 | `Switch_Slide.pretty/SW_2P3T_SK-23D02.kicad_mod` | 删除或移出库；新增 `SW_JS203011SCQN.kicad_mod`；`fp-lib-table` 检查 |
| 符号库 | `DartVision.kicad_sym` + 内嵌 `lib_symbols` | 同步 SW_2P3T、U6 OE 描述、Q1/Q2/ Q24/ D1 属性；保持 `.kicad_sch` 内嵌与库一致 |
| 可选 | U6_OE/EN_SV TP | 建议但不强制新增 TP（若合并后允许，TP96/TP97；因 TP95–98 已删，需甲方同意）；否则探针/夹具测试 |

**改后关键网络（复核用）**：

- `SW1.1=OFF_N`（含 R3.1/C3.2/Q9.1/Q10.1/TP7.1）；`SW1.2=USB_N`（Q12.1/R2.1/R96.1/C2.1/TP6.1）；`SW1.3=GND`；`SW1.4=BAT_N`（R1.1/C1.1/Q31.1/TP5.1）；`SW1.7=AO_SRC`（Q8.2/TP4.1）；`SW1.8=GND`；`SW1.5/6=NC`。
- `EN_SV` 新增 R90.1（并至 U3.5/R15.2/R16.1/Q23.3）；`Net-(Q24-G)`=Q24.1+R90.2+R91.1；`Net-(Q24-D)`=Q24.3+R92.1+U6.1/4/10/13。
- `AO_GATE`=Q1.4+Q29.1+R5.1+R6.1+R93.2+TP3.1+C77.1；`B+` 增 C77.2。
- `CUT_RC`=C63.1+Q30.3+R104.2+TP65.1+U5.1+U5.2；`V_CUT` 增 C76.1；`GND` 增 C76.2。
- `C63` 从 1 µF 组拆出（0805）；C76/C77 入 100 nF 组。

### 8.2 BOM（`飞镖视觉载板_BOM.csv`）

- 按 §6.1 修改；新增 C76/C77 到 100 nF 组（Qty 24→26，最终以 03 合并表为准）；C63 拆行；SW1 行替换；Q1/Q2、Q24、2N7002、D1、R90/R91/R93、R97、C63、C76/C77、SW1 的 MPN/Manufacturer/Footprint/Rating/Alternate/LCSC/Description 同步。
- 删除旧 `SW_2P3T_SK-23D02` 封装库文件；旧封装引用清零。
- 全表 CL10B/CL21B Manufacturer 改 Samsung（或换 Murata 料并同步 MPN）。
- LCSC：SW1 C2799350；Q1/Q2 C23931；Q24 C82045；2N7002LT1G C16338；C63 C28323；D1/Q15/Q18 等补采购；R97 若 1206 则 `RC1206FR-07470RL`。
- DNP：C76/C77/C63 均 N；无新增 DNP。

### 8.3 说明/需求/选型同步

1. **`原理图说明.md`**：
   - §1/§2/§11 统计：若本轮新增 C76/C77（+2）、SW1 换料、C63 拆行，待全板合并后更新 BOM 行数/位号数/TP/IC 统计；不要保留旧“134 行/293 位号/A1”数字。
   - §3/§5：Q1 软启动（R93 47 k/C77 100 nF、峰值/跌落/关断）；Q1 开关注入电流、B+ 跌落、SOA；C77 失效模式；BAT/Q1 静态无新增（R93 47 k 在 Q8 关断时无直流；C77 无直流）。
   - §6.1/§6.2：U6 使能真值表（含 V_SERVO OVP/U11 OVP/cutoff）；EN_SV 门控；R90/R91/R92；Q24 BSS138；U6 失电反灌/舵机输入条件。
   - §8/§9：cutoff 单点 FMEA 结论/接受依据/签核；D1 各模式精确后果（D1.2/D1.1 为锁存/自动重启，D1.3 直接不关断）；SW1 新料真值表/封装/位置；C63 50 V 0805/R104 1.5 M/延时计算/实测范围；C76 去耦；残余 0.2 mA 口径；SW3 欠压无效；TP57/TP65 测试条件。
   - §12：关闭项更新：SW1 从“未核实”改为“JS203011SCQN + 样件验证”；Q1 浪涌/软启动列为已改+实测；U6 OE 列为已改+实测；cutoff 单点从“投板前关闭项”改为“风险接受+EOL+FI（签核）”；Q12 单点改为“风险接受+EOL”；BAT 物理互锁仍为结构必做项。
2. **`飞镖视觉载板_需求单.md`**：
   - 在补充记录/验收条款增加：BAT-07 单点失效风险接受（§2.5 原文/引用）；EOL 100% 截止功能测试；1–2 s 延时按 25 °C EOL 1.0–2.0 s（目标 1.2–1.8 s）+ 全温实测记录；cutoff 后残余 ≤0.25 mA 口径；Q12 禁充单点风险接受；SW1 换料/6.4 V 链不变；BAT 档 USB 物理互锁不可豁免；Q1 软启动；U6 EN_SV 门控；C63 50 V 0805/C76/C77。
   - 不要删除 BAT-07 MUST 原文；以“偏差/接受记录”附加（如项目要求修改正文，须甲方书面）。
3. **`核心IC选型.md`**：
   - cutoff 行：更新 C63 50 V 0805/R104 1.5 M、U5 本地去耦、Q1 软启动、单点风险接受；删除“外部正反馈”旧表述（若仍存）并注明实际为双分压 VIT−/VIT+（cutoff-uv 报告已提）。
   - SW1：从 SK-23D02 改为 JS203011SCQN（SMD/COM=3/7/真值表/30 V 0.1 A）；同步 BOM/说明。
   - U6：EN_SV 门控；Q24 BSS138；U6 OE 低有效。
   - Q1/Q2：FDS4435BZ（AO4407A NRND）；Q1 软启动 R93/C77。
   - 采购：Q1/Q2 FDS4435BZ C23931；SW1 C2799350；Q24 C82045；2N7002LT1G C16338；C63 C28323。
4. **`原理图绘制交接说明.md`**：若本轮不改 label 位置，不需要改 §3；但 SW1/BOM 统计/封装库变更需在交接记录中更新；与 03 报告合并时统一。
5. **`飞镖视觉载板_补充需求单.md` 落实**：J2/J3 删除→PAD（03 报告）；触发 5V 0.48 A→5V_CORE/Q1 热/浪涌/EOL 带载（01/03/layout）；UART 4pin（03）；本报告安全链不变，但 EOL/浪涌/热测试需带触发负载；B+ 直焊降低回路阻抗→软启动更必要（§4.1）。

### 8.4 重新导出/验证

- 改图后：`kicad-cli sch erc`（0 Errors/0 Warnings，检查 4 项 Ignore 口径）、`kicad-cli sch export netlist`、重新导出 PDF/PNG、BOM；逐脚核对 SW1/Q24/U6/R93/C63/C76/C77 与网表。
- 逐项确认旧占位封装/SK-23D02 引用为 0；BOM 位号与原理图一致；C63 0805 与 03 BOM 合并。
- 变更记录/版本号；在 `原理图说明.md` 顶部状态写清本轮改动和残余。

---

## 9. 残余风险与验证计划

### 9.1 残余风险登记

| ID | 风险 | 触发条件 | 后果 | 处置/接受 | 验证 |
|---|---|---|---|---|---|
| R1 | Cutoff 链单点失效 | D1/R76/Q19/Q18/R75/R57/Q8/R5/Q1/U4/Q30/C63/R104/U5 任一失效 | 6.4 V cutoff 不动作/不锁存；电池过放至 BMS 阈值（可能 <6.0 V） | 风险接受（§2.5）；不冗余 | 100% EOL + 3–5 台 FI + 高低温 |
| R2 | Cutoff 延时超出 1–2 s | CD4093 Vp 离散、C63 偏压/容差、U5 批次、温度 | 早跳/晚跳；最坏可能 >2 s 或 <1 s | 接受；C63 50 V 0805 + EOL 延时筛选 | EOL 1.0–2.0 s（目标 1.2–1.8）；−40/+85 °C 抽测 |
| R3 | C63/CUT_RC/ARM/FB 高阻漏电 | 高温/高湿/助焊剂/污染 | 延时变长/不翻转；阈值偏移 | C63 50 V 0805、C76 去耦、清洗+三防、EOL/高低温 | 湿热/污染前后；TP57/65 高阻探头 |
| R4 | Q1 软启动 C77 开路/容量不足 | 焊接/MLCC 裂纹 | R93 仍限流，峰值约 20–30 A（可能超 SOA 100 µs 边界） | 抽样浪涌；C77 50 V 0603 已按 17% 降额（如担心机械裂纹可改 0805，非必须） | 8.4 V 上电峰值/BMS/Q1 温升；C77 开路 FI |
| R5 | Q1 D-S 短路 | 器件/焊接/过应力 | cutoff+模式隔离失效 | 接受（§2）；FDS4435BZ 降额；AOI | 100% EOL 可检出（BAT_SW 仍高）；FI |
| R6 | U6 失电反灌 | 舵机输入上拉至 V+，U6 VCC=0（U11/cutoff/OFF），串阻 100 Ω | 反灌 5V_CORE，钳位 >±20 mA | 选型条件；03 的 270 Ω（≤16 mA）；条件性肖特基/P-MOS | 实际舵机/等效网络；5V_CORE 波形 |
| R7 | Q24 D-S 短路导致 U6 常使能 | 器件/焊接 | U10 OVP 时仍 5 V PWM 到失电舵机 | 接受；EOL U10 锁存；Q24 低应力 | 样机注入 Q24 D-S；U6 OE |
| R8 | Q12/Q11/Q4 单点禁充 | 器件/焊接 | BAT/OFF+USB 充电环路/发热；OFF 禁充失效 | 风险接受；EOL 全模式；不冗余 | EOL 禁充；3–5 台 FI |
| R9 | BAT 档 USB 物理互锁缺失/失效 | 结构未做/挡盖失效 | USB 5V 与 Buck 5V 同时在核心板 VBUS；反灌/损坏 | **不可接受**；结构必做；未完成不得签核 | 3D/结构 + 强行插/带线切换测试 |
| R10 | SW1 时序 MBB/来料脚位不符 | 来料/批次 | 切换瞬态短路/模式错位 | 来料抽测；符号/丝印按实测；必要时换料 | 逐档通断/过渡波形 |
| R11 | Q1 软启动后 6.4 V 档 VGS 不足 | R93 47 k、Q15 基极电流、低温 | Q1 RDS 升高/温升，5V 掉压 | 计算 VGS −4.99 V@6.4 V；FDS4435BZ RDS 35 mΩ@−4.5 V；测 6.4 V 满载/降额 | 6.4 V 满载/降额温升、5V_CORE 纹波 |
| R12 | 残余 0.2 mA 与“电池不再放电”口径冲突 | 验收按字面 | 判定不通过 | 修改验收为“5V 两路关断+锁存残余 ≤0.25 mA”；写入需求/说明 | 测 B+ 电流/锁存保持 |
| R13 | R97 0805 0.125 W 在 Q29 短路下过额定 | Q29 D-S 短路 | R97 发热/阻值漂移/开路 | 建议 1206 0.25 W；若保持 0805 接受故障工况短时 | 故障注入/温升 |
| R14 | 5V_CORE 触发负载使 Q1/Q3/U2 热/压降 | 0.48 A 5 s/可重触发 | 器件过热/5V 跌落 | 01/03/layout 热/预算；Q1 FDS4435BZ 热核算 | 6.8 V 满负载+触发 5 s/重触发；cutoff 带载 |

### 9.2 100% EOL 测试（每块板）

工装：可编程电源模拟 B+（0–9 V，≥5 A），串电流表；USB 5V/3A 源；电子负载/实际舵机/触发负载；测试点 TP1/TP2/TP3/TP10/TP12/TP52/TP53/TP56/TP57/TP61/TP62/TP63/TP65/TP66/TP4/TP5/TP6/TP7；SW1 三档；SW3。

1. **BAT 正常**：B+=8.00 V；SW1=BAT；5 s 后测 5V_CORE=4.85–5.15 V、V_SERVO（5 V 档）4.85–5.15 V、TRIP=低（<0.4 V）、ALLOW=高（>0.9 V_CUT）、AO_GATE<0.3 V、U6_OE<0.3 V、CHG_VIN<0.1 V（禁充）、BAT_SW≈B+（Q1 压降 <0.2 V）。
2. **6.30 V 跳闸**：B+ 由 8.00 V 阶跃/缓降到 6.30 V；记录 t_TRIP（TP65/TP56）1.0–2.0 s（目标 1.2–1.8 s）；2.5 s 后 TRIP>0.8 V_CUT、ALLOW<0.2 V、AO_GATE>0.8 B+、BAT_SW<0.5 V、5V_CORE<0.2 V、V_SERVO<0.2 V；保持 6.30 V 5 s，不得重启。
3. **6.80 V 保持**：B+ 升至 6.80 V，保持 5 s；TRIP 仍高、ALLOW 低、5V 仍关（锁存，不自动重启）。
4. **复位**：B+=6.80 V，按 SW3；TRIP 清 0、ALLOW 高、5V 两路恢复；U6_OE 低。
5. **6.30 V 复位无效**：复位后 B+=6.30 V；按 SW3；保持 3 s，5V 必须关断（TRIP 最终高/ALLOW 低）；不得释放。
6. **USB 模式**：SW1=USB，USB 5V/3A，B+=0（或电池断开）；5V_CORE=4.5–5.5 V；U6_OE>0.8×5V_CORE（高阻）；V_SERVO=0；CHG_VIN≈5V_CORE、充电电流>0；SW1=BAT/ OFF 时 CHG_VIN<0.1 V（禁充）。
7. **OFF+USB、B+=0**：5V_CORE=5 V；CHG_VIN<0.1 V；V_SERVO=0；U6_OE 高；4LED 灭。
8. **OFF 无 USB**：B+=7.4 V（或 8.0）；5V_CORE=0、V_SERVO=0、CHG_VIN=0、B+ 电流 ≤0.1 mA（除 BMS/电路）；4LED 灭。
9. **U6 使能/禁用**（100% 或抽测）：BAT 正常 OE 低；USB/OFF OE 高；样机 U10 锁存 OE 高。
10. **记录**：序列号、t_TRIP、各点电压、B+ 电流、测试员/日期；超差返修/更换 U5/C63/R104 后重测。

### 9.3 样机/故障注入/环境（3–5 台）

- **故障注入**（每台一项或分组，焊接跳线/0 Ω/断开）：
  - D1.1/D1.2/D1.3 开路与 D1.1 短路；R76 开路；Q19 B-E/C-E 开路与 C-E 短路；Q18 C-E 短路；R75 开路/短路；R57 短路；Q8 D-S 短路；R5 开路；Q1 D-S 短路（用 0 Ω 旁路或等效）；C63 短路/开路；R104 开路；Q30 C-E 短路；U4 OUTA 强制高/低；U5 门1/门4 强制；C77 开路；Q24 D-S 短路；Q12 开路；Q11/Q4 D-S 短路。
  - 每项记录：EOL 是否检出（对致命项应失败）、失效表现、剩余电流/温升。
- **环境**：−40/+85 °C 各 3 台：cutoff 阈值/延时/TRIP/ALLOW、ARM_SET_N/FB 高电平、CUT_RC 漏电；85 °C/85%RH 或三防前后（CUT_RC/TP57/TP65 漏电）。
- **模式/互锁**：3D 样件；BAT 档强行插 USB、USB 带线切 BAT、USB 拔插、OFF+USB、B+=0、电池接触不良、模式快速切换（0.1/0.5/1/2 s 停留）；测 5V_CORE/VBUS/CHG_VIN/Q1/EN_SV/U6_OE/PWM_RAW。
- **负载/热**：6.8 V 满负载（舵机 4V/5V 2A、5V_CORE 1A+触发 0.48 A 5 s/可重触发）；6.4–6.8 V 降额；8.4 V 启动；测 Q1/Q2/Q3/U2/L2 温升、5V_CORE 纹波/跌落、BMS 状态、触发点亮；cutoff 带载/卸载。
- **U6 反灌**：实际舵机/等效输入（含上拉）测 U10 锁存/U11 锁存/cutoff/OFF+USB；5V_CORE/ U6 VCC/ J4–J7 pin1 波形；如采用 270 Ω 重复。
- **SW1**：逐档通断、过渡时序、拨动力/3D 夹持；接触电阻（≤70 mΩ 初始）。
- **Q1 软启动**：8.4 V/6.4 V/6.8 V、25/−40/+85 °C；峰值/B+ 跌落/BAT_SW 上升/Q1 栅极/漏极电流/BMS；C77 开路/短路。

### 9.4 文件/签核

- 本报告 §2.5 签核页；§7 第 2 项（BAT 互锁）结构/3D 报告；§7 第 4 项（Q12）风险接受签核。
- EOL 测试规范、故障注入报告、高低温/湿热报告、Q1 浪涌/BMS 报告、U6 反灌/舵机选型确认、SW1 来料报告、3D/装配报告。
- 更新 `原理图说明.md`/`需求单`/`核心IC选型.md`/BOM/PDF/PNG/ERC/网表后，重新独立审阅（至少复核 §1–§8 改动与 EOL 结果）。

---

## 附：主要外部依据

- 溪榜 `XB-SK-23D02-SMD-L` 图纸：<http://www.xbswitch.com/Data/switchsmd/upload/image/20240309/XB-SK-23D02-SMD-L.pdf>（8-pin/外形/焊盘；无脚号/真值表/时序）。
- C&K JS Series 数据表（LCSC 存档）：<https://datasheet.lcsc.com/datasheet/pdf/6b3e64be1d585daee883fec39a25dec7.pdf?productCode=C2799350>；LCSC C2799350：<https://www.lcsc.com/product-detail/C2799350.html>；DigiKey JS203011SCQN：<https://www.digikey.com/en/products/detail/c-k/JS203011SCQN/7056055>。
- C&K OS203011MS1QP1（备用 THT）：C&K OS 系列目录（LCSC/ C&K）；DigiKey CKN9546-ND；Mouser 611-OS203011MS1QP1。
- TI CD4093B 数据表（SCHS115D）：<https://www.ti.com/lit/ds/symlink/cd4093b.pdf>。
- TI TPS3700 数据表（SBVS187G）：<https://www.ti.com/lit/ds/symlink/tps3700.pdf>。
- TI SN74AHCT125 数据表：<https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf>。
- onsemi FDS4435BZ 数据表：<https://www.onsemi.com/download/data-sheet/pdf/fds4435bz-d.pdf>；LCSC C23931。
- onsemi 2N7002LT1G：LCSC C16338；onsemi BSS138LT1G：LCSC C82045。
- Samsung CL21B105KBFNNNE（1 µF/50 V/0805/X7R）：LCSC C28323；C&K JS/OS 数据表、TTI/Mouser 额定说明（0.3 A@6 VDC 或 0.1 A@30 VDC）。
- 项目内：`原理图说明.md`、`核心IC选型.md`、`飞镖视觉载板_需求单.md`、`飞镖视觉载板_补充需求单.md`、逐区审阅报告（cutoff-logic/u5/uv/timer-reset、power-mode/main、pwm-driver/conn）。

---

**报告完。** 本报告只读分析，未修改任何项目文件；所有改图/BOM/说明项需由原理图负责人按 §8 执行并重导 ERC/网表/BOM/PDF/PNG，按 §9 完成 EOL/样机验证后签核。
