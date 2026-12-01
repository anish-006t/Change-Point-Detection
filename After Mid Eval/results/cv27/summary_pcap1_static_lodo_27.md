# Day-wise CV: `pcap1_static_lodo`

Folds (test ← train): [('Monday', ['Tuesday', 'Wednesday', 'Thursday', 'Friday']), ('Tuesday', ['Monday', 'Wednesday', 'Thursday', 'Friday']), ('Wednesday', ['Monday', 'Tuesday', 'Thursday', 'Friday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday', 'Friday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 429.6 min

**det @ x FA/h** = episodes detected (of 27) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| AE + CUSUM (unsup.)   | ML: autoencoder           | 13.0             | ≥13.0          | [8, 18]     | ≥13.0          | ≥13.0          |               13   |                0.49 |                           180 |                       12   |         3.5 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 7.0 ± 0.7        | 12.4 ± 2.8     | [7, 17]     | ≥16.8 ± 0.2    | ≥17.5 ± 0.5    |               10.5 |                1    |                           128 |                       12   |        28.7 |
| LSTM-Shewhart         | ML: LSTM forecaster       | 8.0 ± 0.6        | 12.2 ± 0.7     | [10, 19]    | 15.1 ± 0.2     | ≥17.5 ± 0.5    |                9   |                0.65 |                           228 |                       10   |        31.3 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | 7.8 ± 0.9        | 11.4 ± 0.5     | [9, 19]     | 12.9 ± 1.1     | ≥17.9 ± 1.1    |               13   |                2.01 |                           124 |                        8.5 |        20.8 |
| LSTM-CUSUM            | ML: LSTM forecaster       | 8.1 ± 1.0        | 11.3 ± 0.3     | [9, 19]     | 12.6 ± 1.4     | ≥18.0 ± 1.0    |               12   |                2.31 |                           122 |                        8   |        20.8 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | 8.0              | 11.3           | [6, 16]     | ≥17.0          | ≥17.0          |               11   |                0.98 |                            76 |                       10   |         8.6 |
| AR-Shewhart           | classical: AR-whitened    | ≥10.0            | ≥10.0          | [6, 15]     | ≥10.0          | ≥10.0          |                9   |                0.1  |                            62 |                       15   |         4.3 |
| AE (unsup.)           | ML: autoencoder           | 9.0              | 9.8            | [5, 15]     | ≥10.0          | ≥10.0          |                9   |                0.14 |                            62 |                       10   |         7.6 |
| CUSUM                 | classical: IID            | 2.4              | 9.2            | [5, 13]     | 11.3           | 15.0           |               11   |                1.57 |                           368 |                       12   |         0.2 |
| Shewhart              | classical: IID            | 8.9              | 9.0            | [5, 14]     | 9.5            | ≥10.0          |                9   |                0.7  |                            62 |                       12   |         0.2 |
| NP-CUSUM (adaptive)   | classical: non-parametric | 5.0              | 8.5            | [5, 13]     | 17.6           | ≥18.0          |                8   |                1.22 |                           776 |                       13   |         0.1 |
| MV-GLR (GMF)          | classical: IID            | 5.2              | 8.2            | [4, 13]     | 12.5           | ≥13.0          |                6   |                0.84 |                           274 |                        4   |         4.7 |
| AR-BOCPD              | classical: AR-whitened    | 4.9              | 8.1            | [4, 13]     | 13.5           | ≥20.0          |                7   |                0.91 |                            80 |                        3   |       426.6 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 5.1              | 8.0            | [4, 13]     | 10.5           | ≥11.0          |                6   |                0.66 |                            80 |                        4   |        16.7 |
| EWMA                  | classical: IID            | 4.5              | 7.1            | [3, 12]     | 7.8            | ≥13.0          |                3   |                0.38 |                            66 |                        1   |         0.1 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 2.4              | 7.0            | [3, 12]     | 8.0            | ≥8.0           |                3   |                0.66 |                            62 |                        6   |         4   |
| Kernel-CUSUM          | classical: non-parametric | 3.7              | 7.0            | [3, 12]     | 12.2           | 14.8           |               11   |                1.4  |                           421 |                       11   |         2.8 |
| AR-CUSUM              | classical: AR-whitened    | 2.2              | 5.5            | [2, 10]     | 8.0            | ≥8.0           |                3   |                0.66 |                            64 |                        6   |         3.7 |
| Binary-CUSUM          | classical: non-parametric | 1.4              | 5.2            | [2, 9]      | 7.7            | 10.9           |                8   |                2.59 |                           172 |                        8   |         0.2 |
| NEWMA                 | classical: non-parametric | 2.2              | 4.6            | [2, 8]      | ≥8.0           | ≥8.0           |                2   |                0.42 |                            48 |                        1   |        11.5 |
| BOCPD                 | classical: Bayesian       | 2.5              | 4.0            | [1, 8]      | 4.0            | ≥8.0           |                4   |                1.43 |                            64 |                        1   |       367.4 |
| GLR-CUSUM             | classical: IID            | 3.0              | 3.3            | [0, 7]      | 6.8            | ≥13.0          |                3   |                0.49 |                           113 |                        5   |         9.2 |
| Shiryaev-Roberts      | classical: IID            | 0.0              | 2.3            | [1, 4]      | 12.2           | 15.2           |               11   |                1.47 |                           250 |                       11   |         0.4 |
| CUSUM-Poisson         | classical: IID            | n/r (min 3.0)    | n/r (min 3.0)  | n/r         | n/r (min 3.0)  | 3.4            |                5   |                7.49 |                           145 |                        6   |         0.2 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only |   B_only |   both |   p_value |   FA_A |   FA_B |
|:----------------------|:-----------------|---------:|---------:|-------:|----------:|-------:|-------:|
| LSTM-CUSUM            | CUSUM            |        9 |        1 |      5 |     0.021 |   0.96 |   0.94 |
| LSTM-CUSUM            | AR-CUSUM         |       10 |        1 |      4 |     0.012 |   0.96 |   0.94 |
| LSTM-CUSUM            | LSTM-Shewhart    |        5 |        2 |      9 |     0.453 |   0.96 |   0.65 |
| AR-CUSUM              | CUSUM            |        2 |        3 |      3 |     1     |   0.94 |   0.94 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |       13 |        0 |      1 |     0     |   0.96 |   0.94 |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   | fragments (7)   |   total | FA   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|:----------------|--------:|:-----|
| AE + CUSUM (unsup.)   | 4/4     | 4/7    | 0/4           | 2/4        | 3/8        | 1/7             |      13 | 0.87 |
| LSTM-GLR-CUSUM        | 4/4     | 2/7    | 2/4           | 2/4        | 2/8        | 2/7             |      12 | 1.0  |
| LSTM-Shewhart         | 3/4     | 3/7    | 2/4           | 1/4        | 2/8        | 3/7             |      11 | 0.65 |
| LSTM-Shiryaev-Roberts | 4/4     | 1/7    | 2/4           | 3/4        | 4/8        | 2/7             |      14 | 0.96 |
| LSTM-CUSUM            | 4/4     | 1/7    | 2/4           | 3/4        | 4/8        | 2/7             |      14 | 0.96 |
| AR-MV-GLR (GMF)       | 2/4     | 4/7    | 1/4           | 2/4        | 2/8        | 1/7             |      11 | 0.98 |
| AR-Shewhart           | 3/4     | 5/7    | 0/4           | 0/4        | 2/8        | 1/7             |      10 | 0.45 |
| AE (unsup.)           | 3/4     | 4/7    | 0/4           | 0/4        | 2/8        | 1/7             |       9 | 0.56 |
| CUSUM                 | 2/4     | 0/7    | 2/4           | 1/4        | 1/8        | 0/7             |       6 | 0.94 |
| Shewhart              | 3/4     | 4/7    | 0/4           | 0/4        | 2/8        | 1/7             |       9 | 0.7  |
| NP-CUSUM (adaptive)   | 1/4     | 1/7    | 3/4           | 2/4        | 2/8        | 2/7             |       9 | 0.8  |
| MV-GLR (GMF)          | 1/4     | 1/7    | 1/4           | 2/4        | 1/8        | 1/7             |       6 | 0.84 |
| AR-BOCPD              | 2/4     | 2/7    | 1/4           | 0/4        | 2/8        | 1/7             |       7 | 0.91 |
| AR-GLR-CUSUM          | 2/4     | 4/7    | 0/4           | 1/4        | 1/8        | 1/7             |       8 | 0.91 |
| EWMA                  | 2/4     | 1/7    | 1/4           | 2/4        | 1/8        | 1/7             |       7 | 0.87 |
| AR-Shiryaev-Roberts   | 1/4     | 1/7    | 0/4           | 1/4        | 3/8        | 1/7             |       6 | 0.84 |
| Kernel-CUSUM          | 2/4     | 0/7    | 2/4           | 2/4        | 0/8        | 1/7             |       6 | 0.63 |
| AR-CUSUM              | 1/4     | 1/7    | 0/4           | 1/4        | 2/8        | 1/7             |       5 | 0.94 |
| Binary-CUSUM          | 1/4     | 0/7    | 2/4           | 1/4        | 0/8        | 1/7             |       4 | 0.87 |
| NEWMA                 | 1/4     | 1/7    | 0/4           | 0/4        | 1/8        | 1/7             |       3 | 0.7  |
| BOCPD                 | 1/4     | 1/7    | 0/4           | 0/4        | 1/8        | 1/7             |       3 | 0.59 |
| GLR-CUSUM             | 1/4     | 1/7    | 1/4           | 0/4        | 0/8        | 0/7             |       3 | 0.8  |
| Shiryaev-Roberts      | 0/4     | 0/7    | 1/4           | 0/4        | 0/8        | 0/7             |       1 | 0.94 |
| CUSUM-Poisson         | n/r     | n/r    | n/r           | n/r        | n/r        | nan             |     nan | n/r  |

## LSTM models (one per fold × seed; selected by validation NLL on training data)

|                 |     val_nll |   epochs |   n_train |   n_val |   L |   hidden |
|:----------------|------------:|---------:|----------:|--------:|----:|---------:|
| Monday|seed0    | -0.0467995  |       53 |     43670 |    7711 | 120 |       32 |
| Tuesday|seed0   | -0.00411113 |       56 |     51057 |    9014 |  60 |       32 |
| Wednesday|seed0 | -0.00810524 |       34 |     50830 |    8974 | 120 |       32 |
| Thursday|seed0  |  0.0116699  |       30 |     49550 |    8748 |  60 |       32 |
| Friday|seed0    | -0.0206915  |       54 |     56785 |   10025 |  60 |       32 |
| Monday|seed1    | -0.0435171  |       57 |     43670 |    7711 | 120 |       32 |
| Tuesday|seed1   | -0.00926623 |       60 |     51057 |    9014 |  60 |       32 |
| Wednesday|seed1 | -0.0106808  |       32 |     50830 |    8974 | 120 |       32 |
| Thursday|seed1  |  0.00113763 |       40 |     49550 |    8748 |  60 |       32 |
| Friday|seed1    | -0.0172134  |       40 |     56785 |   10025 |  60 |       32 |