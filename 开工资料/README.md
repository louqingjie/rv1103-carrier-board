# 飞镖视觉载板开工资料包

- 项目：RoboMaster 制导飞镖视觉模块载板
- 唯一需求文件：[飞镖视觉载板_需求单.md](../飞镖视觉载板_需求单.md)
- 资料整理日期：2026-12-19
- 适用阶段：原理图设计（含电源/热估算、3D 可行性、IMU 接口/安装、单板与电池形态评估）
- 最新核心 IC 选型：[核心IC选型.md](../核心IC选型.md)
- 原理图绘制交接说明：[原理图绘制交接说明.md](../原理图绘制交接说明.md)（分发给绘制人员时先读；本工作空间不含本载板原理图）
- 嘉立创EDA绘制交接说明：[嘉立创EDA绘制交接说明.md](../嘉立创EDA绘制交接说明.md)（嘉立创EDA专业版实现，与KiCad版并行、互不参考；对应工作空间见另发的嘉立创EDA工作空间包）
- 说明：本目录是开工参考资料；**要求以需求单为准**。资料如与需求单冲突，先按需求单执行，并在冻结前书面提出差异。

## 1. 先读什么

1. 需求单第 0 节（一页结论）和第 2 节（规范性需求）。
2. `评审_需求单可行性.md`：子代理识别的 4 项待澄清点及甲方反馈修正；开工前先看。
3. `01_Luckfox_Pico_Mini/Luckfox-Pico-Mini_Schematic.pdf`、`Luckfox_Pico_Mini_Pinout.webp`、`Luckfox_Pico_Mini.step`。
4. `02_RV1103/Rockchip_RV1103_Datasheet_V1.5-20251212.pdf`、GPIO/PWM/Pinctrl 手册。
5. `03_电源与电池/MP2672_Datasheet.pdf`（2S 升压充电/均衡参考）。
6. `04_IMU/` 两颗 IMU 数据手册。
7. 其余按需查阅；参考设计在 `05_参考设计/`。

**已确认的关键约束（不要自行放宽）：**

- Mini A/B **两种都兼容**；A 无 SPI NAND、需 SD 启动，B 有 128MB NAND。
- 2S；正常截止 **6.4V**，绝对最低 6.0V，存储参考 7.6V；**不需要 3S**。
- 电池按 550mAh 2S 软包计算，具体型号/参数不作硬性规定；电池**只有保护板、无均衡、不带 NTC**，**载板负责 2S 均衡**；必须能接 BM/平衡线。
- 成品 2S 包和两个 1S 保护包串联+中点都兼容；1S 板必须书面确认可串联。
- 舵机 4.0–6.0V 可调；**B+≥6.8V 时 4V/5V 带 2A 满载（6.4–6.8V 降额 ≤1A）；6V 轻载需 B+≥7.8V**；不要 3.7V；四路合计峰值 2A；6.0V 为绝对极限、不保证满负载。
- **2026-12-20 补充裁定**：5V_CORE 故障/过压上限放宽至 **5.5V 绝对**（OVP 目标约 5.35V、过压锁存；USB 档 5V_CORE 不设板级 OVP）；6V 档实际舵机绝对最大耐压须 **≥7V**；J4–J7 统一 **2.54mm ≥3A**。
- 充电经核心板 USB-C，**默认 1A 充电、5V/3A**（5V/2A 仅降档慢充）；BAT/USB/OFF 三模式；充电时舵机轨关闭，不实现边充边驱动。
- **本轮单板**；**PCB 与含核心板/连接器的整体包络都 ≤30×50mm**；无安装孔；用可定制 3D 打印件夹紧；**核心板必须在最上层，BOOT 键面朝上、上方无遮挡，不得夹在两块载板之间**（microSD 朝下载板，取放需开槽/让位验证）。
- 排针/排母取最低高度；可评估“背面贴片排母 + 过孔”；不采用邮票孔直焊。
- IMU 按北理工方案 **BMI088 + ADXL375**，共享 SPI0，Linux 直接读取，不加 MCU。
- 纯硬件 6.4V 低压切断 + 2S 专用 IC 的 4 档 LED（HM1162，Key 常低持续显示）；**HM1162 按原厂参考电路：3 个 LED 脚驱动 4 颗 LED（成对反并联/复用），不是 4 路独立直流输出**；**pin19 ADC 仅作电池电压遥测，不参与保护/4LED**；不装 NTC。
- **第 5 节（待决/阻塞）已删除**；Q1–Q28 的甲方答复记录在需求单附录 D.1。

## 2. 目录与文件

### 01_Luckfox_Pico_Mini/

