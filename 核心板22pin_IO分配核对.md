# 核心板 22-pin 排针 IO 分配核对

- 核心板：Luckfox Pico Mini A/B（22-pin 排针）
- 依据：`飞镖视觉载板_需求单.md` 3.1–3.3；官方 Pico Mini 引脚图
- 说明：官方图只列复用能力；本页把**本载板的实际分工**写在每脚旁边。标注图为官方图裁切后加注，不是原厂另版 pinout。

## 1. 标注图

![Pico Mini 22pin 本载板 IO 分配](开工资料/01_Luckfox_Pico_Mini/核心板22pin_IO分配_标注.png)

## 2. 官方原图（对照）

![Pico Mini 官方引脚图](开工资料/01_Luckfox_Pico_Mini/Luckfox_Pico_Mini_Pinout.webp)

## 3. 逐脚清单

| 脚 | 官方主要/复用功能 | 本载板分工 | 方向（相对核心板） | 备注 |
|---|---|---|---|---|
| 1 | VBUS / VSYS | **5V_CORE** | 电源输入/输出 | 与 USB-C VBUS 同网；BAT 档由载板 5V 供电，USB 档由 USB 供电；禁止两路同时 |
| 2 | GND | GND | — | 电源地 |
| 3 | 3V3(OUT) | **IMU 3V3** | 输出 | 经磁珠/RC 给 BMI088/ADXL375；不供 5V，不反灌 |
| 4 | UART2_TX_M1 / GPIO1_B2 | **调试 TX** | 输出 | 与固件调试共用；预留测试点，不接其他外设 |
| 5 | UART2_RX_M1 / GPIO1_B3 | **调试 RX** | 输入 | 同上 |
| 6 | SPI0_CS0_M0 / GPIO1_C0 | **BMI088 CS1（加速度）** | 输出 | **唯一的硬件 SPI0 CS** |
| 7 | SPI0_CLK_M0 / GPIO1_C1 | **IMU 共享 SCLK** | 输出 | BMI088 + ADXL375；mode 3、≤5MHz |
| 8 | SPI0_MOSI_M0 / GPIO1_C2 | **IMU 共享 MOSI** | 输出 | 共用 |
| 9 | SPI0_MISO_M0 / GPIO1_C3 | **IMU 共享 MISO** | 输入 | 共用 |
| 10 | UART4_RX_M1 / GPIO1_C4 | **BMI088 CS2（陀螺）** | 输出 | **GPIO 软件 CS**；需禁用/不使用 UART4 |
| 11 | UART4_TX_M1 / GPIO1_C5 | **ADXL375 CS** | 输出 | **GPIO 软件 CS**；需禁用/不使用 UART4 |
| 12 | UART3_TX_M1 / GPIO1_D0 | **BMI088 INT_A** | 输入 | GPIO 中断；需禁用/不使用 UART3 |
| 13 | UART3_RX_M1 / GPIO1_D1 | **BMI088 INT_B** | 输入 | GPIO 中断；需禁用/不使用 UART3 |
| 14 | PWM0_M1 / I2C3_SDA_M1 / GPIO1_D2 | **PWM S1** | 输出 | 需设备树启用；不使用 I2C3 |
| 15 | I2C3_SCL_M1 / SPI0_CS1_M0 / PWM11_IR_M2 / GPIO1_D3 | **ADXL375 INT1** | 输入 | GPIO 中断；**SPI0_CS1_M0 未使用** |
| 16 | PWM10_M1 / UART4_RTS_M1 / GPIO1_C6 | **PWM S2** | 输出 | 默认 PWM；不使用 UART4 |
| 17 | PWM11_IR_M1 / UART4_CTS_M1 / GPIO1_C7 | **PWM S3** | 输出 | 默认 PWM；不使用 UART4 |
| 18 | PWM1_M0 / GPIO0_A4 | **PWM S4** | 输出 | 需设备树启用 |
| 19 | SARADC_IN0 / GPIO4_C0 | **BAT_SW 遥测** | 输入 | 6:1（100k/20k）+1k/100nF；高边开关后；仅 BAT 档；不参与保护 |
| 20 | SARADC_IN1 / GPIO4_C1 | **NC** | — | 不用；不得接 3.3V/5V |
| 21 | GND | GND | — | 电源地 |
| 22 | 1V8(OUT) | **NC** | — | 1.8V 输出；本载板不用，不作 3.3V 供电 |

## 4. 核对结论

- **4–18 共 15 个 3.3V GPIO 全部用满**：2 路调试 UART、6 路 SPI/CS、3 路中断、4 路 PWM。没有 I2C、CAN 或备用 UART；pin19 只占 ADC，不占 GPIO。
- **SPI 只有 pin6 是硬件 CS0**；BMI088 CS2（pin10）和 ADXL375 CS（pin11）是 **GPIO 软件 CS**，Linux 侧需用 `cs-gpios`/GPIO 控制；pin15 的 `SPI0_CS1_M0` 没有使用。
- pin10/11 原为 UART4_RX/TX，pin12/13 原为 UART3_TX/RX，pin15 原为 I2C3_SCL；这些复用均须禁用，避免驱动/调试占用。
- pin14（S1）和 pin18（S4）不是默认 PWM，需设备树/pinctrl；pin16/17（S2/S3）为默认 PWM。对应控制器：S1=PWM0_M1、S2=PWM10_M1、S3=PWM11_IR_M1、S4=PWM1_M0。
- pin19 仅作 **BAT_SW 电池电压遥测**（高边开关后 6:1 分压）；pin20 ADC、pin22 1V8 均 **NC**；pin4/5 调试串口只作测试点，不接其他外设。
- pin1 VBUS 与 USB-C VBUS 同网、无隔离：BAT 档由载板 5V_CORE 供电，USB 档由 USB 供电；两路不得同时供电（结构互锁）。
- 3D/装配约束不变：核心板最上层、BOOT 面朝上、上方无遮挡；microSD 位于朝下载板一面，取放需载板开槽/让位/预装卡验证。
