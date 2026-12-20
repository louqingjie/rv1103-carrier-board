# 04 PCB 工具链验证与 30×50mm 可行性分析

> **后续更新（2026-12-21，最终定向分析见 `04b_pcb_30x50_final.md`）**
> 本文件是阶段版。后续发现紧凑电池 PAD 必须包含 NPTH 应力释放孔，合法紧凑
> courtyard 应为 12.72×7.40 / 3.60×5.60 mm（而非本文件 C/D 场景估算的
> 13×6 / 4.5×5）；修正后 C、D 场景 bbox 分别为 2697.95、2602.10 mm²，
> 多边形+THT 下界分别为 2573.03、2490.43 mm²（最小可行板尺寸不变）。另新增
> 最小合规 E（45 TP）、多边形感知装箱和 DRC 结果，详见 04b；A/B 场景与工具链
> API 结论不变。KiCad DRC JSON 的 199 条/499 条是报告上限，本文件中的 199/499
> 计数应视为下限。

- **阶段**：飞镖视觉载板修复 — PCB 工具链 / 自动化（建议项）
- **基线**：`703700a` 的 289 位号/124 网络网表；合并工作副本 327 位号/139 网络
  - 基线网表：`/home/lou/文档/RV1103载板/原理图/飞镖视觉载板/飞镖视觉载板.net`
  - 合并网表：`/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板/飞镖视觉载板.net`
    （SHA-256 `16110b8b4bb06ca44c3153da82faf1b76ee03fcf41740302b7268cb64de1e51d`，2026-12-21 03:12）
- **工具目录**：`/home/lou/文档/RV1103载板_工具/pcbgen/`
- **说明**：本报告中的“合并 327 件”均指上述工作副本；该副本仍有独立电气复审在跑，
  后续少量改值/换封装后应重跑 `merged_eval.py` 与布局脚本。本阶段未修改项目文件、
  工作副本或需求文件；测试产物在 `/tmp/pcbgen_runs/`，关键证据已复制到
  `pcbgen/artifacts/`。

---

## 0. 结论摘要

1. **网表/封装加载无阻塞**：基线 289 件（29 种封装、15 个库）和合并 327 件
   （36 种封装、18 个库）均可 100% 加载；缺失 0、加载失败 0、网表节点找不到
   pad 0。仅 J8 的 `MP` 机械固定焊盘、SW3 的重复 pad 编号 `1/2` 属正常封装特性。
2. **工具链已跑通并可重复**：`netlist → 4 层板（1.6mm 叠层）→ DSN →
   Freerouting 2.6.0 → SES 回导 → kicad-cli DRC → Gerber/钻孔/position` 全流程
   在 30×50 演示板和 80×100 对照板上完成。Freerouting 必须加
   `--router.optimizer.enabled=false` 才会在 pass 上限后及时保存 SES。
3. **30×50 对 327 件不可行**（按实际工作副本网表 + 实际封装计算）：
   - **A 场景**：仅做 **J1 courtyard 裁剪 + 73 个 TP 换
     `TestPoint_Pad_D1.0mm_small`**。按 MaxRects 使用的 courtyard bbox 共
     **3256.51 mm²**；按实际 courtyard 多边形净面积是 **2919.19 mm²**，
     再加 THT/NPTH 焊盘对侧投影下界 **181.93 mm²** = **3101.12 mm²**，
     仍超过 30×50 双面毛面积 3000 mm²（比 0.3mm 板边余量可用 2904.7 mm² 多
     196.42 mm²）。**即使用零间距、100% 完美装箱，A 场景也放不下**；这是
     不依赖 bbox 高估的严格下界（尚未计任何装配间距）。
   - **B 场景**：A + **146 个 0603 R/C 全部改 0402**。bbox 总面积 2855.23 mm²；
     多边形面积 2542.05 + 焊盘下界 181.93 = **2723.98 mm²**，距 2904.7 mm²
     可用只剩约 180.7 mm²（约 6.2%）给 326 件的全部间距与装箱损耗；bbox
     装箱在 gap 0.1 仅放 158/326，gap 0 仍剩 118 件。按 0.1mm 间距的最小
     可行板约 **1900 mm²**（38×50 / 34×56 / 30×64 / 32×60 / 36×54）。
   - **C 场景**：B + 电池焊盘 courtyard 压缩（PAD1/2 15×11→13×6，PAD3
     5×6→4.5×5）。bbox 2668.03 mm²；多边形 2361.18 + 焊盘下界 181.93 =
     **2543.11 mm²**，距 2904.7 只剩约 361.6 mm² 给 326 件间距；bbox 装箱
     在 30×50 仍失败（gap 0.1 仅 184/326，gap 0 剩 113 件），按 0.1mm 间距
     的最小可行板约 **1768 mm²**（34×52 / 32×56 / 36×50 等）。
   - **D 场景**（最激进，仅作下限参考）：C + 取消全部可选防护（UART ESD/
     串阻/上拉、IMU/PWM ESD、PWM 去耦、OR 门、SPI 串阻，共 25 个位号）。
     bbox 2572.18 mm²；多边形 2278.57 + 焊盘下界 181.93 = **2460.51 mm²**；
     即使这样，bbox 装箱在 30×50 的 gap 0 仍剩 86 件，最小可行板约
     **1740 mm²**（30×58 / 34×52 / 32×56 / 36×50）。**取消全部防护也不能
     把 327 件做进 30×50**，且这些防护项不应全部取消。
   - 结论：**J1 裁剪 + TP 最小 courtyard + 核心板投影下放低矮器件 + 双面布局**
     仍不足以让 30×50 装下 327 件；加上 0402 化、电池 PAD 压缩、取消全部
     可选防护，本报告最激进的 D 场景仍无法在 30×50 布下。请 lead 在
     “放宽 30×50（至少按 ~34×52 的 0402+紧凑焊盘方案评估） / 大幅削减位号
     与测试点 / 改变结构包络”之间做决策；不要以取消全部防护来硬凑 30×50。
4. **30×50 布局/布线演示**：因 327 件在 30×50 无合法放置，本轮 30×50 的实际
   布线结果使用 **289 基线网表 + 全部 0603 R/C→0402 + J1 裁剪（0.3mm 边距）+
   TP 1.1mm courtyard** 的极限压缩演示板。它做到了：
   - 基线 DRC **0 error**、517 warning（全部为丝印/库一致性类）、499 unconnected；
   - Freerouting 1 pass（206 s）后回导 **678 tracks / 53 vias / 1148.84 mm**，
     仍有 **355 未连接**，回导 DRC 3 error（1 个 0.20mm 间距、1 个 0.274mm
     板边、1 个 0.05mm 孔环），说明 30×50 密排下自动布线无法完成；
   - Gerber（12 文件）、钻孔（1 文件）、position CSV 均导出成功。
   这证明工具链可用，但**不是 327 件的 30×50 布局**；327 件需先用更大的板或
   削减器件重新布局布线。
5. **80×100 对照板**（同一 289 基线网表，自动放置）：基线 DRC 0 error；
   Freerouting 1 pass 后 153 未连接；4 passes 后 75 未连接、3515 tracks /
   450 vias / 8603.94 mm；回导 DRC 13 error（板边 10、孔环 3）、412 warning。
   说明工具链本身在宽松空间下工作正常，**30×50 的瓶颈是密度**。
6. **J1 与 TP 变体结论**：J1 的 645.54 mm² 整块 courtyard 确实包住了
   28.14×21.0mm 核心板投影；裁成两排排母后为 **133.44 mm²**，释放 **512.1 mm²**，
   其中核心板投影内可用于低矮器件的净面积约 **457.5 mm²**（590.94−133.44）。
   73 个旧 TP 的 4.38 mm² 圆形→ `DartVision:TestPoint_Pad_D1.0mm_small`
   的 1.66 mm² bbox（名义 1.44 mm²），释放 **198.56 mm²**。
   生产上应直接 fork 封装/改网表封装，而不是在生成板上临时改 courtyard。
