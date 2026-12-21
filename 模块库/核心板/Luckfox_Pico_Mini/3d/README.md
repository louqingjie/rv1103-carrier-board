# Luckfox Pico Mini 排针/排母 3D 装配模型

## 文件

| 文件 | 内容 |
|---|---|
| `Luckfox_Pico_Mini_2x11_PinHeader_Socket_Assembly.step` | **Pico + 2×11 排针 + 2×1×11 排母**，无载板；给 LCEDA/结构检查用 |
| `Luckfox_Pico_Mini_2x11_PinHeader_Socket_30x60_Ref.step` | 同上，另加 30×60×1.6mm 参考载板；仅用于看装配叠层，不是新板 30×50 |
| `Luckfox_Pico_Mini_2x11_PinHeader.step` | 仅有 Pico + 2×11 排针，无排母；归档旧模型 |
| `preview_pico_socket_assembly.png` | 装配斜视图 |
| `preview_pico_socket_assembly_top.png` | 装配俯视图 |
| `build_pico_socket_assembly.py` | 重新生成 STEP 的脚本（KiCad 10） |

![Pico+排针+排母装配](preview_pico_socket_assembly.png)

## 叠层（与旧 30×60 设计一致）

以载板顶面为 z=0：

- J1 排母：0 → 8.51mm（PPTC111LFBN-RC 规格高度，3D 用 KiCad 1×11 排母通用模型）；
- 排针塑料：8.51 → 11.05mm（2.54mm 高）；
- Pico 板：11.05 → 12.05mm（1.0mm 厚）；
- 排针短针朝上，针尖约 **14.05mm**（露出 Pico 顶面约 2.0mm）；
- 排针长针朝下，插入排母；
- 排距 **17.78mm**，针距 **2.54mm**；
- 模型原点为 J1 两排排母中心、载板顶面；Pin1 与 Pin22 在同一端（Type-C 端）。

## 来源/依据

- Pico 本体：`开工资料/01_Luckfox_Pico_Mini/Luckfox_Pico_Mini.step`，官方模型；
- Pico+排针：旧设计归档 `Luckfox_Pico_Mini_2x11_PinHeader.step`，由官方 Pico STEP + KiCad `PinHeader_1x11_P2.54mm_Vertical.step` 生成；
- 排母：KiCad `PinSocket_1x11_P2.54mm_Vertical.step`，黑色排母外形；高度按旧设计 8.51mm；
- 旧设计归档的 3D 装配位置：排母 x=±8.89mm、y=+12.7mm；Pico+排针在原点。

## 在 LCEDA 中使用

1. 新建/编辑 Pico 封装；
2. 3D 模型 → 导入 STEP → 选 `Luckfox_Pico_Mini_2x11_PinHeader_Socket_Assembly.step`；
3. 模型原点对齐封装中心（两排排母中心），Type-C 端朝上；
4. 如只想要 Pico 本体+排针、不含排母，用 `Luckfox_Pico_Mini_2x11_PinHeader.step`；
5. 30×60 参考板版本仅用于确认叠层/方向，新板 30×50 不要直接拿这个板外形当机械约束。

## 注意

- 排母 3D 是 KiCad 通用 1×11 2.54mm 直插排母，不是 PPTC111LFBN-RC 的精确外形；高度 8.51mm 是按旧设计取值，采购前仍以实物/规格书复核。
- 本模型是 3D 装配参考，不进入 BOM/电气网表；排针/排母/核心板是实际物料或外部插装件。
- 新板 30×50 的 Pico 最终位置、安装孔、USB-C 和外壳避让尚未定，本模型不代表新板定位。
