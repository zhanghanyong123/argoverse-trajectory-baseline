# Real Argoverse Data Guide

这份说明用于把 demo 项目切换到真实 Argoverse 1 forecasting CSV 数据。

## 0. 推荐先用官方 sample

完整 Argoverse 数据集比较大。如果只是为了简历项目复现、展示 pipeline 和跑通评估，官方 `forecasting_sample.tar.gz` 小样例数据是可以的，而且更适合作为第一版实验。

把压缩包放到项目根目录后运行：

```bash
python scripts/prepare_sample_data.py --archive forecasting_sample.tar.gz --output-dir data/argoverse_sample
python scripts/inspect_dataset.py --data-dir data/argoverse_sample
python run_baseline.py --data-dir data/argoverse_sample --output-dir results_sample_compare --methods constant_velocity constant_acceleration
```

如果 inspection 输出里 `valid_sequences > 0`，说明数据已经能被当前 pipeline 读取。

## 1. 目录放置

建议把真实数据放到：

```text
data/argoverse/train/data
```

目录结构类似：

```text
data/
  argoverse/
    train/
      data/
        1.csv
        2.csv
        ...
```

真实数据通常比较大，不建议提交到 GitHub。本项目 `.gitignore` 已经忽略 `data/argoverse/`。

## 2. 先检查数据

运行：

```bash
python scripts/inspect_dataset.py --data-dir data/argoverse/train/data
```

你应该看到类似输出：

```json
{
  "csv_files": 1000,
  "valid_sequences": 1000,
  "invalid_sequences": 0,
  "required_agent_rows": 50
}
```

如果 `valid_sequences` 是 0，优先检查：

- 路径是否放对
- CSV 是否包含 `TIMESTAMP, OBJECT_TYPE, X, Y`
- 目标车辆是否使用 `OBJECT_TYPE == AGENT`
- 每条 AGENT 轨迹是否至少有 50 帧

## 3. 小批量试跑

真实数据量大时，先跑 100 条确认流程：

```bash
python run_baseline.py --data-dir data/argoverse/train/data --output-dir results_real_100 --limit 100
```

确认没问题后再跑全量：

```bash
python run_baseline.py --data-dir data/argoverse/train/data --output-dir results_real
```

## 4. 常用参数

```bash
python run_baseline.py \
  --data-dir data/argoverse/train/data \
  --output-dir results_real \
  --obs-len 20 \
  --pred-len 30 \
  --k 6 \
  --velocity-window 5 \
  --miss-threshold 2.0 \
  --max-plots 12
```

参数含义：

| Argument | Meaning |
| --- | --- |
| `--obs-len` | 历史轨迹帧数，默认 20 |
| `--pred-len` | 未来预测帧数，默认 30 |
| `--k` | 候选预测轨迹数量，默认 6 |
| `--velocity-window` | 用最近多少帧估计速度 |
| `--miss-threshold` | miss rate 的 FDE 阈值，单位米 |
| `--limit` | 只评估前 N 条样本，适合快速验证 |
| `--max-plots` | 最多保存多少张可视化图 |

## 5. 已跑通的官方 sample 结果

当前官方小样例结果：

| Method | K | ADE | FDE | minADE | minFDE | MR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Constant Velocity | 6 | 3.4211 | 8.8860 | 2.0871 | 5.1767 | 1.0000 |
| Constant Acceleration | 6 | 3.8646 | 10.4389 | 2.2220 | 6.4425 | 0.6000 |

可视化结果位于：

```text
results_sample/figures/
```

## 6. 跑完后更新简历

真实数据跑完后，打开：

```text
results_real/results_table.md
```

把表中的 `minADE` 和 `minFDE` 写进 README 或简历，例如：

```text
在 N 条 Argoverse forecasting 样本上完成评估，Constant Velocity baseline 达到 minADE=..., minFDE=...
```