7. **KiCad 10.0.9 API 要点**：4 层需 `SetCopperLayerCount(4)` 且把 In1/In2 加入
   enabled LSET；叠层描述符未暴露给 SWIG，采用保存后注入 `(setup (stackup ...))`
   并重载校验；网络类写 `.kicad_pro`，DSN 使用内存 NET_SETTINGS；已填充 zone
   会被导出为 `(plane <net> (polygon <layer> ...))`；**SES 回导后必须重铺铜**
   （实测不回填 DRC 727 error，回填后降到 131 error，未连接数也从 327 变为 332，
   证明旧填充不可信）。

---

## 1. 交付物与用法

### 1.1 脚本

全部脚本在 `/home/lou/文档/RV1103载板_工具/pcbgen/`，可独立运行或组合使用：

| 脚本 | 用途 | 主要入口 |
|---|---|---|
| `netlist_parser.py` | 解析 KiCad `.net`；统计/校验 | `python3 netlist_parser.py <file.net> [--json out]` |
| `footprint_libs.py` | fp-lib-table + 项目 `.pretty` + 标准库解析；加载与 pad 审计 | `python3 footprint_libs.py --netlist ... --project-dir ... --json ...` |
| `placement.py` | placement CSV/JSON 读写；自动栅格/双面摆放 | `--inspect/--to-csv/--to-json` |
| `footprint_variants.py` | J1 裁剪、TP 最小 courtyard、THT pad 阴影/旋转几何 | 库模块 |
| `rectpack.py` | 双面 MaxRects 装箱、J1 固定、核心板下低矮件约束、THT 对侧避让 | 库模块 |
| `feasibility.py` | 289 基线按 00 计划估算 327；生成 30×50 演示 placement | `python3 feasibility.py --out ... --demo-placement ...` |
| `merged_eval.py` | **直接评估实际 327 工作副本网表**（J1 trim、TP small、A/B/C/D 场景、bbox 装箱、多边形面积下界、最小板尺寸） | `python3 merged_eval.py --netlist ... --project-dir ... --out ...` |
| `board_builder.py` | 从网表建 4 层测试板、叠层、网络类、放置、DSN | `python3 board_builder.py --out-dir ... [--placement ... --footprint-overrides ...]` |
| `pcb_flow.py` | 全流程/分步：build、drc、route、export、summary | `python3 pcb_flow.py {run,build,drc,route,export,summary}` |

详细参数、placement/overrides/netclass JSON 格式见
`/home/lou/文档/RV1103载板_工具/pcbgen/README.md`。

### 1.2 关键产物（持久保存）

`/home/lou/文档/RV1103载板_工具/pcbgen/artifacts/`：

- `merged_actual_327/merged_actual.json` — 实际 327 网表审计、场景 A/B/C/D 面积、
  30×50 装箱、最小板尺寸、可选防护件面积、网表 SHA-256
- `merged_actual_327/estimate_289_to_327.json` — 289 基线按 00 计划的估算
- `demo_30x50/` — 289+0402 的 30×50 演示：
  - `placement_30x50_0402.csv` / `.overrides.json` / `.json`
  - `dartvision_30x50_demo_baseline.kicad_pcb`、`dartvision_30x50_demo.kicad_pcb`
    （回导后）、`.kicad_pro`、`.dsn`、`.ses`、`drc_baseline.json`、
    `drc_routed.json`、`flow_report.json`、`freeroute_p1.log`、
    `exports/`（Gerber/钻孔/position）
- `control_80x100_1pass/`、`control_80x100_4pass/` — 80×100 对照板报告、DSN/SES、
  DRC、Freerouting 日志与导出

### 1.3 复现命令

```bash
cd /home/lou/文档/RV1103载板_工具/pcbgen

# 实际 327 评估（只读工作副本）
python3 merged_eval.py \
  --netlist "/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板/飞镖视觉载板.net" \
  --project-dir "/home/lou/文档/RV1103载板_工作区/sch/飞镖视觉载板" \
  --out /tmp/merged_actual.json

# 30x50 演示放置表（289 基线）
python3 feasibility.py --out /tmp/feasibility.json \
  --demo-placement /tmp/demo_placement.csv

# 30x50 演示全流程（Freerouting 约 3.5 分钟；也可 --reuse-ses 复用 SES）
python3 pcb_flow.py run --out-dir /tmp/flow30x50 --name dartvision_30x50_demo \
  --placement /tmp/demo_placement.csv --placement-strategy table \
  --footprint-overrides /tmp/demo_placement.overrides.json \
  --j1-courtyard trim --j1-margin 0.3 --tp-courtyard 1.1 \
  --passes 1 --threads 4 --timeout 300
```

---

## 2. 网表与 footprint 审计

### 2.1 基线 289 件

| 项 | 结果 |
|---|---|
| 器件 | 289（29 种 footprint，15 个库） |
| 网络 | 124：112 个多节点 + 12 个 `unconnected-*` 单节点 |
| 节点 | 663 |
| 全部 pin 都有网络声明 | 是（无“符号 pin 不在任何网络”的情况） |
| footprint 加载 | 289/289 成功；缺失 0、加载失败 0 |
| 网表节点找不到 pad | 0 |
| pad 编号异常 | SW3（`SW_SPST_TL3342`）pad `1/2` 各重复 2 次（4 脚轻触开关，两组同号焊盘，正常） |
| 库来源 | 15 个库：标准库 + `DartVision` + `Switch_Slide`（`fp-lib-table` 的 `${KIPRJMOD}` 解析） |

### 2.2 合并工作副本 327 件（实际网表）

| 项 | 结果 |
|---|---|
| 器件 | **327**（36 种 footprint，18 个库） |
| 网络 | **139**：122 个多节点 + 17 个 `unconnected-*` 单节点 |
| 节点 | **770** |
| footprint 加载 | 327/327 成功；缺失 0、加载失败 0 |
| 网表节点找不到 pad | **0** |
| 空编号 pad（机械/散热） | 13 个（不参与网络匹配） |
| pad 不匹配/说明 | 2 件：<br>• J8 `Molex_PicoBlade..._1x04-1MP...`：额外 `MP` 固定焊盘（重复 2 个，无符号 pin，正常）<br>• SW3：pad `1/2` 重复（正常） |
| 库加载 | 18 个库全部来自 `fp-lib-table`，包含工作副本的最终 `DartVision`、`Switch_Slide` |
| 新封装实际外框（bbox，含线宽） | `BATT_PAD_MAIN_2xPTH` 15.08×11.09 = 167.35 mm²×2；`BATT_PAD_BM_1xPTH` 5.08×6.08 = 31.0 mm²；`SW_JS203011SCQN` 13.68×8.68 = 118.97 mm²；`HX25418-3A` 10.68×7.24 = 77.40 mm²；`TestPoint_Pad_D1.0mm_small` 1.29×1.29 = 1.66 mm²（名义 1.44）；标准 Molex J8 12.06×6.90 = 83.02 mm²；U19 WSON 2.76×2.58 = 7.12 mm² |
| TP | 工作副本网表当前仍引用 `TestPoint:TestPoint_Pad_D1.0mm`（73 个）；本报告评估了替换为 `DartVision:TestPoint_Pad_D1.0mm_small` 的效果 |

> 说明：`merged_eval.py` 的 A 场景用 footprint 替换（只影响评估，不改网表）
> 把 73 个 TP 换成 small 版本；若最终采用该封装，需在原理图/网表中真正切换
> footprint，并确保 `fp-lib-table` 分发到 DRC 运行环境（否则会多出库一致性
> warning）。

---

## 3. 工具链实现与验证

### 3.1 建板（`board_builder.py`）

