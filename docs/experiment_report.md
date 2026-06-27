# Experiment Report

## 1. 项目目标

本项目复现一个轻量级自动驾驶车辆轨迹预测 baseline。目标不是训练 SOTA 模型，而是完整跑通 motion forecasting 的核心流程：

```text
读取轨迹数据 -> 切分历史/未来轨迹 -> baseline 预测 -> 指标评估 -> 结果可视化
```

任务输入为目标车辆过去 20 帧历史轨迹，输出为未来 30 帧预测轨迹。该设置对应 Argoverse 1 forecasting 任务中常见的 2 秒历史观测和 3 秒未来预测。

## 2. 数据处理

项目读取 Argoverse 1 forecasting 风格 CSV 文件，主要字段包括：

```text
TIMESTAMP, TRACK_ID, OBJECT_TYPE, X, Y, CITY_NAME
```

当前 baseline 只使用 `OBJECT_TYPE == AGENT` 的目标车辆轨迹。每条 sequence 按时间戳排序后，前 20 个点作为历史轨迹，后 30 个点作为真实未来轨迹。

在没有完整 Argoverse 数据集时，项目提供 demo 数据生成函数，用于验证代码流程、指标计算和可视化逻辑。

## 3. Baseline 方法

本项目实现两个规则 baseline。

Constant Velocity 的核心假设是车辆在短时间内保持最近历史轨迹中的平均速度：

```text
v = (p_last - p_last-window) / window
pred[t] = p_last + v * t
```

Constant Acceleration 进一步估计最近速度变化，并用匀加速度公式外推：

```text
a = (v_recent - v_previous) / window
pred[t] = p_last + v_recent * t + 0.5 * a * t^2
```

为了支持 K=6 多候选预测，项目在规则外推轨迹基础上生成不同速度尺度和横向偏移的候选轨迹。这样可以模拟自动驾驶预测任务中“未来存在多种可能”的设定，并计算 minADE / minFDE。

## 4. 评估指标

项目统计以下指标：

| Metric | Meaning |
| --- | --- |
| ADE | 预测轨迹所有时间步与真实轨迹的平均欧氏距离 |
| FDE | 最后一个预测点与真实终点的欧氏距离 |
| minADE | K 条候选轨迹中 ADE 最小值 |
| minFDE | K 条候选轨迹中 FDE 最小值 |
| MR | miss rate，当前阈值为 2 米 |

## 5. 官方 Sample 实验结果

当前已在官方 `forecasting_sample_v1.1.tar.gz` 小样例数据上跑通流程，共 5 条 sequence。结果如下：

| Method | K | ADE | FDE | minADE | minFDE | MR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Constant Velocity | 6 | 3.4211 | 8.8860 | 2.0871 | 5.1767 | 1.0000 |
| Constant Acceleration | 6 | 3.8646 | 10.4389 | 2.2220 | 6.4425 | 0.6000 |

从结果可以看到，多候选预测的 minADE/minFDE 低于单条预测的 ADE/FDE。这符合多模态预测的直觉：当模型给出多个合理未来时，评估可以选择与真实轨迹最接近的一条。

在这个官方 sample 上，Constant Acceleration 的整体 ADE/FDE 高于 Constant Velocity，说明直接外推加速度可能放大噪声或短时速度波动；但它的 MR 更低，说明在部分样本中加速度项能把某些候选终点拉近真实终点。因此这个结果可以解释为：加速度模型不一定整体更稳，但能覆盖一部分恒速模型 miss 的场景。

## 6. 可视化分析

示例图：

![trajectory forecasting sample](../results_sample/figures/2645.png)

图中：

- 蓝色：历史轨迹
- 绿色：真实未来轨迹
- 红色：预测候选轨迹
- 黑色叉号：当前时刻

Constant Velocity 在直行或近似匀速场景中表现较稳定；当真实轨迹出现明显转弯、加减速或交互行为时，误差会增大。这也是后续引入地图、车道线、邻车交互或 LSTM/Transformer 模型的动机。

按 minFDE 排序，本次官方 sample 的 best/worst case 为：

| Method | Case | sequence_id | minFDE | Interpretation |
| --- | --- | ---: | ---: | --- |
| Constant Velocity | Best | 3828 | 2.3317 | 更接近恒速外推假设 |
| Constant Velocity | Worst | 3700 | 9.1765 | 未来运动与历史末端速度方向偏差较大 |
| Constant Acceleration | Best | 3700 | 1.0234 | 加速度项对该样本的终点预测有帮助 |

## 7. 面试讲法

可以这样介绍这个项目：

> 这个项目做的是 Argoverse 1 forecasting 官方样例数据上的 motion forecasting baseline。我把每条目标车轨迹切成过去 20 帧和未来 30 帧，实现了 Constant Velocity 和 Constant Acceleration 两种规则 baseline，并扩展成 K=6 多候选轨迹，最后计算 ADE、FDE、minADE、minFDE 和 miss rate，并把历史轨迹、真实未来和预测结果画出来。这个项目重点不是追求 SOTA，而是完整搭建自动驾驶轨迹预测任务的数据读取、模型推理、指标评估和可视化 pipeline。