| 文件 | 内容/用途 |
|---|---|
| `Luckfox-Pico-Mini_Schematic.pdf` | 官方 Pico Mini 原理图 PDF（Altium 输出，2023-11-20） |
| `Luckfox_Pico_Mini.step` | 官方 3D STEP 模型；A/B 机械通用 |
| `Luckfox_Pico_Mini.dwg` | 官方 CAD DWG |
| `Luckfox_Pico_Mini_Pinout.webp` | 官方引脚图（排针/PWM/SARADC/GPIO 复用） |
| `核心板22pin_IO分配_标注.png` | 官方图裁切后加注的本载板逐脚分配图；配套 [核对表](../核心板22pin_IO分配核对.md) |
| `Wiki_ADC.html` | 官方 ADC 使用说明（0–1.8V、IIO、pin19/20；pin19 仅作 BAT_SW 遥测、pin20 NC） |
| `Wiki_PWM.html` | 官方 PWM 说明（默认 PWM10_1/PWM11_1 等） |
| `Wiki_Pinout.html` | 官方外设/引脚入口页 |
| `Wiki_Power_FAQ.html` | 官方供电 FAQ（VBUS/VSYS 电压范围/供电建议） |
| `Wiki_GPIO.html`、`Wiki_UART.html` | 官方 GPIO/UART 使用说明 |
| `Wiki_SD.html` | 官方 microSD 使用说明 |
| `Wiki_CSI_Camera.html` | 官方 CSI 相机文档入口 |
| `Wiki_Downloads.html` | 官方资料下载入口 |
| `Luckfox_Product_Page.html` | 官方 Mini A 产品页快照（A/B 差异以规格书/Q1 为准） |

### 02_RV1103/

| 文件 | 内容/用途 |
|---|---|
| `Rockchip_RV1103_Datasheet_V1.5-20251212.pdf` | RV1103 数据手册（封装、引脚、电气、接口能力） |
| `Rockchip_RV1103_User_Manual_GPIO.pdf` | RV1103 GPIO 用户手册 |
| `Rockchip_Developer_Guide_Linux_PWM_CN.pdf` | Linux PWM 开发指南 |
| `Rockchip_Developer_Guide_Linux_Pinctrl_CN.pdf` | Pinctrl/引脚复用指南 |
| `Rockchip_Developer_Guide_Linux_SARADC_CN.pdf` | SARADC 开发指南（参考；pin19 仅作电池遥测） |
| `Rockchip_Developer_Guide_USB_CN.pdf` | USB 开发指南（Type-C/枚举/烧录参考） |
| `Rockchip_Developer_Guide_UART_CN.pdf`、`Rockchip_Developer_Guide_I2C_CN.pdf` | UART/I2C 开发指南（调试/备选接口参考） |
| `Rockchip_Developer_Guide_Linux_Flash_Open_Source_Solution_CN.pdf` | 启动/烧录/Flash 方案 |
| `Rockchip_Developer_Guide_SDMMC_SDIO_eMMC_CN.pdf` | SD/eMMC 接口指南 |
| `Rockchip_Quick_Start_Linux_IPC_SDK_CN.pdf` | Linux IPC SDK 快速开始 |
| `Rockchip_RV1106_RV1103_Developer_Guide_Linux_IPC_Sample_CN.pdf` | RV1106/RV1103 IPC 示例 |
| `Rockchip_RV1106_RV1103_Developer_Guide_Linux_System_Optimization_CN.pdf` | RV1106/RV1103 系统优化 |
| `RV1103_Product_Page.html` | 瑞芯微 RV1103 产品页快照 |

> **未包含 TRM：** 官方资料仓库没有 RV1103 完整 Technical Reference Manual；公开资料以数据手册 + Linux BSP/GPIO/PWM/Pinctrl 指南为主。若设计确需寄存器级 TRM，请向 Luckfox/Rockchip 渠道申请。不要把 RV1106 或 RV1103B 的文档直接当作 RV1103。

### 03_电源与电池/

| 文件 | 内容/用途 |
|---|---|
| `MP2672_Datasheet.pdf` | MPS MP2672：2 节串联升压充电、NVDC、电量平衡、NTC、I2C/独立模式 |
| `MP2672_Product_Page.html` | MP2672 产品页快照 |
| `HM1162_2S_4LED_Indicator.pdf` | 2S 4LED 电量指示 IC 候选（华之美，VDD 5V、Key/chg_en；需核对自动显示时间/按键逻辑） |

> 第一版已选 **MP2672A**（备选 MP2672）；**不装 NTC、TS 固定电阻**；载板负责 2S 均衡，必须能接 BM/平衡线。详见 `../核心IC选型.md`。

### 04_IMU/

| 文件 | 内容/用途 |
|---|---|
| `BMI088_Datasheet.pdf` | Bosch BMI088 数据手册（±24g、±2000°/s、SPI mode0/3、10MHz） |
| `ADXL375_Datasheet.pdf` | ADI ADXL375 数据手册（±200g、3/4 线 SPI + I2C、5MHz、mode3） |

### 05_参考设计/

| 文件 | 内容/用途 |
|---|---|
| `DreamChaser.html` | 北理工 RM2026 制导镖公开文章：550mAh 2S、MP2672、BMI088+ADXL375 |
| `HERO.html` | 哈工大（威海）HERO 制导镖公开文章：IMU406、视觉+MCU 架构 |
| `1S_protection_series.html` | 单节保护板串联风险参考 |
| `RION_IMU406.html` | RION IMU406 产品页（备选/对照，不是默认方案） |

