# Luckfox Pico Mini A/B 22P 核心板与载板符号

## 参考文件

- 官方引脚图：[Luckfox_Pico_Mini_Pinout.webp](../../../开工资料/01_Luckfox_Pico_Mini/Luckfox_Pico_Mini_Pinout.webp)
- 官方原理图 PDF：[Luckfox-Pico-Mini_Schematic.pdf](../../../开工资料/01_Luckfox_Pico_Mini/Luckfox-Pico-Mini_Schematic.pdf)
- 官方 3D STEP：[Luckfox_Pico_Mini.step](../../../开工资料/01_Luckfox_Pico_Mini/Luckfox_Pico_Mini.step)
- 旧版载板 22P 分配标注图：[核心板22pin_IO分配_标注.png](../../../开工资料/01_Luckfox_Pico_Mini/核心板22pin_IO分配_标注.png)

> 说明：旧载板 34×54 设计已归档；本页按当前简化方案重新分配，旧图中的 ADXL375、电平转换、环境检测等不再沿用。

## 1. 物理排列（必须按这个方向画）

核心板采用 **2 排、每排 11 针、2.54mm 间距、排距 17.78mm** 的排针；不是普通 2×11（普通 2×11 的排距是 2.54mm）。

- **左排（靠 Type-C 一侧）自上而下**：Pin 1 → Pin 11；
- **右排自上而下**：Pin 22 → Pin 12；
- **Pin 1 和 Pin 22 在同一端**；
- 下方另有 TXP/TXN/GND/RXP/RXN 五个焊盘，**不在 22P 排针内**，本载板不使用；不要画进 J1。

官方排针俯视方向、Type-C 朝上时，Pin 1 在左上，Pin 22 在右上；Pin 11/12 在靠近相机 FPC 的一端。

## 2. 22 脚定义与当前用途

| Pin | 官方主要/复用功能 | 当前本载板用途 | 备注 |
|---:|---|---|---|
| 1 | VBUS / VSYS | **5V_CORE**（来自 IP5306-CK 的 VOUT） | 与 Pico USB-C 的 VBUS 同网；Pico USB 仅调试用，调试前断开电池/模块输出 |
| 2 | GND | GND | 电源地 |
| 3 | 3V3(OUT) | **3V3_BMI**（仅供 BMI088 及局部滤波） | 不再供 ADXL/第二 IMU；局部去耦、CS 上拉见 IMU 部分 |
| 4 | UART2_TX_M1 / GPIO1_B2 | UART2_TX → GH UART Pin2（TXD） | 3.3V TTL；与调试/调参共用 |
| 5 | UART2_RX_M1 / GPIO1_B3 | UART2_RX ← GH UART Pin1（RXD） | 3.3V TTL；1/2 脚交叉，不能直连 |
| 6 | SPI0_CS0_M0 / GPIO1_C0 | **BMI088 CS1**（加速度计） | 硬件 SPI0 CS0；R 上拉到 3V3_BMI |
| 7 | SPI0_CLK_M0 / GPIO1_C1 | **SPI0_SCLK** → BMI088 | mode 3，≤5MHz；短线 |
| 8 | SPI0_MOSI_M0 / GPIO1_C2 | **SPI0_MOSI** → BMI088 | 短线 |
| 9 | SPI0_MISO_M0 / GPIO1_C3 | **SPI0_MISO** ← BMI088 | 短线 |
| 10 | UART4_RX_M1 / GPIO1_C4 | **BMI088 CS2**（陀螺） | GPIO 软件 CS；设备树中禁用 UART4 |
| 11 | UART4_TX_M1 / GPIO1_C5 | NC（原 ADXL CS，空闲） | 可保留测试点，不用 |
| 12 | UART3_TX_M1 / GPIO1_D0 | **BMI088 INT_A** | GPIO 中断；禁用 UART3 |
| 13 | UART3_RX_M1 / GPIO1_D1 | **BMI088 INT_B** | GPIO 中断；禁用 UART3 |
| 14 | PWM0_M1 / I2C3_SDA_M1 / GPIO1_D2 | **PWM S1** | 3.3V PWM，经 MX1.25 直接到舵机；禁用 I2C3 |
| 15 | I2C3_SCL_M1 / SPI0_CS1_M0 / PWM11_IR_M2 / GPIO1_D3 | NC（原 ADXL INT1，空闲） | 也可改用硬件 SPI0 CS1 作 BMI088 CS2；当前沿用 Pin10 GPIO CS |
| 16 | PWM10_M1 / UART4_RTS_M1 / GPIO1_C6 | **PWM S2** | 3.3V PWM |
| 17 | PWM11_IR_M1 / UART4_CTS_M1 / GPIO1_C7 | **PWM S3** | 3.3V PWM |
| 18 | PWM1_M0 / GPIO0_A4 | **PWM S4** | 3.3V PWM；需设备树配置 |
| 19 | SARADC_IN0 / GPIO4_C0 | NC（原 2S BAT_SW 遥测） | 当前为 1S + IP5306 4LED，无 Pico ADC 遥测；若要电池采样需另加 1S 分压（属于无源件例外） |
| 20 | SARADC_IN1 / GPIO4_C1 | NC | 不接 |
| 21 | GND | GND | 电源地 |
| 22 | 1V8(OUT) | NC | 1.8V 输出，载板不用 |

