# Luckfox Pico SDK 与工具链链接

- SDK 仓库（GitHub）：<https://github.com/LuckfoxTECH/luckfox-pico>
- SDK 仓库（Gitee，国内）：<https://gitee.com/LuckfoxTECH/luckfox-pico>
- SDK 抓取时 HEAD：见同目录 `SDK_HEAD.txt`（`824b817f889c2cbff1d48fcdb18ab494a68f69d1`）
- SDK README：同目录 `Luckfox_Pico_SDK_README.md`
- 系统镜像/配套资料下载入口：<https://wiki.luckfox.com/zh/Luckfox-Pico-RV1103/Downloads/>
- 官方 SDK/镜像编译文档入口：<https://wiki.luckfox.com/zh/Luckfox-Pico-Plus-Mini/SDK/>
- RV1103 数据手册与 BSP 中文指南：`../02_RV1103/`

## 建议用法

```bash
git clone https://github.com/LuckfoxTECH/luckfox-pico.git
# 或国内：
git clone https://gitee.com/LuckfoxTECH/luckfox-pico.git
```

> SDK 体积较大，本开工包未克隆完整源码；仅保留 README 与链接。内核/设备树/驱动由甲方固件人员按 Q11/Q20 处理，乙方只提供引脚表、复用分析和配置说明。

**注意：** 需求单已确定 IMU 由核心板 Linux 直接读取、不增加 MCU（Q20）；共享 SPI0 是已接受的方案（Q25），没有 I2C 备选（Q26）。固件验证必须覆盖 1kHz 采样/中断/丢点/时间戳，不能只看“SPI 能读通”。

## 工具链基线（供核对）

- Ubuntu 22.04 x86_64 是 Luckfox SDK 文档的推荐构建环境；其他环境需按官方文档/Docker 方案核对。
- KiCad 版本在开工前由甲乙双方确认并固定；原理图按 KiCad 交付。
- 3D/CAD：优先用 `01_Luckfox_Pico_Mini/Luckfox_Pico_Mini.step` 做干涉校核；DWG 供机械 CAD 参考。
- 官方文档未公开 Pico Mini 原理图源文件、完整 RV1103 TRM；不要用第三方文件替代官方原理图/STEP，除非书面说明差异。