- 网表解析后为每个器件设置 `Reference`、`Value`、`FPID`；每个 net 创建
  `NETINFO_ITEM` 并 `board.Add(net)`；每个 pad 按 `ref.pin` 设置 `pad.SetNet()`。
  演示板 665 个带编号 pad 全部有网络、0 个无网络 pad。
- 板框：`PCB_SHAPE` 矩形（`SHAPE_T_RECT`）画在 `Edge.Cuts`，30×50mm（线宽
  0.1mm，因此 bbox 显示 ±0.05mm）。
- 4 层：`board.SetCopperLayerCount(4)` **并且** 把 `In1_Cu`/`In2_Cu`
  `AddLayer` 到 `GetEnabledLayers()` 后 `SetEnabledLayers()`；否则新建 BOARD
  只启用 F.Cu/B.Cu（KiCad 10 的层 ID 是交错编号：F.Cu=0、B.Cu=2、In1.Cu=4、
  In2.Cu=6）。
- 厚度 1.6mm；`setup` 中注入叠层（见 3.2）。
- 器件默认栅格/自动摆放；正式布局通过 placement 表（见第 7 节）。
- 生成 `.kicad_pro`：从源工程模板复制后更新 `net_settings.classes` /
  `netclass_patterns` / 设计规则，使 KiCad GUI 与 `kicad-cli` 使用同一套
  netclass/DRC 规则。

### 3.2 叠层（KiCad 10 API 现状与做法）

- **API**：`board.GetDesignSettings().GetStackupDescriptor()` 在 10.0.9 的
  Python/SWIG 绑定中返回不可用的 `SwigPyObject`，没有 `BOARD_STACKUP` 的
  Python 包装；因此无法用纯 pcbnew API 设置叠层。
- **可行做法**（脚本 `inject_stackup()`）：`SaveBoard()` 后，在 `.kicad_pcb` 的
  `(setup ...)` 中写入标准 `(stackup ...)` s-expression，重新 `LoadBoard()`
  验证 `m_HasStackup=True`、4 层、1.6mm。已验证重载后 `kicad-cli` 正常。
- **本轮 4 层 1.6mm 叠层**（JLC 风格 7628 prepreg，外层 1oz/内层 0.5oz）：
  - F.Cu 0.035 / PP 0.2104 / In1.Cu 0.018 / Core 1.0732 / In2.Cu 0.018 /
    PP 0.2104 / B.Cu 0.035，铜+介质合计 1.6000mm；εr=4.5、tanδ=0.02、FR4。
  - 生产前用板厂实际叠层替换；如走 5A 主回路，外层 1oz 可能需 2oz 或开窗加锡。
- 注意：叠层是“文本注入 + 重载”路由，不属于纯 API；脚本已把它纳入每次
  build 并验证。

### 3.3 网络类

- **Python API**：
  ```python
  ns = board.GetDesignSettings().m_NetSettings
  default = ns.GetDefaultNetclass(); default.SetClearance(...) ...
  nc = pcbnew.NETCLASS("HighCurrent"); nc.SetClearance(...); ...
  ns.SetNetclass("HighCurrent", nc)
  ns.SetNetclassPatternAssignment(r"^B\+$", "HighCurrent")
  ns.RecomputeEffectiveNetclasses()
  board.SynchronizeNetsAndNetClasses(False)
  ```
- **Pattern 是正则**（search 语义，按加入顺序先匹配者生效）。`B+` 若写成
  `B+` 会把任何含 B 的网络都匹配进去，必须写 `^B\+$`。
- **DSN**：`pcbnew.ExportSpecctraDSN(board, path)` 使用内存中的
  `NET_SETTINGS`。`pcbnew.LoadBoard()` 不读取 `.kicad_pro`，所以重新加载后
  必须再次 `apply_netclasses()` 再导出 DSN（脚本已处理）。
- **`kicad-cli pcb drc`** 读取同名 `.kicad_pro`；脚本生成的
  `<name>.kicad_pro` 与板子同目录同名。
- **QFN 间距教训**：`HighCurrent` clearance 最初设 0.25mm，U1（MPS QFN-18，
  0.4mm pitch）pad 10/11 实际间隙只有 **0.20mm**，产生 1 个无法修复的
  pin-to-pin DRC error；改为 **0.20mm** 后 80×100 基线 DRC error 为 0。
  正式规则可写 footprint/局部 custom rule，不能把高电流类 clearance 简单
  设到 0.25mm 以上。

### 3.4 DSN 与 Freerouting

- DSN 实测包含：4 层（F.Cu/In1.Cu/In2.Cu/B.Cu）、边界、124 网/665 引脚、
  network classes（见下表）、via padstack。30×50 演示 DSN：
  - `kicad_default`: 111 网，width 0.20 / clearance 0.15 / via 0.6/0.3
  - `GND`: 1 网，0.50 / 0.20 / 0.8/0.4
  - `HighCurrent`: 4 网，0.80 / 0.20 / 1.0/0.5
  - `Power5V`: 6 网，0.50 / 0.20 / 0.8/0.4
  - `Power3V3`: 2 网，0.30 / 0.15 / 0.6/0.3
  - 12 个单 pad 的 `unconnected-*` 网保留，对布线无影响。
- **Freerouting 2.6.0 CLI**：旧 `-mp`/`-mt` 可用但弃用；新写法
  `--router.autorouter.max_passes=N --router.max_threads=N`。最关键是：
  `--router.optimizer.enabled=false`，否则 pass 结束后优化器仍可运行数分钟
  （本轮首次尝试 240s 超时仍无 SES）。输出 `.ses` 由 `-do` 指定。
- 命令示例：
  ```bash
  java -Xmx1500m -jar freerouting-2.6.0.jar -de in.dsn -do out.ses \
    --router.autorouter.max_passes=1 --router.max_threads=4 \
    --router.optimizer.enabled=false
  ```
- **SES 回导**：`pcbnew.ImportSpecctraSES(board, ses)` 返回 True，随后
  `SaveBoard()`。本次 30×50 演示回导 678 tracks/53 vias/1148.84mm；80×100
  4-pass 演示回导 3515 tracks/450 vias/8603.94mm。
- **回导后的未连接数**：同一块板 `GetConnectivity().GetUnconnectedCount(False)`
  与 `kicad-cli` DRC 的 `unconnected_items` 不完全相同（例如 30×50 基线分别为
  541 与 499；原因含 12 个单节点网络、SW3 同号焊盘、DRC 只报告部分 ratsnest
  项）。报告同时给出两套数字，避免口径混淆。

### 3.5 DRC 基线与导出

| 板子 | 基线 DRC | 说明 |
|---|---|---|
| 原始 30×50 自动栅格（289 件，未裁剪、重叠） | 1562 项（1147 error + 415 warning），337 unconnected | 仅作“未压缩不可行”的对照；含 199 shorting、199 courtyard overlap、199 solder mask bridge、38 pth_inside_courtyard |
| 30×50 演示（289 + 0402 + J1 trim + TP 1.1） | **0 error**，517 warning，499 unconnected | warning = 199 silk_overlap + 199 silk_over_copper + 73 lib_footprint_mismatch（TP 变体）+ 43 silk_edge_clearance + 3 lib_footprint_issues |
| 80×100 对照（289，shelf 自动摆） | **0 error**，412 warning，499 unconnected | warning = 199+199 丝印 + 11 silk edge + 3 lib；无 overlap/short |

- 丝印 warning 是自动放置未整理导致的（199+199 对），不是铜/间距错误；
  生产前必须整理 ref/value 位置或暂时隐藏 value，并做丝印 DRC。
- `lib_footprint_mismatch` 来自 TP/J1 的临时变体；`lib_footprint_issues` 来自
  输出目录没有 `fp-lib-table`（DartVision/Switch_Slide 未注册）。正式项目直接
  在工程目录打开并 fork 封装即可消除。
