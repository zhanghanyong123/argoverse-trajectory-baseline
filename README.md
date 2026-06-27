# Argoverse Trajectory Forecasting Baseline

一个面向简历展示的自动驾驶轨迹预测 baseline 项目。项目基于 Argoverse 1 forecasting 任务形式：输入目标车辆过去 20 帧历史轨迹，预测未来 30 帧轨迹，并完成 baseline 推理、ADE/FDE/minADE/minFDE/MR 指标评估和轨迹可视化。

## Highlights

- 支持读取 Argoverse 1 forecasting 风格 CSV 文件
- 实现 Constant Velocity 和 Constant Acceleration 轨迹预测 baseline
- 支持 K=6 多候选轨迹，用于计算 minADE / minFDE
- 输出 `summary.json`、`metrics.csv` 和 Markdown 实验表
- 可视化历史轨迹、真实未来轨迹和预测轨迹
- 附带 demo 数据生成逻辑，Windows 下也可以直接跑通

## Data and License Notice

本仓库代码为原创实现，使用 MIT License。Argoverse 1 数据本身不随仓库提交；官方数据和文档使用 Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International Public License，Argoverse 代码/API 使用 MIT License。

本项目中的 sample 指标和轨迹图来自 Argoverse 1.1 Motion Forecasting sample 数据的实验结果，仅用于学习、研究和简历展示。请勿将官方数据压缩包、解压后的 CSV 或完整数据集提交到 GitHub。

Argoverse 1.0/1.1 数据 attribution：

```text
© 2018-2019 Argo AI, LLC
```

## Task Definition

轨迹预测任务可以抽象为：

```text
past trajectory:   shape = [20, 2]
future trajectory: shape = [30, 2]
model output:      shape = [K, 30, 2]
```

其中 `[x, y]` 表示车辆在城市坐标系下的位置。当前项目只使用目标车辆 `AGENT` 的历史轨迹，不使用地图、车道线或周围车辆信息，因此它是一个轻量 baseline，而不是复杂 SOTA 模型。

## Quick Start

第一次运行可以先生成一个小型 Argoverse-like demo 数据集：

```bash
python run_baseline.py --make-demo
```

如果你下载了官方小样例 `forecasting_sample.tar.gz`，推荐用它替代 demo 数据：

```bash
python scripts/prepare_sample_data.py --archive forecasting_sample.tar.gz --output-dir data/argoverse_sample
python scripts/inspect_dataset.py --data-dir data/argoverse_sample
python run_baseline.py --data-dir data/argoverse_sample --output-dir results_sample_compare --methods constant_velocity constant_acceleration
```

运行后会生成：

```text
results/summary.json        # 平均指标
results/metrics.csv         # 每条 sequence 的指标
results/results_table.md    # Markdown 实验结果表
results/figures/*.png       # 轨迹预测可视化
```

如果你已经下载 Argoverse 1 forecasting CSV 文件，可以运行：

```bash
python scripts/inspect_dataset.py --data-dir data/argoverse/train/data
python run_baseline.py --data-dir data/argoverse/train/data --output-dir results
```

CSV 字段需要包含：

```text
TIMESTAMP, TRACK_ID, OBJECT_TYPE, X, Y, CITY_NAME
```

## Method

项目实现了两个无需训练的规则 baseline。

Constant Velocity：

```text
velocity = average recent velocity from history trajectory
future[t] = current_position + velocity * t
```

Constant Acceleration：

```text
acceleration = recent_velocity - previous_velocity
future[t] = current_position + velocity * t + 0.5 * acceleration * t^2
```

为了模拟 Argoverse 运动预测评估中的 K=6 多模态预测格式，项目基于规则外推轨迹生成多条候选：原始轨迹、轻微加速、轻微减速、左偏移、右偏移等。这样可以同时统计单条预测的 ADE/FDE 和多候选预测的 minADE/minFDE。

## Official Sample Result

当前已在官方 `forecasting_sample_v1.1.tar.gz` 小样例数据上跑通流程，共 5 条 sequence，评估结果如下：

| Method | K | ADE | FDE | minADE | minFDE | MR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Constant Velocity | 6 | 3.4211 | 8.8860 | 2.0871 | 5.1767 | 1.0000 |
| Constant Acceleration | 6 | 3.8646 | 10.4389 | 2.2220 | 6.4425 | 0.6000 |

示例可视化：

![trajectory forecasting sample](results_sample_compare/figures/constant_velocity/2645.png)

图中蓝色表示历史轨迹，绿色表示真实未来轨迹，红色表示预测候选轨迹，黑色叉号表示当前时刻。

Case analysis:

```text
Constant Velocity best case by minFDE:  3828, minFDE = 2.3317
Constant Velocity worst case by minFDE: 3700, minFDE = 9.1765
Constant Acceleration best case by minFDE: 3700, minFDE = 1.0234
```

详细分析见 `results_sample_compare/case_analysis_cv.md`、`results_sample_compare/case_analysis_ca.md` 和 `docs/interview_notes.md`。

## Metrics

ADE 表示预测未来所有时间步与真实轨迹之间的平均欧氏距离：

```text
ADE = mean(||pred[t] - gt[t]||)
```

FDE 表示最终时间步的欧氏距离：

```text
FDE = ||pred[-1] - gt[-1]||
```

minADE / minFDE 表示在 K 条候选预测中选择误差最小的一条：

```text
minADE = min(ADE_k)
minFDE = min(FDE_k)
```

MR 表示 miss rate。当前实现中，如果所有候选轨迹的 FDE 都大于 2 米，则记为一次 miss。

## Project Structure

```text
src/av_baseline/data.py       # 读取 Argoverse CSV，生成 demo 数据
src/av_baseline/baseline.py   # Constant Velocity baseline
src/av_baseline/metrics.py    # ADE/FDE/minADE/minFDE/MR
src/av_baseline/visualize.py  # 轨迹可视化
run_baseline.py               # 一键运行入口
scripts/inspect_dataset.py    # 检查真实 CSV 数据是否可用
scripts/prepare_sample_data.py # 解压官方 forecasting_sample.tar.gz
scripts/analyze_cases.py      # 自动找 best/worst case
docs/experiment_report.md     # 实验报告与面试讲解稿
docs/interview_notes.md       # 面试口语化讲解稿
docs/resume_and_qa.md         # 简历最终版和面试问答
docs/real_argoverse_data.md   # 真实 Argoverse 数据接入说明
```

## Resume Description

基于 Argoverse 1 forecasting 官方样例数据复现车辆轨迹预测 baseline，完成历史 2 秒轨迹输入、未来 3 秒轨迹预测、K=6 多候选轨迹生成及 ADE/FDE/minADE/minFDE/MR 指标评估；实现 Constant Velocity 与 Constant Acceleration baseline 对比实验和轨迹可视化分析，搭建从数据读取、模型推理到结果评估的 motion forecasting pipeline。
