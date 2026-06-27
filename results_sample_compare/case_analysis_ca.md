# Case Analysis

Sorted by `minFDE`. Lower is better.
Method: `constant_acceleration`.

## Best Case

| sequence_id | ADE | FDE | minADE | minFDE | MR | best_mode |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3700 | 0.9395 | 1.8356 | 0.8581 | 1.0234 | 0.0000 | 3 |

Figure: `figures/3700.png`

## Worst Case

| sequence_id | ADE | FDE | minADE | minFDE | MR | best_mode |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3861 | 6.8595 | 17.6970 | 4.5335 | 13.5529 | 1.0000 | 2 |

Figure: `figures/3861.png`

## Interpretation

The best case usually matches the constant-velocity assumption more closely. The worst case often contains turning, acceleration, deceleration, or other behavior that cannot be captured by a simple extrapolation baseline.