- 导出（`kicad-cli`，回导后的演示板与对照板均成功）：12 个 Gerber（F.Cu、
  In1.Cu、In2.Cu、B.Cu、F/B Mask、F/B Paste、F/B Silkscreen、Edge.Cuts +
  gbrjob）、1 个 Excellon 钻孔文件、position.csv（`--side both`，坐标 Y 为
  KiCad 的负向约定，SMT 下单前需按贴片厂格式转换）。

---

## 4. 30×50mm 可行性分析

### 4.1 方法

- 面积口径有两套：MaxRects 装箱使用 F.CrtYd（B 面用 B.CrtYd）的轴向
  bbox（含 0.05mm 线宽，**保守**）；同时用真实 `F.CrtYd` 多边形净面积
  加上 THT/NPTH 焊盘对侧投影下界做独立核对（`merged_eval.py` 两套都输出）。
  无 courtyard 的旧占位封装回退到封装 bbox/pad bbox。
- J1 裁剪：删除整块 21.8×29.4mm courtyard，改为两排排母焊盘各自 bbox 外扩
  0.3mm（可在 `--j1-margin` 调整）；核心板投影仍保留在丝印/Fab 图形中，但不作为
  courtyard。核心板 28.14×21.0mm；J1 排母为 2×11 2.54mm，排距 17.78mm。
- TP：旧 `TestPoint_Pad_D1.0mm` 圆形 courtyard bbox 4.38 mm²（2.09×2.09）；
  `DartVision:TestPoint_Pad_D1.0mm_small` bbox 1.29×1.29=1.66 mm²、名义
  1.2×1.2=1.44 mm²；73 个 TP 全部替换。
- 装箱：自研 MaxRects（`rectpack.py`），0/90°、双面（front/back）、板边
  0.3mm、courtyard 间距按场景（0.2/0.1/0.05/0.02/0mm）、J1 固定在正面顶部
  （rot 90°、anchor 15,11.8）。
  - **核心板投影下只允许低矮件**：CP_Elec、立式排针、Molex/HX 连接器、电池
    PAD、SW1/SW3、电位器、XAL5030 等高大/需操作/接线件不允许放在正面核心板
    投影下；阻容、SOT、QFN、LGA、SOIC、XAL4020/4030、TP 等允许。
  - **THT 对侧避让**：所有 PTH/NPTH 焊盘在另一面按实际 pad bbox 预留（比整块
    footprint 预留更接近物理现实）；J1 的 22 个 PTH 焊盘在背面单独避让，正面
    则用两排 courtyard 避让。
  - 老 XT30 / SW_2P3T 占位封装无 courtyard，回退到 bbox，pad 位于 bbox 边缘。
- 以上限制都会记录在 JSON 里；板子最终由 `board_builder.py` 用同一 placement
  建出，再由 `kicad-cli` DRC 独立验证，不用脚本自证。

### 4.2 J1（PicoMini）courtyard 复核

- 原封装 `F.CrtYd` 是单个 `(-10.9,-14.7)-(10.9,14.7)` 矩形，面积 **645.54 mm²**
  （名义 640.92）；它把 28.14×21.0mm 的整块 PicoMini 核心板投影都算成了
  “器件本体占地”，与“排母架空 8.5mm、核心板下方可放低矮器件”的结构方案冲突。
- 裁剪后只保留两排排母焊盘行的 courtyard（0.3mm 边距）：
  **133.44 mm²**（每行约 2.3×27.7mm）；释放 **512.1 mm²**。
- 核心板投影面积 **590.94 mm²**；扣除两排排母 courtyard 后，正面核心板下
  可用低矮区约 **457.5 mm²**。
- **DRC 影响**：在 30×50 演示板上使用裁剪 courtyard 后，J1 下方的低矮器件
  没有产生 courtyard_overlap；基线 DRC error 为 0。若保留原 courtyard，放在
  核心板投影下的任何器件都会触发 courtyard overlap。
- **建议**：
  - 生产上 fork `PicoMini` 封装：courtyard 只覆盖两排排母，核心板 28.14×21.0mm
    外框改画到 `F.Fab`/`User.Drawings` 并用于 3D 干涉检查，不要作为
    courtyard；同时保留 0.3mm 排母装配余量。
  - 核心板下低矮件的限高、散热和装配工具空间需在 3D/结构报告里逐项校核；
    J1 的 22 个 PTH 焊盘仍会贯穿到背面，背面 J1 焊盘行下方也不能放件。
  - 不要把“核心板投影”当板框/courtyard 避让区；否则会白丢约 457 mm² 可供
    低矮器件使用的面积。

### 4.3 TestPoint courtyard 复核

- 旧 `TestPoint_Pad_D1.0mm`：1.0mm 铜盘 + 半径 1.0mm 圆形 courtyard；bbox
  **4.38 mm²**。
- 工作副本已有 `DartVision:TestPoint_Pad_D1.0mm_small`：1.0mm 铜盘 + 名义
  1.2×1.2mm 方形 courtyard；实测 bbox **1.66 mm²**（名义 1.44）。
- 73 个 TP 全换可省 **198.56 mm²**（bbox 口径；名义 214.62 mm²），不改变网络、
  铜盘尺寸和数量。
- **DRC 影响**：换成实际 small footprint 后，pad 编号仍为 1、网络不变；pad
  与 courtyard 间只有 0.1mm 名义余量，布局时需保持至少 0.15mm 铜间距
  （我们的装箱用 0.18–0.2mm courtyard gap，实测 DRC 无 clearance error）。
  注意工作副本网表现在仍引用旧 TP；若不改网表，只是在生成板上缩 courtyard，
  DRC 会报 73 个 `lib_footprint_mismatch` warning。
- **建议**：把 73 个 TP 在原理图/网表中正式切到
  `DartVision:TestPoint_Pad_D1.0mm_small`；若担心探针/装配，可保留 1.2mm
  方形（现在就是），不要再缩小到铜盘 1.0mm 齐边（会失去装配余量并增加
  clearance 风险）。
- 提醒：TP 可放在核心板下满足“低矮”要求，但核心板装好后无法探针；正式布局
  应把关键测试点放在可探位置，这一项在本轮面积估算中未单独扣除。

### 4.4 实际 327 件面积（工作副本，实际封装）

| 场景 | bbox 面积¹ | 多边形面积 + THT 焊盘下界² | 相对 3000 / 2904.7（bbox） | 30×50 装箱（gap 0.1，bbox³） | 0.1mm 间距最小可行板（bbox³） |
|---|---:|---:|---:|---|---:|
| 原样（旧 TP、J1 不裁） | 3967.17 mm² | — | +967.17 / +1062.47 | — | — |
| **A**：J1 裁剪 + TP small | 3256.51 mm² | **3101.12 mm²** | +256.51 / +351.79 | 140/326 放，186 未放 | **2160 mm²**：30×72 / 36×60 / 40×54 / 42×52 / 44×50 |
| **B**：A + 146 个 0603 R/C→0402 | 2855.23 mm² | 2723.98 mm² | −144.77 / −49.49 | 158/326 放，168 未放 | **1900 mm²**：38×50 / 34×56 / 30×64 / 32×60 / 36×54 |
| **C**：B + 电池焊盘 courtyard 压缩* | 2668.03 mm² | 2543.11 mm² | −331.97 / −236.69 | 184/326 放，142 未放 | **1768 mm²**：34×52 / 32×56 / 30×60 / 36×50 / 34×54 |
| **D**：C + 取消全部可选防护（25 个位号） | 2572.18 mm² | 2460.51 mm² | −427.82 / −332.54 | 189/301 放，112 未放 | **1740 mm²**：30×58 / 34×52 / 32×56 / 36×50 |

