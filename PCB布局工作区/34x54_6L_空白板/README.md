# E 版 34×54 mm / 6 层 空白板

- 日期：2026-12-21
- 文件：`dartvision_34x54_6L_blank.kicad_pcb`、`dartvision_34x54_6L_blank.kicad_pro`
- 板框：34×54 mm，仅保留 `Edge.Cuts` 矩形（0,0 → 34,54）
- 叠层：6 层、1.6 mm、FR4；F.Cu / In1.Cu / In2.Cu / In3.Cu / In4.Cu / B.Cu；外层 1 oz、内层 0.5 oz
- 当前内容：**0 元件、0 走线、0 过孔、0 铺铜**；只保留板框与叠层设置
- 网络：仅 KiCad 默认 net 0
- DRC：空板检查 0 违规、0 未连接
- 状态：**未放置任何元件，未布线**；仅用于后续摆放讨论

生成方式：从 `PCB布局交接/experiments/34x54_6L_v1/dartvision_34x54_6L_v1_baseline.kicad_pcb` 复制工程设置，移除全部 295 个封装和 1 个 In1 GND 铺铜区域，保留 34×54 板框与 6 层叠层；项目文件更新了名称并清空了旧原理图 sheet 链接。当前叠层仍按 E 版 6 层 fallback 保留，若需要 4 层或加安装孔/定位孔，可再调整。
