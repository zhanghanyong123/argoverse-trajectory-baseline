# Case Analysis

Sorted by `minFDE`. Lower is better.
Method: `constant_velocity`.

## Best Case

| sequence_id | ADE | FDE | minADE | minFDE | MR | best_mode |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3828 | 2.2531 | 6.5385 | 1.6645 | 2.3317 | 1.0000 | 2 |

Figure: `figures/3828.png`

## Worst Case

| sequence_id | ADE | FDE | minADE | minFDE | MR | best_mode |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 3700 | 3.8905 | 10.4667 | 3.2256 | 9.1765 | 1.0000 | 2 |

Figure: `figures/3700.png`

## Interpretation

The best case usually matches the constant-velocity assumption more closely. The worst case often contains turning, acceleration, deceleration, or other behavior that cannot be captured by a simple extrapolation baseline.