¹ bbox 口径 = `F.CrtYd` 轴向 bbox（含 0.05mm 线宽），是 MaxRects 装箱使用的
保守面积；它比真实轮廓大（例如 CP_Elec、Molex J8、SOIC、THT 圆形焊盘），
所以本表同时给出多边形面积。  
² 多边形面积 = 真实 `F.CrtYd` 多边形面积（不含线宽）；THT 焊盘下界 = 所有
PTH/NPTH 焊盘在另一面的铜/孔面积（J1 的 22 个焊盘 50.56 + 4 个排针 29.72 +
J9 7.43 + PAD1/2 79.38 + PAD3 7.85 + RV1 7.0 = 181.93 mm²），**不含任何
间距余量**。J1 裁剪后多边形面积按 127.42 mm² 计。  
³ 装箱结果与最小板尺寸来自 `rectpack.py` 的 bbox MaxRects（0/90°、双面、
0.3mm 板边、J1 固定、核心板下仅低矮件、THT 焊盘对侧避让）。真实多边形轮廓
可能比 bbox 装得更紧，本报告没有实现多边形感知装箱；因此 B/C/D 的“最小
可行板”是保守估计，而 A 的 3101.12 mm² 下界已足以直接判定 30×50 不可行。  
\* 压缩仅用于评估：PAD1/PAD2 courtyard 15×11→13×6，PAD3 5×6→4.5×5；实际
PTH/NPTH 焊盘阴影不变。B 的 146 个 0603 含 94 个 `R_0603` 和 52 个 `C_0603`。
A/B/C/D 的 30×50 装箱即使把 courtyard gap 降到 0 也分别剩 166/118/113/86 件
未放，说明面积之外还有 THT 对侧占用、J1 背面 22 个 PTH 焊盘、核心板下仅
低矮件、大焊盘/大器件碎片等硬约束；**不能只看总面积小于 3000 就认为能放**。

**327 件随封装类别面积（A 场景，含 J1 裁剪和 TP small 替换）**：

| 族 | 数量 | 面积 mm² |
|---|---:|---:|
| 电容 | 78 | 594.34 |
| 电阻 | 102 | 578.65 |
| 连接器/开关 | 8 | 458.18 |
| 晶体管（SOT-23 等） | 28 | 440.78 |
| IC | 19 | 378.08 |
| 电池 PAD | 3 | 365.70 |
| J1（裁剪后） | 1 | 133.44 |
| TestPoint | 73 | 121.18 |
| 电感/磁珠 | 8 | 109.53 |
| 二极管/LED | 6 | 65.70 |
| 保险丝 | 1 | 10.93 |

- 高大/需操作件（CP_Elec、排针、连接器、电池 PAD、SW1/SW3、电位器、XAL5030）
  合计约 1032.09 mm²，其余低矮件约 2090.98 mm²；这决定了核心板下区域只能
  由低矮件填充。
- 单是 **B 场景**就改为 0402 的 146 个无源件；这会增加贴片工艺难度/成本，需
  工艺/采购确认。C 场景的电池焊盘压缩会减少导线应力释放余量，必须重新做
  电池线焊接/拉拔/应力释放验证。

### 4.5 可压缩项与可选防护件

**实测/可计算的压缩项（327 实际网表口径）**：

| 压缩项 | 节省面积 | 说明/代价 |
|---|---:|---|
| 全部 0603 R/C→0402（146 个） | **401.28 mm²** | 0402 工艺、返修、焊接成本上升；0402 courtyard 1.93/2.01 mm² |
| 电池 PAD courtyard 压缩 | **187.20 mm²** | PAD1/2 167.35→78 各 (−178.7)，PAD3 31→22.5 (−8.5)；影响电池线应力释放余量 |
| 取消 UART 防护组（D5/D6/D8、R106–R109、C69–C71、U17、F1） | 57.43 mm² | 牺牲 J8 调试口 ESD/反灌/限流保护；需需求方确认 |
| 取消 IMU SPI ESD 阵列 U13–U15 | 20.55 mm² | 抗静电能力下降 |
| 取消 PWM ESD 阵列 U16 | 6.85 mm² | 舵机接口 ESD 能力下降 |
| 取消 PWM 本地 100nF C72–C75 | 18.92 mm² | 舵机接口局部去耦下降 |
| 取消 IMU OR 门 U12 + C67 | 19.35 mm² | ADXL375 SPI/I²C 防护逻辑变化，需重新评审 |
| 取消 SPI 串阻 R110–R112 | 14.19 mm² | 阻尼/EMI 变差 |
| 可选防护合计（A 场景，原封装） | **137.29 mm²** | 不建议全部取消；仅作为“若坚持 30×50”的候选 |

> 若先做 B 场景 0402 化，上述可选防护件本身也变小，可省面积降为
> **95.85 mm²**（UART 组 38.15、IMU ESD 20.55、PWM ESD 6.85、PWM 去耦
> 7.72、OR 门 16.55、SPI 串阻 6.03）；这也是 D 场景 bbox 面积从 C 的
> 2668.03 降到 2572.18 的原因。取消全部防护对 30×50 仍不够，且会牺牲调试口/
> 接口 ESD、反灌保护与舵机去耦，不建议作为方案。

其他可进一步评估但未计入上表的压缩项：
- 7 个 1206 电阻（R40/R28/R63/R66/R69/R72/R97）改 0603：约 43.4 mm²（6.2/个，
  需重新做功率/浪涌核算）；
- 12 个 0805 电容 + 1 个 1210 电容降封装：约 70 mm²（需电压/直流偏压核算）；
- 缩小 J1 排母 courtyard 边距 0.3→0.15mm：约 23.6 mm²（装配余量减少）；
- 板边余量 0.3→0.2mm：可用面积 +31.6 mm²，但铜到板边规则需要同步降到
  0.2mm（JLC 4 层通常按 0.3mm 更稳妥）；
- J8 换更小的 4P 连接器（当前 83.0 mm²）：可能再省 ~50 mm²，但连接器选型/
  插拔/线束需重做；
- 取消/减少 TP：需求方已明确不减少 TP 数量，且要把 TP 从 1.2 缩到 1.0 只省
  约 17 mm²，收益有限且失去装配余量。

**结论**：把 0402 化、电池 PAD 压缩、全部可选防护取消都用上（D 场景），
bbox 面积 2572.18 mm²、多边形面积 + 焊盘下界 2460.51 mm²；距 2904.7 mm²
可用名义上还有约 444 mm²，但 30×50 的 bbox 装箱在 gap 0 仍剩 86 件，按
0.1mm 间距的最小可行板仍要约 **1740 mm²**（30×58 / 34×52 / 32×56 等）。
也就是说，**即使牺牲全部可选防护，本报告也没有在 30×50 内完成 327 件的
布局；而取消全部防护本身不可接受**。30×50 不是“再省一点点”能解决的问题，
必须放宽尺寸、削减位号/测试点、或改变结构包络。

### 4.6 30×50 布局/布线演示（289 基线 + 0402 压缩）

**为什么不是 327 件**：327 件在 30×50 无合法放置（见 4.4），无法据此布线。为使
“30×50 布局/布线”有可验证的工程结果，使用 289 基线网表做极限压缩演示：

- 参数：J1 courtyard 裁剪（进场边距 0.3mm）；73 个 TP 用 1.1mm 方形 courtyard；
  **全部 125 个 0603 R/C→0402**（`placement_30x50_0402.overrides.json`）；
  courtyard gap 0.18mm、板边 0.3mm；J1 固定正面顶部（rot 90，center 15,11.8）；
  正面核心板投影下只放低矮件；THT 焊盘对侧避让。
- 装箱：MaxRects 放满 288 个非 J1 器件；板面 **正面 90 / 背面 199**；全部
  在板框内（out-of-bounds 0）。
- 额外后处理：SW1 的 Y +0.06mm。原因：旧 XT30（J2）与旧 `SW_2P3T`（SW1）
  占位封装无 courtyard，pad 贴 bbox 边；J2.1（B+，HighCurrent 0.20mm 间距）
  与 SW1.8 在 0.18mm 间距下实测只有 0.18mm 铜距，平移 0.06mm 后 DRC 通过。
  这是旧占位封装的遗留问题；合并后 J2 删除、SW1 换新封装，自然消失。
