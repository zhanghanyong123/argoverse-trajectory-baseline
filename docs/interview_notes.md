# Interview Notes

## 1. 这个项目是什么

这个项目做的是自动驾驶中的 motion forecasting，也就是车辆轨迹预测。给定目标车辆过去 2 秒左右的历史轨迹，预测它未来 3 秒左右的位置序列。

我用 Argoverse 1 forecasting 官方 sample 数据跑通了一个完整 baseline pipeline，包括数据读取、轨迹切分、预测、评估、方法对比和可视化。

## 2. 输入输出怎么定义

每条样本里，目标车辆轨迹按照时间排序。

```text
输入:  past trajectory, shape = [20, 2]
输出:  future trajectory, shape = [30, 2]
预测:  K candidate trajectories, shape = [6, 30, 2]
```

这里 `[x, y]` 是车辆在城市坐标系下的位置。当前版本只使用目标车辆历史轨迹，不使用地图、车道线和周围车辆，因此它是一个轻量 baseline。

## 3. 两个 baseline 怎么做

Constant Velocity 的假设是：短时间内车辆会保持最近的平均速度继续运动。

```text
v = (last_position - position_5_frames_ago) / 5
pred[t] = last_position + v * t
```

Constant Acceleration 在速度基础上继续估计加速度：

```text
a = (recent_velocity - previous_velocity) / window
pred[t] = last_position + v * t + 0.5 * a * t^2
```

为了支持 Argoverse 常见的 K=6 多候选预测，我在规则外推轨迹基础上生成了不同速度尺度和横向偏移的候选轨迹，比如轻微加速、轻微减速、左偏、右偏。

## 4. 指标怎么解释

ADE 是平均位移误差，衡量整条预测轨迹和真实轨迹的平均距离。

FDE 是最终位移误差，衡量最后一帧预测点和真实终点的距离。

minADE 和 minFDE 是多候选预测指标，在 K 条候选轨迹里选误差最小的一条。

MR 是 miss rate。当前项目里，如果所有候选轨迹的 FDE 都大于 2 米，就记为一次 miss。

## 5. 当前实验结果怎么讲

官方 sample 数据共有 5 条有效 sequence。结果是：

```text
Constant Velocity:     minADE = 2.0871, minFDE = 5.1767, MR = 1.0000
Constant Acceleration: minADE = 2.2220, minFDE = 6.4425, MR = 0.6000
```

这个结果说明，恒速模型整体误差更低，但加速度模型降低了 miss rate。我的理解是：加速度项在某些样本上能把终点候选拉近真实未来，但直接外推加速度也可能放大历史轨迹中的短时噪声，所以整体 ADE/FDE 不一定更好。

## 6. best/worst case 怎么讲

按 minFDE 排序：

```text
Constant Velocity best case:  3828, minFDE = 2.3317
Constant Velocity worst case: 3700, minFDE = 9.1765
Constant Acceleration best case: 3700, minFDE = 1.0234
```

best case 通常更接近匀速直线运动，所以恒速外推还能跟上真实轨迹。

worst case 通常出现明显转弯或速度变化，车辆未来方向和历史末端速度方向不一致，所以恒速预测会继续沿旧方向外推，导致终点误差变大。3700 对恒速是 worst case，但对加速度是 best case，这说明加速度项在这个样本上确实补偿了一部分速度变化。

## 7. 如果面试官问为什么不做深度模型

可以这样回答：

> 这个项目的第一目标是复现并理解 motion forecasting 的完整实验闭环，所以我先选择 Constant Velocity 作为可解释 baseline。它不依赖训练，方便验证数据读取、评估指标和可视化流程。后续可以在同一个 pipeline 上替换为 MLP、LSTM 或加入地图和邻车交互特征。

## 8. 后续可以怎么改进

- 加入 Constant Acceleration baseline，对加减速场景更友好
- 加入 MLP/LSTM，学习历史轨迹到未来轨迹的映射
- 使用地图和车道线信息，提升转弯场景预测
- 使用邻车轨迹，建模交互行为
- 在完整 Argoverse train/val 上做更稳定的统计评估
