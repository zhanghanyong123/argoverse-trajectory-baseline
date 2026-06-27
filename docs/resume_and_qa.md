# Resume and Interview Q&A

## 简历最终版

推荐版本：

> 基于 Argoverse 1 forecasting 官方样例数据复现自动驾驶车辆轨迹预测 baseline，完成历史 2 秒轨迹输入、未来 3 秒轨迹预测、K=6 多候选轨迹生成及 ADE/FDE/minADE/minFDE/MR 指标评估；实现 Constant Velocity 与 Constant Acceleration baseline 对比实验，并结合轨迹可视化分析不同运动场景下的预测误差，搭建从数据读取、模型推理到结果评估的 motion forecasting pipeline。

短版：

> 复现 Argoverse 1 车辆轨迹预测 baseline，实现 CV/CA 轨迹外推、K=6 多候选预测、ADE/FDE/minADE/minFDE/MR 评估与可视化分析，完成 motion forecasting 实验 pipeline。

英文版：

> Reproduced an Argoverse 1 forecasting baseline for autonomous driving trajectory prediction. Implemented Constant Velocity and Constant Acceleration baselines with K=6 trajectory hypotheses, evaluated ADE/FDE/minADE/minFDE/MR, and built visualization and case-analysis tools for end-to-end motion forecasting evaluation.

## 面试问答

### Q1: 这个项目解决什么问题？

它解决的是自动驾驶中的 motion forecasting 问题：给定目标车辆过去约 2 秒的历史轨迹，预测未来约 3 秒的车辆位置序列。

### Q2: 为什么用 20 帧历史和 30 帧未来？

Argoverse 1 forecasting 任务常见设置是 10Hz 采样，20 帧约等于 2 秒历史，30 帧约等于 3 秒未来预测。

### Q3: 为什么先做规则 baseline，而不是直接做深度模型？

因为这个项目目标是先跑通完整实验 pipeline：数据读取、轨迹切分、预测、评估、可视化和 case 分析。规则 baseline 不依赖训练，便于验证指标实现和数据流程。深度模型可以后续在更多训练样本上替换进同一个 pipeline。

### Q4: Constant Velocity 怎么做？

用历史轨迹最后几帧估计平均速度，然后假设车辆未来继续保持这个速度：

```text
pred[t] = last_position + velocity * t
```

### Q5: Constant Acceleration 怎么做？

先估计最近速度和前一段速度的变化，再用匀加速度公式外推：

```text
pred[t] = last_position + velocity * t + 0.5 * acceleration * t^2
```

### Q6: 为什么 Constant Acceleration 的 MR 更低，但 ADE/FDE 更高？

加速度项在部分样本上可以把候选终点拉近真实终点，所以 miss rate 会下降。但加速度估计也容易放大历史轨迹中的短时噪声，导致整条轨迹的平均误差和最终误差变高。因此它不是稳定优于 Constant Velocity，而是覆盖了部分不同类型的运动模式。

### Q7: ADE、FDE、minADE、minFDE 分别是什么？

ADE 是预测轨迹所有时间步与真实轨迹的平均距离误差。FDE 是最后一帧预测点与真实终点的距离误差。minADE/minFDE 是在 K 条候选预测中选择误差最小的一条，用于评估多模态预测。

### Q8: 为什么 MR 是 1.0 或比较高？

当前 miss threshold 设为 2 米。官方 sample 中存在明显转弯和速度变化，简单规则 baseline 不能充分建模地图约束、车道方向和交互行为，因此所有候选终点可能都超过阈值。

### Q9: 这个项目的局限是什么？

当前只使用目标车辆自身历史轨迹，没有使用地图、车道线、交通参与者交互，也没有训练学习型模型。因此它适合作为 baseline 和 pipeline 复现项目，不是 SOTA 预测模型。

### Q10: 后续怎么改进？

可以引入更多 Argoverse train/val 样本训练 MLP/LSTM/Transformer；加入地图和车道线信息改善转弯场景；加入邻车轨迹建模交互；再和当前 CV/CA baseline 做系统对比。