### 旧 ADXL375 的引脚释放情况

- Pin 11（ADXL CS）→ 空闲；
- Pin 15（ADXL INT1）→ 空闲；
- 不再需要 ADXL375 的独立 SPI 器件，但 BMI088 仍占 SPI0 + 2 个 CS。

## 3. LCEDA 符号应怎么建

1. 新建器件：名称 `Luckfox_Pico_Mini_2x11_2.54mm`，位号默认 `J1`，制造商 `Luckfox`。
2. 画一个 22 脚矩形符号（也可以拆成两个 11 脚 part）：
   - 左列自上而下 Pin 1…11；
   - 右列自上而下 Pin 22…12；
   - 左侧 Pin 1 与右侧 Pin 22 顶部对齐。
3. 引脚电气类型：建议全部设为 **Passive**（无源），这是连接器/插座，避免把 GPIO 误设为固定输出；电源属性用网络标签/电源符号表达。
4. Pin name 用短名即可，例如 `VBUS`, `GND`, `3V3`, `UART2_TX`, `UART2_RX`, `SPI0_CS0`, `SPI0_CLK`, `SPI0_MOSI`, `SPI0_MISO`, `GPIO1_C4`, `GPIO1_C5`, `GPIO1_D0`, `GPIO1_D1`, `PWM0`, `GPIO1_D3`, `PWM10`, `PWM11`, `PWM1`, `ADC0`, `ADC1`, `GND`, `1V8`；完整复用名放在器件描述/本表中。
5. 引脚号必须与官方 1–22 一致，尤其右列是 **22→12**，不要按左到右递增。
6. 在符号旁加文字标注：`Pin1 = VBUS/5V, Pin1/22 同端；J1 实际为 2×1×11 2.54mm 排母，排距 17.78mm`。

## 4. 封装必须自建

不要直接使用常规的 `2×11 2.54mm` 排针封装，因为它的排距只有 2.54mm；Luckfox 的排距是 **17.78mm**。

推荐按以下几何数据建一个双排 22 焊盘封装：

- 左排 x = -8.89mm，右排 x = +8.89mm，排距 17.78mm；
- 左排 Pin 1 从 y = -12.70mm 开始，Pin 11 在 y = +12.70mm，间距 2.54mm；
- 右排 Pin 22 在 y = -12.70mm，Pin 12 在 y = +12.70mm，间距 2.54mm；
- 焊盘：1.70mm 直径通孔，钻孔 1.0mm；Pin 1 用方形焊盘，其余圆形；
- 丝印标出 Pin 1 和 22、Type-C 方向；
- Courtyard/keepout 给核心板外伸、USB-C、microSD、BOOT 键和相机 FPC 留空间；
- 实际生产建议用 **2 条 1×11 2.54mm 排母**，BOM 里注明 `J1: 2× 1×11 2.54mm female header`。

可直接参考旧归档封装的几何数据：`PicoMini_2x11_P2.54_Row17.78mm_trim.kicad_mod`（在 Git 历史 `archive/pre-cleanup` 中），但 LCEDA 中建议按上面的坐标重画。

## 5. 连线时的关键检查

- **Pin 1**：IP5306-CK 的 VOUT 5V 总线；不是充电输入 VIN；不能在外部把 VIN 和 VOUT 短接；
- **Pico USB-C**：与 Pin1 的 VBUS 同网；调试时先把电池/模块输出断开（IP5306-CK 常开，必要时用电池总开关），避免与 5V 总线同时供电；
- **Pin 3**：3.3V 仅供 BMI088 和其局部去耦/上拉；不要再接 ADXL 或其它 5V 器件；
- **Pin 6/10**：BMI088 两个 CS；Pin10 为 GPIO 软件 CS，设备树要禁用 UART4；
- **Pin 12/13**：BMI088 INT；设备树禁用 UART3；
- **Pin 14/16/17/18**：4 路 PWM，直接 3.3V 到 MX1.25 舵机连接器；不需要 5V 电平转换；
- **Pin 11/15/19/20/22**：当前 NC；Pin19 若要 1S 电压遥测，需要另行增加分压电阻（会打破“仅 IMU 有源/无源件例外”的约束）；
- **Pin 21/2**：GND；Pin1/3/21 与电源/地去耦要短。