- DRC 基线：`drc_baseline.json` — **0 error / 517 warning / 499 unconnected**。
  warning 明细：silk_overlap 199、silk_over_copper 199、
  lib_footprint_mismatch 73（TP 变体）、silk_edge_clearance 43、
  lib_footprint_issues 3。
- 布局/布线结果：

| 阶段 | 结果 |
|---|---|
| DSN | 4 层、124 网、665 引脚、5 个网络类；单 pad 网 12 个；无 zone |
| Freerouting（1 pass，4 threads，optimizer off） | 206 s（fanout 33.7 s + 自动布线 pass 163.5 s）；fanout 仅 **338/623（54.3%）** 逃逸；1 个 violation；355 unrouted；SES 63,072 bytes |
| SES 回导 | 678 tracks、53 vias、1148.84 mm 走线、53 个网络有走线；未连接 541→355 |
| 回导后 DRC | **3 error**（B+ 走线到 C26 pad 0.173mm < 0.20mm；过孔距板边 0.274mm < 0.30mm；B+ 过孔孔环 0.05mm < 0.10mm），517 warning，355 unconnected |
| 导出 | Gerber 12 文件、Excellon 1 文件、position.csv；返回码 0 |

- **主要问题**：30×50 双面密排、J1 排母 + 73 TP + 大量 0402/0603 小间距使
  Freerouting fanout 只有 54.3%；4 层 0.6/0.3mm 过孔、0.18mm courtyard gap 与
  HighCurrent 0.8mm 宽线/0.2mm 间距叠加；GND 是大网络（141 pad）但未利用
  In1 平面做回流；SES 回导结果仍有 3 个 DRC error，且 355 未连接，不能作为
  可投板结果。
- **可继续尝试的自动布线参数**：增大间距/板面积；更多 pass（80×100 从 1 pass
  的 153 降到 4 passes 的 75 未连接，耗时约 6 分钟）；对关键网络/电源手工布线；
  将 GND 改为“铺铜 + 忽略 GND 网络类”的流程（需同时解决 SMD GND 焊盘过孔）；
  考虑 via-in-pad（需板厂填孔/盖帽工艺）；最终关键板仍建议人工/半自动布线。

### 4.7 给 lead 的决策建议

1. **30×50mm 作为硬性 MUST 与 327 件当前封装/测试点方案不相容**。按实际
   网表和实际库，即使采用 J1 trim + TP small：bbox 面积比 30×50 双面毛面积
   多 256.5 mm²；按更乐观的多边形净面积 2919.19 mm² 加 THT 焊盘对侧投影下界
   181.93 mm² = 3101.12 mm²，仍超过 3000 mm²。这不是“摆得不够紧凑”，是
   面积、THT 对侧占用、J1 背面焊盘和装配余量的硬冲突。
2. 最小可行板尺寸（0.1mm courtyard gap、0.3mm 板边、THT 对侧避让、核心板下
   仅低矮件）：
   - **A 场景**（只做 J1 trim + TP small）：约 **2160 mm²**（30×72、36×60、
     40×54、42×52、44×50）；
   - **B 场景**（+全部 0603→0402）：约 **1900 mm²**（38×50、34×56、32×60、
     30×64、36×54）；
   - **C 场景**（+电池 PAD courtyard 压缩）：约 **1768 mm²**（34×52、32×56、
     36×50、30×60）。
   - **D 场景**（+取消全部可选防护，仅作下限）：约 **1740 mm²**（30×58、
     34×52、32×56、36×50），而且取消全部防护不可接受。
   30×50 是 1500 mm²，比 A/B/C/D 分别小约 660/400/268/240 mm²。
3. 若必须 30×50，必须同时做以下至少一项**结构性**改动，且不能只靠“取消防护”
   凑数：
   - 放宽板尺寸/整体包络（至少按 ~34×52 的 0402+紧凑焊盘方案评估）；
   - 减少位号（例如进一步减少 TP 数量、取消/合并可选防护与连接器、优化
     电池焊盘结构）；
   - 改变结构（例如核心板与载板的叠层/连接方式、允许核心板更大悬出等，
     但不能突破总包络）。
   注意：D 场景已把全部可选防护取消，30×50 的装箱仍失败（0.1mm 间距最小约
   1740 mm²），所以“取消防护”本身不能解决 30×50；必须做上面至少一项结构性
   改动。
4. 建议优先让结构/需求方确认 30×50 是否可放宽到 **~34×52–36×50**
   （0402+紧凑焊盘，C 场景）或 **~38×50–34×56**（B 场景，不压缩电池焊盘）
   或 **~30×72 / 40×54**（A 场景，保留 0603 与电池焊盘原 courtyard）；
   在得到结论前，不要把 30×50 的 289+0402 演示当成最终 327 布局。

---

## 5. 80×100 对照布线与工具链稳定性

同一 289 基线网表、自动 shelf 放置（289 件全部正面、无重叠）、4 层、无
zone；用于验证工具链并对比密度影响。

| 项 | 1 pass | 4 passes |
|---|---|---|
| 基线 DRC | 0 error / 412 warning / 499 unconnected | 同 |
| Freerouting 设置 | 1 pass，2 threads，optimizer off | 4 passes，4 threads，optimizer off |
| fanout | 570/623（91.5%），7.6 s | 同 |
| 自动布线 | pass1 79.4 s，153 unrouted，0 violation | 79.4 / 101.5 / 94.5 / 88.6 s；终态 75 unrouted，0 violation |
| 回导 | 1826 tracks / 260 vias / 4787.17 mm / 89 网 | 3515 tracks / 450 vias / 8603.94 mm / 106 网 |
| 未连接（connectivity / DRC） | 153 / 153 | 75 / 75 |
| 回导 DRC | 8 error（板边 3、孔环 5），412 warning | 13 error（板边 10、孔环 3），412 warning |
| 导出 | 成功（12 Gerber + 1 drill + position） | 成功 |

结论：工具链本身可重复；在更宽松的 80×100 板上 fanout 91.5%、更多 pass 能
显著减少未连接（153→75），但 1–4 pass 仍不能全布完，且自动布线会留下板边/
孔环类 DRC error，必须人工清理。30×50 演示的 fanout 仅 54.3%，说明密度是
决定性因素。

---

## 6. GND/电源平面、zone 与 Freerouting

### 6.1 实测行为

- **zone 会被 DSN 导出**：在演示板上加 GND zone（F.Cu/In1.Cu/In2.Cu/B.Cu
  各一块，0.5mm 内缩、0.3mm clearance、热焊盘）并填充后，
  `ExportSpecctraDSN()` 生成的 DSN 中出现：
  ```
  (plane GND (polygon In1.Cu 0  500 -500  29500 -500  29500 -49500  500 -49500  500 -500))
  ```
  每个铜层各一条 `(plane GND (polygon ...))`；zone 不是以 wire 形式导出，而是
  作为 plane/conduction area。
- **Freerouting 仍会处理 GND 引出**：3 电阻 + In1 GND zone 的小型对照实验中
  （2 passes，0.1 s），DSN 含 `(plane GND ...)`，但 SES 仍为 GND 生成了短的
  F.Cu 走线 + 过孔（如 `net GND` 下 2 条短 wire + 2 个 via），同时布了 A/B
  网络。也就是说 Freerouting 不会自动“完全不布 GND”；它会把 GND pad 通过
  过孔/短线接到平面。不能假定“有 zone 就不需要 GND 走线”。
