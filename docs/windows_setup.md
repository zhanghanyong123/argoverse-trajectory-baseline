# Windows Setup

本项目可以直接在 Windows 上运行，不依赖 Argoverse 官方 SDK，只读取 CSV 文件。

## 1. 进入项目目录

```powershell
cd C:\Users\candy\Documents\Codex\2026-06-27\c\outputs\argoverse-trajectory-baseline
```

## 2. 创建虚拟环境

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

如果 PowerShell 阻止激活脚本，可以临时允许当前窗口执行本地脚本：

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\activate
```

## 3. 安装依赖

```powershell
pip install -r requirements.txt
```

## 4. 运行 demo

```powershell
python run_baseline.py --make-demo
```

## 5. 使用真实 Argoverse CSV

如果你用的是官方小样例 `forecasting_sample.tar.gz`，把它放到项目根目录，然后运行：

```powershell
python scripts\prepare_sample_data.py --archive forecasting_sample.tar.gz --output-dir data\argoverse_sample
python scripts\inspect_dataset.py --data-dir data\argoverse_sample
python run_baseline.py --data-dir data\argoverse_sample --output-dir results_sample_compare --methods constant_velocity constant_acceleration
```

把 Argoverse 1 forecasting CSV 文件放到：

```text
data/argoverse/train/data
```

然后运行：

```powershell
python scripts\inspect_dataset.py --data-dir data\argoverse\train\data
python run_baseline.py --data-dir data/argoverse/train/data --output-dir results
```

输出结果会保存在：

```text
results/summary.json
results/metrics.csv
results/results_table.md
results/figures/
```
