# GitHub Submission Checklist

## Keep

- `README.md`
- `requirements.txt`
- `LICENSE`
- `NOTICE.md`
- `run_baseline.py`
- `src/`
- `scripts/`
- `docs/`
- `results_sample_compare/`

## Do Not Commit

- `forecasting_sample_v1.1.tar.gz`
- `data/argoverse_sample/`
- `data/argoverse/`
- `data/demo/`
- `results/`
- `results_sample/`
- `__pycache__/`
- `.venv/`

## License Notes

- Repository code: MIT License.
- Argoverse 1 data and documentation: CC BY-NC-SA 4.0.
- Do not commit official Argoverse archives or CSV files.
- Keep Argoverse attribution in `README.md` and `NOTICE.md`.

## Reproduce Final Result

```powershell
python scripts\prepare_sample_data.py --archive forecasting_sample_v1.1.tar.gz --output-dir data\argoverse_sample
python scripts\inspect_dataset.py --data-dir data\argoverse_sample
python run_baseline.py --data-dir data\argoverse_sample --output-dir results_sample_compare --methods constant_velocity constant_acceleration --max-plots 5
python scripts\analyze_cases.py --metrics results_sample_compare\metrics.csv --output results_sample_compare\case_analysis_cv.md --sort-by minFDE --method constant_velocity
python scripts\analyze_cases.py --metrics results_sample_compare\metrics.csv --output results_sample_compare\case_analysis_ca.md --sort-by minFDE --method constant_acceleration
```