- **SES 回导后旧 zone 不可信**：把已填充 4 层 GND zone 的板子回导一个 SES
  后直接 DRC：727 error / 327 unconnected；用
  `kicad-cli pcb drc --refill-zones` 重铺后降到 131 error / 332 unconnected。
  旧填充与新走线/过孔的空间关系已经不成立，**回导后必须重新填充 zone 再做
  DRC**（Python：`pcbnew.ZONE_FILLER(board).Fill(board.Zones())`；命令行：
  `kicad-cli pcb drc --refill-zones`）。重铺后未连接数可能变化（327→332），
  需以重铺后的 DRC/连通性为准。

### 6.2 建议的 4 层电源/地策略

- **推荐叠层功能分配**：
  - F.Cu：信号 + 局部功率/电源扇出；B.Cu：信号 + 局部功率；In1.Cu：完整
    GND 平面（主回流）；In2.Cu：电源平面/分块（5V_BUCK、5V_CORE、SV/5V 舵机、
    BAT/V_CUT 等）或必要时做第二参考地；不推荐把 In1 切成信号层。
  - 功率路径（B+/BAT_N/BAT_SW/V_CUT、5V_CORE、V_SERVO/SV_BUCK）优先用
    zone/铜皮 + 多过孔换层，而不是 0.8mm 单根走线。HighCurrent 类的 0.8mm
    只是自动布线的占位；5A 连续电流在 1oz 外层需要明显更宽的铜箔/2oz/开窗
    加锡，需按 IPC-2152/板厂数据核算并实测温升。
- **zone vs 全布线**：
  - 对 4 层板，GND 首选整板 In1 平面 + F/B 局部铺铜 + 缝合过孔；电源用
    In2 分块 + 关键器件附近局部铺铜。不要把 GND 全部交给 Freerouting 的细
    走线，也不要把所有电源都当普通信号布线。
  - 先用 Freerouting 布信号（F/B 为主）和必要的电源引出，再按最终铜箔边界
    生成/填充 GND/电源 zone，重铺铜后跑 DRC 和连通性；zone 的间距、热焊盘
    连接、孤岛、缝合过孔需人工/KiCad 规则控制。
  - 也可以使用 `--router.autorouter.ignore_net_classes=GND` 让 Freerouting
    跳过 GND 类；但这样 SMD GND 焊盘不会自动打孔，必须保证 F/B 铺铜能连到
    它们或手工加 GND 过孔；否则 GND 会在 DRC 中大量未连接。
- **DSN 中的 zone**：KiCad 10 把填充后的 zone 导出为 plane；Freerouting 的
  autorouter 会把它当作平面/铜区参与判定，但仍可能产生 GND 过渡过孔。
  正式流程建议：不要在布信号前依赖未被验证的 zone 拓扑；先规划叠层和
  plane 分区，布完信号后统一铺铜、重铺、DRC、再按需修补。
- **后处理**：SES 回导后顺序建议：
  1) `ImportSpecctraSES`；2) 检查/删除 Freerouting 产生的板边、孔环、间距
  违规走线；3) 生成/调整 zone 并 `ZONE_FILLER.Fill()`；4) `kicad-cli pcb drc`
   （可加 `--refill-zones`）；5) 人工检查丝印/装配/3D；6) 用最终板重新导出
  Gerber/钻孔/position。

---

## 7. 后续正式布局/布线接口与建议

### 7.1 placement 表接口

- **CSV**（`ref,x_mm,y_mm,rot_deg,side`）：坐标为板框坐标系，板框从 (0,0) 到
  (W,H)，Y 向下；`side=front|back`；`rot_deg` 为逆时针角度（在 Flip 前）。
  生成板时：`SetPosition` → `SetOrientationDegrees(rot)` → 背面再
  `fp.Flip(fp.GetPosition(), FLIP_DIRECTION_LEFT_RIGHT)`。注意 KiCad 对背面
  器件会显示镜像后的 orientation（如某些 0° 件显示 180°），这是 Flip 的正常
  语义。
- **JSON** 也支持（`{"placements":[...]}`、列表、`{ref:{x,y,rot,side}}`）。
- `board_builder.py --placement <file> --placement-strategy table`：
  - 表必须覆盖所有位号；缺失会报错，不静默移动；
  - `--placement-strategy auto` 允许对缺失位号自动补放（仅用于测试）；
  - 支持 `--placement` 与 `--footprint-overrides` 组合，用于评估/演示；
  - 正式布局时由 layout 负责人提供完整 placement 表，工具负责建板、net、
    footprint 变体、DSN/DRC/导出。
- `--j1-courtyard`、`--j1-margin`、`--tp-courtyard` 仅用于测试/可行性；正式板
  应直接使用 fork 后的 J1 封装和 small TP 封装，并在原理图/网表中切换 TP。

### 7.2 4 层叠层、线宽/间距/过孔/网络类建议

**叠层（1.6mm，4 层）**：F.Cu 1oz 0.035 / PP 0.2104 / In1 0.5oz 0.018 /
Core 1.0732 / In2 0.5oz 0.018 / PP 0.2104 / B.Cu 1oz 0.035；εr≈4.5。若走
5A 或温升紧，考虑外层 2oz、开窗加锡/露铜、铜厚与过孔按载流重新计算。叠层和
板厚必须按最终板厂工艺确认。

**网络类建议（在已有默认值上按实际板宽/工艺调整）**：

| 网络类 | 适用网络 | 线宽 | clearance | 过孔 | 说明 |
|---|---|---:|---:|---|---|
| Default | 普通信号（SPI/UART/GPIO/模拟） | 0.15–0.20mm | 0.15mm | 0.6/0.3 | 本次 auto-route 用 0.20/0.15；信号尽量 45°、短 |
| Power3V3 | 3V3_CORE / 3V3_IMU | 0.30mm | 0.15mm | 0.6/0.3 | 去耦电容就近；可局部铺铜 |
| Power5V | 5V_BUCK/CORE/IND、SV_BUCK、V_SERVO、CHG_VIN | 0.50mm | 0.20mm | 0.8/0.4 | 2A 级；关键路径用铜皮/多过孔，不依赖 0.5mm 单线 |
| HighCurrent | B+、BAT_N、BAT_SW、V_CUT | 0.8mm（占位） | **0.20mm** | 1.0/0.5 或多过孔 | 5A 主回路生产需宽铜皮/2oz/开窗；**clearance 不能 >0.20mm**（U1 QFN 0.4mm pitch 的 pad 间隙就是 0.20mm） |
| GND | GND | —（平面） | 0.20mm | 0.8/0.4（缝合） | 以 In1 完整 GND 平面 + 缝合过孔为主；不靠细走线 |

- **间距**：JLC 4 层常规可做 0.1mm L/S；本设计建议 Default 0.15mm、功率
  0.20mm；如工艺/成本允许，信号 0.15/0.15 足够。不要把 HighCurrent 设到
  0.25mm 以上（QFN 约束）。
- **过孔**：信号 0.6/0.3（孔环 0.15）、功率 0.8/0.4（0.20）、大电流
  1.0/0.5 或多颗并联/阵列；孔环最小规则 0.10mm（JLC 常规），设计时建议
  ≥0.15mm；如用 via-in-pad 必须确认树脂塞孔/盖帽工艺。
- **规则**：在 `.kicad_pro` 的 `board.design_settings.rules` 中明确
  `min_clearance=0.15`、`min_track_width=0.15`、`min_via_diameter=0.6`、
  `min_via_annular_width=0.1`、`min_through_hole_diameter=0.3`、
  `min_copper_edge_clearance=0.3`、`min_hole_clearance=0.25` 等；DNP 器件、
  测试点、安装/装配规则单独处理。
- **电源完整性/热**：5V_CORE 峰值约 1.5–2A、V_SERVO 2A、B+ 峰值 2.5–3A+；
  输入/输出电容、电感、MOS 的热与环路面积按电气报告执行；本工具链不替代
  电气/热仿真。

### 7.3 丝印、装配、3D 建议

