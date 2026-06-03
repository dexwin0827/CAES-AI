# 第 1 周工作记录与使用说明

日期：2026-06-03

## 1. 工作记录总览

本周围绕 `第1周详细执行计划_环境资料学习与最小数据闭环.md` 完成第一周最小工程闭环。核心结果是：项目环境可运行，变量表可解释，正常工况数据可生成，图表可复现，Notebook 可执行，周报可用于汇报。

| 部分 | 做了什么 | 怎么用 | 效果和结果 |
| --- | --- | --- | --- |
| 环境配置 | 建立 `.venv` 并安装数据分析、绘图、Notebook 和基础 ML 包 | 使用 `.venv\Scripts\python.exe` 作为解释器 | 所有 Week 1 包导入成功，`pip check` 无冲突 |
| 项目结构 | 建立标准目录 | 按目录放数据、代码、文档和报告 | 后续任务有清晰工程边界 |
| 变量表 | 编写 CAES 智能运维变量表 | 阅读 `docs/caes_variable_table.md` | 明确 18 个字段、单位、工程含义和异常提示 |
| 文献摘录 | 整理 5 篇本地 CAES 文献的变量依据 | 阅读 `docs/week01_literature_notes.md` | 确认变量表不是凭空设定 |
| 数据生成 | 编写正常工况数据生成脚本 | 运行 `src\data_generation\generate_week1_normal.py` | 生成 10080 行、7 天、1 分钟间隔 CSV |
| 可视化 | 编写绘图脚本 | 运行 `src\visualization\plot_week1_overview.py` | 生成 6 张基础工程曲线 |
| Notebook | 创建数据总览 Notebook | 打开 `notebooks\week01_data_overview.ipynb` | 可交互查看数据、统计和曲线 |
| 工程检查 | 输出趋势检查报告 | 查看 `reports\week01_engineering_checks.md` | 验证充电升压、放电降压、功率模式正确 |
| 一键复现 | 编写流水线脚本 | 运行 `scripts\run_week01_pipeline.py` | 一次命令复现数据、图表、Notebook |

## 2. 环境配置

### 做了什么

建立项目 Python 虚拟环境：

```text
.venv
```

安装并验证以下包：

```text
numpy
pandas
matplotlib
plotly
jupyter
notebook
scikit-learn
pyyaml
tqdm
streamlit
```

环境验证脚本：

```text
scripts/verify_environment.py
```

### 怎么用

验证环境：

```powershell
cd M:\codex\codex-压缩空气储能\caes-ai-digital-twin
.\.venv\Scripts\python.exe scripts\verify_environment.py
```

在 VS Code 或 Cursor 中选择解释器：

```text
M:\codex\codex-压缩空气储能\caes-ai-digital-twin\.venv\Scripts\python.exe
```

### 效果和结果

验证输出显示所有核心包均为 `[OK]`，环境可用于第一周的数据生成、绘图、Notebook 和后续 baseline 建模。

## 3. 项目结构

### 做了什么

建立目录：

```text
data/raw
data/processed
data/synthetic
notebooks
src/caes_model
src/data_generation
src/anomaly_detection
src/health_index
src/rag_assistant
src/visualization
docs
reports
app
scripts
```

### 怎么用

- `data/synthetic`：保存仿真/合成数据；
- `notebooks`：保存探索性分析；
- `src/data_generation`：保存数据生成脚本；
- `src/visualization`：保存可视化脚本；
- `docs`：保存变量表、环境说明和技术文档；
- `reports`：保存周报、图表和实验记录。

### 效果和结果

项目已经从散乱资料文件夹变成一个可持续推进的科研工程项目。后续每周新增模块时可以直接按目录归档。

## 4. 变量表

### 做了什么

编写：

```text
docs/caes_variable_table.md
```

变量表包含：

- 18 个数据字段；
- 每个字段的单位；
- 工程含义；
- 正常变化趋势；
- 异常提示；
- 第一周正常工况设定；
- 后续换热器退化扩展逻辑。

### 怎么用

打开变量表：

```powershell
Get-Content docs\caes_variable_table.md -Encoding UTF8
```

后续做数据生成、故障注入、模型训练时，应先检查新增字段是否写入变量表。

### 效果和结果

变量表解决了“到底监测哪些量”的问题，也避免 AI 模型脱离工程背景。它是后续数据生成、异常检测和论文变量解释的基础。

## 5. 正常工况数据生成

### 做了什么

编写脚本：

```text
src/data_generation/generate_week1_normal.py
```

生成数据：

```text
data/synthetic/caes_week1_normal.csv
```

数据字段覆盖压力、温度、流量、功率、效率和状态标签。

