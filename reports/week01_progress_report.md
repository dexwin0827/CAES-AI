# 第 1 周进展报告：环境、变量体系与正常工况数据闭环

日期：2026-06-03

## 1. 本周目标

第 1 周目标是完成 CAES-AI 智能运维项目的最小工程闭环：

```text
环境配置
→ 变量体系
→ 正常工况合成数据
→ 基础曲线
→ 工程逻辑检查
→ 下周故障注入准备
```

本周不追求深度学习模型和复杂热力学模型，重点是让项目具备可运行、可复现、可解释的起点。

## 2. 已完成内容

| 模块 | 完成情况 | 关键文件 |
| --- | --- | --- |
| 项目结构 | 已建立标准工程目录 | `data/`、`notebooks/`、`src/`、`docs/`、`reports/`、`app/` |
| Python 环境 | 已完成 `.venv` 配置并验证 | `docs/environment_setup_status.md` |
| 变量体系 | 已整理 CAES 智能运维核心变量 | `docs/caes_variable_table.md` |
| 文献摘录 | 已从本地 5 篇 CAES 文献提取变量依据 | `docs/week01_literature_notes.md` |
| 数据生成 | 已生成 7 天、1 分钟间隔正常工况数据 | `data/synthetic/caes_week1_normal.csv` |
| 可视化 | 已生成 6 张基础曲线 | `reports/week01_figures/` |
| Notebook | 已生成并执行通过 | `notebooks/week01_data_overview.ipynb`、`notebooks/week01_data_overview_executed.ipynb` |
| 工程检查 | 已输出关键统计与趋势解释 | `reports/week01_engineering_checks.md` |
| 一键复现 | 已建立 Week 1 流水线脚本 | `scripts/run_week01_pipeline.py` |

## 3. CAES 系统结构与变量体系

本周采用非补燃式压缩空气储能的简化流程：

```text
电网电能
→ 压缩机
→ 换热器
→ 储热系统
→ 储气库
→ 储热释热
→ 膨胀机
→ 发电机
→ 电网
```

第一周数据字段包含 18 个变量，覆盖：

- 时间与运行状态；
- 储气库压力和温度；
- 压缩机出口压力和温度；
- 储热系统温度；
- 空气质量流量；
- 压缩机功率和发电功率；
- 膨胀机入口状态；
- 换热器、压缩机、膨胀机效率；
- 系统往返效率；
- 故障标签。

变量表详见：`docs/caes_variable_table.md`。

本周同时整理了本地 5 篇文献的摘要级摘录，确认压力、温度、流量、功率、效率、运行状态和故障标签是 CAES 智能运维的合理最小变量集合。文献摘录详见：`docs/week01_literature_notes.md`。

## 4. 数据生成方法

数据生成脚本为：

```text
src/data_generation/generate_week1_normal.py
```

运行命令：

```powershell
.\.venv\Scripts\python.exe src\data_generation\generate_week1_normal.py
```

正常工况调度设定：

| 时段 | 模式 | 工程含义 |
| --- | --- | --- |
| 00:00-06:00 | `charge` | 低谷充电，压缩机耗电，储气库压力上升 |
| 06:00-08:00 | `standby` | 待机，流量接近 0 |
| 08:00-12:00 | `discharge` | 白天高峰放电，膨胀发电 |
| 12:00-18:00 | `storage` | 储能保持，储热温度缓慢衰减 |
| 18:00-22:00 | `discharge` | 晚高峰放电 |
| 22:00-24:00 | `storage` | 夜间储能保持 |

数据规模：

| 指标 | 结果 |
| --- | --- |
| 行数 | 10080 |
| 时间范围 | 2026-06-01 00:00:00 到 2026-06-07 23:59:00 |
| 采样间隔 | 1 分钟 |
| 运行模式 | `charge`、`standby`、`storage`、`discharge` |
| 故障类型 | 全部为 `normal` |

模式分布：

