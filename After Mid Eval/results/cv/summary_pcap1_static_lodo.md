# Day-wise CV: `pcap1_static_lodo`

Folds (test ← train): [('Monday', ['Tuesday', 'Wednesday', 'Thursday', 'Friday']), ('Tuesday', ['Monday', 'Wednesday', 'Thursday', 'Friday']), ('Wednesday', ['Monday', 'Tuesday', 'Thursday', 'Friday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday', 'Friday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 176.3 min

**det @ x FA/h** = episodes detected (of 20) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| AE + CUSUM (unsup.)   | ML: autoencoder           | 12.0             | ≥12.0          | [8, 16]     | ≥12.0          | ≥12.0          |               12   |                0.49 |                           130 |                       11   |         0.6 |
| LSTM-CUSUM            | ML: LSTM forecaster       | 7.6 ± 0.5        | 10.3 ± 0.3     | [7, 16]     | 11.0 ± 1.0     | ≥15.5 ± 0.5    |               10.5 |                2.31 |                           154 |                        8   |        14.9 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | 7.4 ± 0.5        | 10.3 ± 0.4     | [7, 16]     | 11.2 ± 0.8     | ≥15.4 ± 0.6    |               11   |                2.01 |                           158 |                        8.5 |        15.7 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | 7.0              | 10.2           | [6, 14]     | ≥15.0          | ≥15.0          |               10   |                0.98 |                            69 |                        9   |         6   |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 5.4 ± 0.2        | 9.9 ± 2.3      | [6, 14]     | ≥13.8 ± 0.2    | ≥14.0 ± 0.0    |                8.5 |                1    |                           128 |                       10   |        25.2 |
| LSTM-Shewhart         | ML: LSTM forecaster       | 5.9 ± 0.1        | 9.2 ± 0.7      | [7, 15]     | 11.4 ± 0.1     | ≥13.5 ± 0.5    |                6.5 |                0.65 |                           210 |                        7.5 |        14.5 |
| AR-Shewhart           | classical: AR-whitened    | ≥9.0             | ≥9.0           | [5, 13]     | ≥9.0           | ≥9.0           |                8   |                0.1  |                            58 |                       14   |         2.4 |
| AE (unsup.)           | ML: autoencoder           | 8.0              | 8.8            | [5, 13]     | ≥9.0           | ≥9.0           |                8   |                0.14 |                            56 |                        9   |         0.6 |
| CUSUM                 | classical: IID            | 2.4              | 8.4            | [5, 12]     | 10.3           | 13.5           |               10   |                1.57 |                           380 |                       11   |         0.2 |
| Shewhart              | classical: IID            | 7.9              | 8.0            | [4, 12]     | 8.0            | ≥8.0           |                8   |                0.7  |                            58 |                       11   |         0.2 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 5.1              | 7.0            | [3, 11]     | 9.5            | ≥10.0          |                6   |                0.66 |                            80 |                        4   |        10.9 |
| NP-CUSUM (adaptive)   | classical: non-parametric | 4.8              | 7.0            | [4, 11]     | 16.4           | ≥17.0          |                7   |                1.22 |                           889 |                       10   |         0.1 |
| MV-GLR (GMF)          | classical: IID            | 4.2              | 6.6            | [3, 11]     | 10.5           | ≥11.0          |                5   |                0.84 |                           456 |                        3   |         4.2 |
| AR-BOCPD              | classical: AR-whitened    | 4.9              | 6.4            | [3, 10]     | 8.8            | ≥15.0          |                6   |                0.91 |                           366 |                        3   |       275.3 |
| EWMA                  | classical: IID            | 3.5              | 6.1            | [2, 10]     | 6.8            | ≥11.0          |                2   |                0.38 |                            61 |                        1   |         0.1 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 2.4              | 6.0            | [3, 10]     | 7.0            | ≥7.0           |                3   |                0.66 |                            62 |                        6   |         2.9 |
| Kernel-CUSUM          | classical: non-parametric | 3.7              | 6.0            | [2, 10]     | 11.2           | 12.8           |               10   |                1.4  |                           528 |                       10   |         1.3 |
| AR-CUSUM              | classical: AR-whitened    | 2.2              | 4.5            | [1, 8]      | 7.0            | ≥7.0           |                3   |                0.66 |                            64 |                        6   |         2.5 |
| Binary-CUSUM          | classical: non-parametric | 0.4              | 4.2            | [1, 8]      | 6.7            | 9.9            |                7   |                2.59 |                           277 |                        6   |         0.3 |
| GLR-CUSUM             | classical: IID            | 3.0              | 3.3            | [1, 7]      | 5.9            | ≥11.0          |                3   |                0.49 |                           113 |                        4   |         9   |
| NEWMA                 | classical: non-parametric | 1.2              | 3.2            | [1, 6]      | ≥6.0           | ≥6.0           |                1   |                0.42 |                            61 |                        0   |         9.9 |
| BOCPD                 | classical: Bayesian       | 1.7              | 3.0            | [0, 6]      | 3.0            | ≥6.0           |                3   |                1.43 |                            71 |                        1   |       271.7 |
| Shiryaev-Roberts      | classical: IID            | 0.0              | 2.2            | [1, 4]      | 11.2           | 13.6           |               10   |                1.47 |                           304 |                       10   |         0.4 |
| CUSUM-Poisson         | classical: IID            | n/r (min 3.0)    | n/r (min 3.0)  | n/r         | n/r (min 3.0)  | 2.7            |                3   |                7.49 |                           364 |                        4   |         0.2 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only |   B_only |   both |   p_value |   FA_A |   FA_B |
|:----------------------|:-----------------|---------:|---------:|-------:|----------:|-------:|-------:|
| LSTM-CUSUM            | CUSUM            |        7 |        1 |      5 |     0.07  |   0.96 |   0.94 |
| LSTM-CUSUM            | AR-CUSUM         |        9 |        1 |      3 |     0.021 |   0.96 |   0.94 |
| LSTM-CUSUM            | LSTM-Shewhart    |        5 |        1 |      7 |     0.219 |   0.96 |   0.65 |
| AR-CUSUM              | CUSUM            |        1 |        3 |      3 |     0.625 |   0.94 |   0.94 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |       11 |        0 |      1 |     0.001 |   0.96 |   0.94 |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   |   total | FA   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|--------:|:-----|
| AE + CUSUM (unsup.)   | 4/4     | 3/5    | 0/3           | 2/2        | 3/6        |      12 | 0.87 |
| LSTM-CUSUM            | 4/4     | 1/5    | 2/3           | 2/2        | 3/6        |      12 | 0.96 |
| LSTM-Shiryaev-Roberts | 4/4     | 1/5    | 2/3           | 2/2        | 3/6        |      12 | 0.96 |
| AR-MV-GLR (GMF)       | 2/4     | 3/5    | 1/3           | 2/2        | 2/6        |      10 | 0.98 |
| LSTM-GLR-CUSUM        | 4/4     | 2/5    | 2/3           | 1/2        | 1/6        |      10 | 1.0  |
| LSTM-Shewhart         | 3/4     | 2/5    | 2/3           | 0/2        | 1/6        |       8 | 0.65 |
| AR-Shewhart           | 3/4     | 4/5    | 0/3           | 0/2        | 2/6        |       9 | 0.45 |
| AE (unsup.)           | 3/4     | 3/5    | 0/3           | 0/2        | 2/6        |       8 | 0.56 |
| CUSUM                 | 2/4     | 0/5    | 2/3           | 1/2        | 1/6        |       6 | 0.94 |
| Shewhart              | 3/4     | 3/5    | 0/3           | 0/2        | 2/6        |       8 | 0.7  |
| AR-GLR-CUSUM          | 2/4     | 3/5    | 0/3           | 1/2        | 1/6        |       7 | 0.91 |
| NP-CUSUM (adaptive)   | 1/4     | 0/5    | 3/3           | 1/2        | 2/6        |       7 | 0.8  |
| MV-GLR (GMF)          | 1/4     | 1/5    | 1/3           | 1/2        | 1/6        |       5 | 0.84 |
| AR-BOCPD              | 2/4     | 1/5    | 1/3           | 0/2        | 2/6        |       6 | 0.91 |
| EWMA                  | 2/4     | 1/5    | 1/3           | 2/2        | 0/6        |       6 | 0.87 |
| AR-Shiryaev-Roberts   | 1/4     | 1/5    | 0/3           | 1/2        | 2/6        |       5 | 0.84 |
| Kernel-CUSUM          | 2/4     | 0/5    | 2/3           | 1/2        | 0/6        |       5 | 0.63 |
| AR-CUSUM              | 1/4     | 1/5    | 0/3           | 1/2        | 1/6        |       4 | 0.94 |
| Binary-CUSUM          | 1/4     | 0/5    | 2/3           | 0/2        | 0/6        |       3 | 0.87 |
| GLR-CUSUM             | 1/4     | 1/5    | 1/3           | 0/2        | 0/6        |       3 | 0.8  |
| NEWMA                 | 1/4     | 1/5    | 0/3           | 0/2        | 0/6        |       2 | 0.7  |
| BOCPD                 | 1/4     | 0/5    | 0/3           | 0/2        | 1/6        |       2 | 0.59 |
| Shiryaev-Roberts      | 0/4     | 0/5    | 1/3           | 0/2        | 0/6        |       1 | 0.94 |
| CUSUM-Poisson         | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |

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