### 怎么用

生成默认 7 天数据：

```powershell
.\.venv\Scripts\python.exe src\data_generation\generate_week1_normal.py
```

自定义天数和输出路径：

```powershell
.\.venv\Scripts\python.exe src\data_generation\generate_week1_normal.py --days 14 --output data\synthetic\caes_14day_normal.csv
```

### 效果和结果

生成结果：

| 指标 | 结果 |
| --- | --- |
| 行数 | 10080 |
| 时间范围 | 2026-06-01 00:00:00 到 2026-06-07 23:59:00 |
| 采样间隔 | 1 分钟 |
| 模式 | `charge`、`standby`、`storage`、`discharge` |
| 故障标签 | `normal` |

关键工程效果：

- 充电时储气库压力上升；
- 放电时储气库压力下降；
- 充电时压缩机出口温度升高；
- 充电功率和发电功率不会同时为正；
- 待机/储能阶段流量接近 0。

## 6. 可视化图表

### 做了什么

编写脚本：

```text
src/visualization/plot_week1_overview.py
```

生成图表目录：

```text
reports/week01_figures/
```

图表包括：

```text
01_operation_mode.png
02_cavern_pressure.png
03_compressor_outlet_temperature.png
04_thermal_storage_temperature.png
05_power_curves.png
06_round_trip_efficiency.png
```

### 怎么用

生成图表：

```powershell
.\.venv\Scripts\python.exe src\visualization\plot_week1_overview.py
```

查看图表：

```powershell
Get-ChildItem reports\week01_figures
```

### 效果和结果

图表把 CSV 表格转成了工程现象。通过曲线可以直观看到日循环调度、储气库压力响应、储热温度响应、充放电功率切换和正常效率波动。

## 7. Notebook

### 做了什么

生成 Notebook：

```text
notebooks/week01_data_overview.ipynb
```

并执行验证得到：

```text
notebooks/week01_data_overview_executed.ipynb
```

### 怎么用

打开 Notebook：

```powershell
.\.venv\Scripts\jupyter.exe notebook notebooks\week01_data_overview.ipynb
```

重新生成 Notebook：

```powershell
.\.venv\Scripts\python.exe scripts\create_week01_notebook.py
```

### 效果和结果

Notebook 能读取 CSV、统计数据行数和运行模式、展示变量范围、绘制基础曲线，并给出工程解释。适合组会时现场演示，也适合你自己逐步修改实验。

## 8. 工程检查

### 做了什么

生成：

```text
reports/week01_engineering_checks.md
```

### 怎么用

查看检查结果：

```powershell
Get-Content reports\week01_engineering_checks.md -Encoding UTF8
```

### 效果和结果

关键检查结果：

| 检查项 | 结果 |
| --- | --- |
| 储气库压力范围 | 7.2008-7.5875 MPa |
| 平均充电窗口压力变化 | +0.2888 MPa |
| 平均放电压力变化 | -0.2725 MPa |
| 平均充电功率 | 279.39 MW |
| 平均发电功率 | 201.49 MW |
| 待机/储能平均绝对流量 | 0.259 kg/s |
| 往返效率范围 | 0.6583-0.6784 |

结论：第 1 周数据满足正常 CAES 工况的基本趋势要求，可作为后续故障注入的基线。

## 9. 一键复现脚本

### 做了什么

编写：

```text
scripts/run_week01_pipeline.py
```

它会依次执行：

1. 环境验证；
2. 数据生成；
3. 图表生成；
4. Notebook 创建；
5. Notebook 执行验证。

### 怎么用

运行：

```powershell
.\.venv\Scripts\python.exe scripts\run_week01_pipeline.py
```

### 效果和结果

流水线已成功执行，证明第 1 周成果不是手工拼出来的，而是可以自动复现的。这一点对后续论文实验和代码管理很重要。

## 10. 当前局限

1. 当前数据是趋势级合成数据，不是真实电站数据。
2. 压缩机、储气库、储热和膨胀机模型仍是简化经验规则。
3. 尚未加入物理残差、异常评分和故障类型识别。
4. 尚未根据具体工程项目参数校准。

## 11. 下周怎么接上

第 2 周从换热器退化开始：

```text
正常数据
→ 换热器有效度逐步下降
→ 压缩机出口温度升高
→ 储热过程偏离
→ 系统效率下降
→ 异常评分升高
```

建议新增文件：

```text
src/data_generation/generate_week2_heat_exchanger_fault.py
data/synthetic/caes_week2_heat_exchanger_degradation.csv
notebooks/week02_heat_exchanger_fault.ipynb
reports/week02_fault_case_01.md
```