| 模式 | 样本数 |
| --- | ---: |
| `charge` | 2520 |
| `standby` | 840 |
| `storage` | 3360 |
| `discharge` | 3360 |

## 5. 可视化结果

生成的图表位于：

```text
reports/week01_figures/
```

图表清单：

| 图表 | 文件 | 说明 |
| --- | --- | --- |
| 运行模式曲线 | `01_operation_mode.png` | 展示充电、待机、储能、放电的日循环 |
| 储气库压力曲线 | `02_cavern_pressure.png` | 充电升压、放电降压 |
| 压缩机出口温度曲线 | `03_compressor_outlet_temperature.png` | 充电时显著升高，非充电接近环境温度 |
| 储热温度曲线 | `04_thermal_storage_temperature.png` | 充电升高，放电/储能阶段降低或衰减 |
| 功率曲线 | `05_power_curves.png` | 压缩机功率只在充电时为正，发电功率只在放电时为正 |
| 往返效率曲线 | `06_round_trip_efficiency.png` | 正常工况下小幅波动 |

## 6. 工程逻辑检查

自动检查结果见：

```text
reports/week01_engineering_checks.md
```

关键结果：

| 检查项 | 结果 |
| --- | --- |
| 储气库压力范围 | 7.2008-7.5875 MPa |
| 平均每个充电窗口压力变化 | +0.2888 MPa |
| 平均放电压力变化 | -0.2725 MPa |
| 平均充电功率 | 279.39 MW |
| 平均放电功率 | 201.49 MW |
| 待机/储能阶段平均绝对流量 | 0.259 kg/s |
| 往返效率范围 | 0.6583-0.6784 |

结论：

1. 充电阶段储气库压力上升，符合 CAES 储气逻辑。
2. 放电阶段储气库压力下降，符合膨胀发电过程。
3. 压缩机功率只在充电阶段为正，发电功率只在放电阶段为正。
4. 待机/储能阶段流量接近 0，符合无主动充放气假设。
5. 当前数据可以作为第 2 周换热器退化故障注入的正常基线。

## 7. 当前假设与局限

当前数据生成器是工程趋势级模型，不是高保真热力学仿真器。

主要假设：

1. 储气库压力由充放电功率和流量趋势驱动，没有引入复杂洞穴传热和渗流模型。
2. 储热温度由充电吸热、放电释热和自然热损失共同决定。
3. 压缩机、膨胀机、换热器效率只做正常小幅波动。
4. 环境温度采用昼夜周期波动。
5. 第 1 周没有故障，所有样本均为 `normal`。

主要局限：

1. 不能直接代表真实电站数据；
2. 设备参数还没有用文献或工程资料校准；
3. 尚未引入异常评分、故障标签和物理残差；
4. 尚未区分多级压缩、多级换热和真实储热介质特性。

## 8. 使用方式

一键复现第一周成果：

```powershell
cd M:\codex\codex-压缩空气储能\caes-ai-digital-twin
.\.venv\Scripts\python.exe scripts\run_week01_pipeline.py
```

单独生成数据：

```powershell
.\.venv\Scripts\python.exe src\data_generation\generate_week1_normal.py
```

单独生成图表：

```powershell
.\.venv\Scripts\python.exe src\visualization\plot_week1_overview.py
```

打开 Notebook：

```powershell
.\.venv\Scripts\jupyter.exe notebook notebooks\week01_data_overview.ipynb
```

## 9. 下周计划

第 2 周建议注入第一个故障：换热器退化。

故障逻辑：

```text
换热器有效度下降
→ 压缩空气冷却不足
→ 压缩机/换热器出口温度偏高
→ 储热系统吸热效率下降
→ 系统往返效率下降
→ 异常评分升高
```

建议新增交付物：

```text
src/data_generation/generate_week2_heat_exchanger_fault.py
data/synthetic/caes_week2_heat_exchanger_degradation.csv
notebooks/week02_heat_exchanger_fault.ipynb
reports/week02_fault_case_01.md
```