- **丝印**：自动放置后基线有 199 对 `silk_overlap` 和 199 对
  `silk_over_copper`；正式布局需：
  - 将 REF 文字移到器件旁/框内无焊盘区，按器件尺寸统一字高（如 0.8mm）；
    位号观察方向一致；隐藏 Value（保留在 Fab）。
  - 避免丝印压焊盘/开窗；用 `silk_edge_clearance` 0.0–0.2mm 规则复核。
  - 保险丝/二极管/LED/电池正负/连接器 Pin1 用明确极性标识；PAD1 标注 B+、
    PAD2 标注 B−=GND、PAD3 标注 BM；J8 Pin1 标注 RXD；J9 Pin1/2/3 标注。
- **装配**：`kicad-cli pcb export pos --side both --format csv --units mm`
  已验证导出；注意 KiCad position 的 Y 方向/坐标约定，贴片厂导入前需转换并
  核对 DNP（如 C79 DNP）和板边/拼板。J1 两排排母、J9 HX25418、SW1 新拨柄、
  J8 插口方向的 3D/装配检查必须在结构报告中完成。
- **3D**：本阶段未做 3D 干涉；工作副本自行绘制的新封装（BATT_PAD_*、
  HX25418-3A、SW_JS203011SCQN、PicoMini、TestPoint small）需要补/核对 3D
  模型；J8 标准 Molex 有官方 3D。必须检查：
  - 核心板 28.14×21.0mm 与 J1 排母的 30×50 包络、Type-C/microSD 朝向与
    操作空间；
  - 核心板下低矮件高度（≤ 约 6–7mm，按 8.5mm 排母高度留余量）与散热；
  - 电池线（PAD）、J8 UART 插头、J9 触发插头、舵机插头、SW1 拨柄、3D 打印
    夹紧件的夹持/走线/插拔空间；
  - 底部器件与整机高度、重心；
  - D4/C79 等 DNP 元件的装配图标识。
- **封装库一致性**：DRC 的 `lib_footprint_issues` 来自输出目录无
  `fp-lib-table`；正式流程应在 KiCad 工程中打开板子并确保 fp-lib-table 可解析
  DartVision/Switch_Slide，或把定制库随项目一起走。TP/J1 的临时变体在正式
  板上不应存在（否则会有 footprint 与库不一致 warning）。

---

## 8. 已知限制与风险

1. **30×50 与 327 件不相容**：这是本报告最重要的风险/结论；任何把 289+0402
   演示当成“327 已能在 30×50 布通”的解读都是错误的。
2. **工作副本仍可能变化**：网表/库若有小改，需重跑 `merged_eval.py`；工作
   副本哈希见报告头。`BATT_PAD_*`、`HX25418-3A`、`SW_JS203011SCQN`、
   `TestPoint_Pad_D1.0mm_small` 为新封装，3D/装配/采购尚未全部闭环。
3. **BOM 计数核对**：本报告以工作副本 327 件为准；基线 03 报告的“40 个新增”
   实际含 7 个只是改值（R59–R61、R62/R65/R68/R71），合并后真正的 43 个新增与
   同号冲突重排由 master plan 统一为 U18/U19、R113/R114、C76–C81 等；如工作
   副本仍有位号变化，以重导网表为准。
4. **自动布线仅部分完成**：30×50 演示 1 pass 355 未连接、3 个 DRC error；
   80×100 4 passes 仍 75 未连接、13 个 DRC error（板边/孔环）；未验证
   via-in-pad、GND 忽略、zone-first 等更高级流程。
5. **zone/铺铜未自动化**：`pcb_flow.py` 不自动加 zone；DSN 导出会把 zone 当
   plane；回导后必须重铺，KC 的 `ZONE_FILLER` 与 `--refill-zones` 已验证。
6. **自动放置只用于测试**：`placement.py`/`rectpack.py` 的摆放是为工具链和
   可行性研究服务，不是正式布局；未考虑热、环路、EMI、连接器朝向、3D、
   装配顺序、测试点可达性（尤其核心板下的 TP）。
7. **DRC warning 噪声**：自动放置/临时变体带来的丝印、库一致性 warning 在
   演示板上未清理；正式板应做到 warning 也逐项关闭或记录豁免。
8. **未做原理图一致性/ERC**：板子由网表生成，未做 `--schematic-parity`；
   工作副本的 ERC 0/0 由 lead 侧提供，本阶段未独立复跑。
9. **Gerber/钻孔/position 已可导出，但未做拼板、钢网、阻抗、DFM 和板厂
   工艺签核**；position 的 Y 方向/单位/DNP 需按贴片厂要求转换。
10. **SWIG/KiCad 10 API 注意点**：`GetCourtyard()`/`GetBoundingBox()` 在
    某些调用顺序下返回 opaque `SwigPyObject`；`FootprintLoad` 之前若先创建并
    销毁临时 `BOARD` 会导致后续加载异常（本工具已规避）；这些属于
    KiCad 10.0.9 Python 绑定缺陷，升级 KiCad 时需回归。

---

## 9. 复现与证据索引

**脚本用法**见 `README.md`；本轮关键命令：

```bash
cd /home/lou/文档/RV1103载板_工具/pcbgen
python3 merged_eval.py --out /tmp/merged_actual.json
python3 feasibility.py --out /tmp/feasibility.json --demo-placement /tmp/demo_placement.csv
python3 pcb_flow.py run --out-dir /tmp/flow30x50 --name dartvision_30x50_demo \
  --placement /tmp/demo_placement.csv --placement-strategy table \
  --footprint-overrides /tmp/demo_placement.overrides.json \
  --j1-courtyard trim --j1-margin 0.3 --tp-courtyard 1.1 \
  --passes 1 --threads 4 --timeout 300
```

**证据文件**（`pcbgen/artifacts/`）：

- `merged_actual_327/merged_actual.json`：327 实际网表 SHA-256、审计、A/B/C/D
  面积/装箱/最小板尺寸、可选防护面积
- `merged_actual_327/estimate_289_to_327.json`：289 基线按计划估算（与 A/B/C/D
  实际值对照；实际值优先）
- `demo_30x50/`：placement/overrides、DSN、SES、回导前后板子、DRC JSON、
  flow_report、Freerouting 日志、Gerber/钻孔/position
- `control_80x100_1pass/`、`control_80x100_4pass/`：80×100 对照板的 DSN/SES、
  布线日志、DRC/导出
- `README.md`：全部参数与命令

**主要数值速查**：

| 指标 | 数值 |
|---|---:|
| 基线 289：器件/网络/节点 | 289 / 124 / 663 |
| 合并 327：器件/网络/节点 | 327 / 139 / 770 |
| J1 courtyard：原→裁剪 | 645.54 → 133.44 mm²（释放 512.1） |
| 核心板投影 / 投影下净可用 | 590.94 / 457.5 mm² |
| 73 TP：旧→small | 4.38 → 1.66 mm²/个（释放 198.56） |
| 327 场景 A：bbox / 多边形+THT 下界 | 3256.51 / **3101.12 mm²**（>3000） |
| 327 场景 A 最小可行板（bbox 装箱） | ~2160 mm²（30×72 / 36×60 / 40×54 等） |
| 327 场景 B（+0402 146 个） | bbox 2855.23 / 下界 2723.98 mm²；最小 ~1900 mm²（38×50 等） |
| 327 场景 C（+紧凑电池 PAD） | bbox 2668.03 / 下界 2543.11 mm²；最小 ~1768 mm²（34×52 等） |
| 327 场景 D（+取消全部可选防护） | bbox 2572.18 / 下界 2460.51 mm²；最小 ~1740 mm²（30×58 / 34×52 等） |
| 289+0402 的 30×50 演示基线 DRC | 0 error / 517 warning / 499 unconnected |
| 该演示 Freerouting 1 pass | 206 s；678 tracks / 53 vias / 1148.84 mm；355 unconnected；3 DRC error |
| 80×100 1 pass / 4 passes | 153 / 75 unconnected；3515 tracks / 450 vias（4 pass） |