### 06_SDK与工具/

| 文件 | 内容/用途 |
|---|---|
| `Luckfox_Pico_SDK_README.md` | Luckfox Pico SDK README（Buildroot/Ubuntu 环境、编译说明） |
| `SDK_HEAD.txt` | 抓取时的 SDK 仓库 HEAD commit |
| `SDK_链接.md` | SDK/Gitee/镜像与相关文档链接 |

## 3. 来源与版本

- Luckfox 文档/硬件仓库：[LuckfoxTECH/Luckfox-Pico-docs](https://github.com/LuckfoxTECH/Luckfox-Pico-docs)，抓取时 HEAD：`83bb69a1cc08c8c5f66a67be17a5f1f3ac5bf98e`。
- 该仓库 `Hardware/`：Pico Mini 原理图、DWG、STEP；`Docs/`：RV1103 数据手册、Linux BSP 指南。
- Luckfox Pico SDK：[LuckfoxTECH/luckfox-pico](https://github.com/LuckfoxTECH/luckfox-pico)，抓取时 HEAD：`824b817f889c2cbff1d48fcdb18ab494a68f69d1`；本包只放 README 和链接，不克隆完整 SDK（体积大）。
- MP2672 数据手册/产品页：MPS 官方页面（数据手册文档 ID 6229）。
- BMI088：Bosch Sensortec 官方数据手册。
- ADXL375：Analog Devices 官方数据手册。
- 参考文章：RoboMaster 论坛、EEPW、RION 官方页面；保存为 HTML 快照，后续若页面更新以在线原文为准。

## 4. 缺口与注意事项

1. **Pico Mini 原理图源文件不公开**：官方仅提供 PDF；本包已放官方 PDF。论坛回复明确说明原理图源文件不作为公开内容。
2. **没有单独的 Pico Mini “assembly drawing/DXF”**：本包提供官方 DWG、STEP、原理图 PDF 和官方引脚图；如甲方要求装配图/DXF，需另向 Luckfox 索取或由设计方用官方 STEP 生成。
3. **完整 SDK 未打包**：需要固件/设备树/内核的开发人员从 `06_SDK与工具/SDK_链接.md` 拉取；本阶段原理图设计主要用硬件 PDF、STEP 和 BSP 指南。
4. **第一版 IC 已锁定**（见 `../核心IC选型.md`）：MP2672A、TPS563201×2、SN74AHCT125、HM1162、TPS3700+CD4093、AO4407A、**TL431×2（2026-12-20 追加有源 OVP）**；仍需核对封装/库存、6.4V 迟滞/延时/锁存、2A 热、TS 固定电阻、持续显示 LED 电流与 5V/2A 输入预算。
5. **电池只有保护板、无均衡、不带 NTC**：设计方必须把 2S 均衡放在载板（MP2672A 集成），并验证与 1S 保护板/成品 2S 保护板兼容；按甲方决定不装 NTC、放弃充电温度保护；不能假设包内自带均衡。
6. **没有 Pico Mini 官方功耗表**：核心板/相机/舵机实际电流需样机实测；5V/3A 输入预算按需求单计算，不能把 MP2672 的 2A 充电能力当作默认值。
7. **3D 打印夹紧件、实际电池、舵机型号/线序、固件由甲方/整机侧提供/确认**；本包不含这些实物/模型。MP2672 评估板资料因目标站点拒绝下载未包含；以 MP2672 数据手册/官方页面为准。
8. **HTML 快照**是网页保存件，样式/动态内容可能离线不完整；关键 PDF 已本地化，网页链接见上。

## 5. 可行性评审

子代理对需求单的独立评审报告见 [`评审_需求单可行性.md`](评审_需求单可行性.md)；其中 4 项为评审时点待澄清（VBUS 机械互锁、1S 保护板匹配、6.4V 截止、排母 Z 向间隙与 microSD 取放）。**选型阶段已确认：6.4V 自动截止、不装 NTC、4LED 持续显示、单板、默认 1A/12kΩ 充电、第一版核心 IC 选型**；仍保留：VBUS 只能靠机械互锁、1S 板需确认可串联。评审报告为时点记录，最新选型见 `../核心IC选型.md`。

## 6. 校验与使用

- `SHA256SUMS.txt` 是本目录内文件的校验和；开工前可运行 `sha256sum -c SHA256SUMS.txt` 核对。
- 读取顺序：需求单 → 01 核心板/3D → 02 RV1103 → 03 电池/充电 → 04 IMU → 05 参考设计。
- 若发现资料与需求单冲突，或想到任何替代方案，按需求单的冻结前书面变更流程处理，不得自行修改需求。
- 资料版权归各原厂/作者所有，仅供本项目设计参考；对外转发前请确认授权。

---

> 需求单中的 Q1–Q28 已全部答复，原第 5 节已删除。若后续需要新增资料或发现缺件，直接在本目录补充并在提交说明中记录来源/日期。
