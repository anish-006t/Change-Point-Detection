# Day-wise CV: `pcap60_static_lodo`

Folds (test ← train): [('Monday', ['Tuesday', 'Wednesday', 'Thursday', 'Friday']), ('Tuesday', ['Monday', 'Wednesday', 'Thursday', 'Friday']), ('Wednesday', ['Monday', 'Tuesday', 'Thursday', 'Friday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday', 'Friday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 24.9 min

**det @ x FA/h** = episodes detected (of 20) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| LSTM-Shewhart         | ML: LSTM forecaster       | 14.3 ± 0.4       | 15.0 ± 0.0     | [11, 18]    | 15.0 ± 0.0     | ≥15.8 ± 0.2    |               15   |                0.77 |                            60 |                       15   |         6.2 |
| AR-Shewhart           | classical: AR-whitened    | 11.5             | 15.0           | [11, 18]    | 15.0           | ≥15.0          |               15   |                0.94 |                            60 |                       12   |         0.3 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 12.4             | 14.2           | [10, 18]    | 14.8           | 15.0           |               15   |                1.12 |                            60 |                       15   |         0.5 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 13.3             | 14.0           | [10, 18]    | 14.0           | ≥15.0          |               14   |                0.7  |                            60 |                       13   |         2.3 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 13.0 ± 0.3       | 13.9 ± 0.5     | [10, 17]    | 15.2 ± 0.4     | 15.9 ± 0.2     |               14.2 |                1.27 |                            60 |                       14.2 |        10.1 |
| Shewhart              | classical: IID            | 11.0             | 13.8           | [10, 17]    | 15.0           | ≥15.0          |               12   |                0.8  |                            60 |                       11   |         0.1 |
| AR-CUSUM              | classical: AR-whitened    | 12.7             | 13.7           | [9, 17]     | 14.6           | 15.0           |               14   |                1.15 |                            90 |                       15   |         0.3 |
| GLR-CUSUM             | classical: IID            | 8.5              | 13.5           | [9, 17]     | 15.1           | 16.0           |               15   |                1.36 |                            60 |                       15   |         2   |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | 10.9 ± 0.3       | 13.0 ± 1.2     | [8, 16]     | 15.6 ± 0.4     | 16.0 ± 0.0     |               15   |                1.41 |                            84 |                       15.4 |         7.4 |
| AR-BOCPD              | classical: AR-whitened    | 12.0             | 12.8           | [9, 17]     | 15.0           | 17.8           |               13   |                1.39 |                            60 |                       12   |        49.6 |
| AE + CUSUM (unsup.)   | ML: autoencoder           | 11.3             | 12.5           | [8, 16]     | 13.0           | ≥13.0          |               12   |                1.08 |                           120 |                       13   |         1.3 |
| MV-GLR (GMF)          | classical: IID            | 10.8             | 12.4           | [8, 16]     | 15.0           | 16.1           |               14   |                1.64 |                            60 |                       14   |         0.9 |
| AE (unsup.)           | ML: autoencoder           | 10.4             | 12.2           | [8, 16]     | 13.0           | 13.8           |               12   |                0.91 |                            60 |                       12   |         1.5 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | 10.4             | 11.9           | [8, 16]     | 12.8           | 14.0           |               12   |                1.05 |                            90 |                       12   |         1.2 |
| EWMA                  | classical: IID            | 9.8              | 11.8           | [8, 16]     | 14.0           | 16.0           |               13   |                1.64 |                           120 |                       13   |         0.1 |
| NP-CUSUM (adaptive)   | classical: non-parametric | 8.9              | 11.6           | [7, 16]     | 17.4           | ≥18.0          |               12   |                1.05 |                           180 |                       13   |         0.1 |
| LSTM-CUSUM            | ML: LSTM forecaster       | 11.1 ± 0.5       | 11.4 ± 0.5     | [7, 15]     | 15.1 ± 0.5     | 16.0 ± 0.0     |               15   |                1.64 |                           108 |                       15   |         5.7 |
| NUNC-Local            | classical: non-parametric | 9.5              | 10.1           | [7, 14]     | ≥12.5          | ≥12.5          |               10   |                0.98 |                           510 |                        9   |        72.2 |
| Shiryaev-Roberts      | classical: IID            | 6.3              | 10.0           | [6, 14]     | 14.6           | ≥16.0          |               12   |                1.32 |                           270 |                       14   |         0.3 |
| CUSUM                 | classical: IID            | 7.0              | 9.5            | [6, 14]     | 13.9           | ≥16.0          |               13   |                1.32 |                           240 |                       14   |         0.3 |
| NEWMA                 | classical: non-parametric | 7.1              | 7.6            | [4, 12]     | 9.9            | 15.2           |               11   |                2.2  |                           180 |                       11   |         9.6 |
| BOCPD                 | classical: Bayesian       | 5.0              | 5.0            | [2, 9]      | 11.9           | ≥16.0          |                5   |                1.43 |                            60 |                        9   |        43.2 |
| CUSUM-Poisson         | classical: IID            | n/r (min 0.7)    | 3.0            | [0, 7]      | 4.9            | 9.5            |                4   |                1.12 |                           210 |                        6   |         0.1 |
| Binary-CUSUM          | classical: non-parametric | n/r (min 0.7)    | 2.5            | [1, 4]      | 9.9            | ≥16.0          |               11   |                2.41 |                           300 |                       11   |         0.2 |
| Kernel-CUSUM          | classical: non-parametric | n/r (min 1.2)    | n/r (min 1.2)  | n/r         | 9.1            | ≥14.0          |               10   |                2.16 |                           300 |                       10   |         1   |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only |   B_only |   both |   p_value |   FA_A |   FA_B |
|:----------------------|:-----------------|---------:|---------:|-------:|----------:|-------:|-------:|
| LSTM-CUSUM            | CUSUM            |        4 |        2 |      7 |     0.688 |   0.5  |   0.98 |
| LSTM-CUSUM            | AR-CUSUM         |        0 |        2 |     11 |     0.5   |   0.5  |   0.73 |
| LSTM-CUSUM            | LSTM-Shewhart    |        0 |        4 |     11 |     0.125 |   0.5  |   0.98 |
| AR-CUSUM              | CUSUM            |        4 |        0 |      9 |     0.125 |   0.73 |   0.98 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |        4 |        2 |      7 |     0.688 |   0.95 |   0.98 |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   |   total | FA   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|--------:|:-----|
| LSTM-Shewhart         | 4/4     | 3/5    | 2/3           | 2/2        | 4/6        |      15 | 0.98 |
| AR-Shewhart           | 4/4     | 3/5    | 2/3           | 2/2        | 4/6        |      15 | 0.94 |
| AR-Shiryaev-Roberts   | 4/4     | 3/5    | 2/3           | 2/2        | 2/6        |      13 | 0.77 |
| AR-GLR-CUSUM          | 4/4     | 3/5    | 2/3           | 2/2        | 3/6        |      14 | 0.94 |
| LSTM-GLR-CUSUM        | 4/4     | 3/5    | 1/3           | 2/2        | 2/6        |      12 | 0.4  |
| Shewhart              | 3/4     | 3/5    | 1/3           | 2/2        | 3/6        |      12 | 0.8  |
| AR-CUSUM              | 4/4     | 3/5    | 2/3           | 2/2        | 2/6        |      13 | 0.73 |
| GLR-CUSUM             | 4/4     | 3/5    | 2/3           | 2/2        | 2/6        |      13 | 0.91 |
| LSTM-Shiryaev-Roberts | 4/4     | 3/5    | 1/3           | 2/2        | 1/6        |      11 | 0.95 |
| AR-BOCPD              | 4/4     | 3/5    | 2/3           | 0/2        | 3/6        |      12 | 0.63 |
| AE + CUSUM (unsup.)   | 4/4     | 3/5    | 1/3           | 2/2        | 3/6        |      13 | 0.91 |
| MV-GLR (GMF)          | 2/4     | 3/5    | 1/3           | 2/2        | 3/6        |      11 | 0.77 |
| AE (unsup.)           | 4/4     | 3/5    | 0/3           | 2/2        | 3/6        |      12 | 0.91 |
| AR-MV-GLR (GMF)       | 2/4     | 3/5    | 0/3           | 2/2        | 3/6        |      10 | 0.42 |
| EWMA                  | 2/4     | 3/5    | 2/3           | 2/2        | 2/6        |      11 | 0.87 |
| NP-CUSUM (adaptive)   | 3/4     | 2/5    | 2/3           | 1/2        | 3/6        |      11 | 0.94 |
| LSTM-CUSUM            | 4/4     | 3/5    | 1/3           | 2/2        | 1/6        |      11 | 0.5  |
| NUNC-Local            | 2/4     | 1/5    | 2/3           | 2/2        | 3/6        |      10 | 0.98 |
| Shiryaev-Roberts      | 2/4     | 1/5    | 2/3           | 2/2        | 2/6        |       9 | 0.98 |
| CUSUM                 | 2/4     | 1/5    | 2/3           | 2/2        | 2/6        |       9 | 0.98 |
| NEWMA                 | 2/4     | 1/5    | 2/3           | 1/2        | 1/6        |       7 | 0.45 |
| BOCPD                 | 2/4     | 1/5    | 1/3           | 0/2        | 1/6        |       5 | 0.94 |
| CUSUM-Poisson         | 1/4     | 0/5    | 2/3           | 0/2        | 0/6        |       3 | 0.94 |
| Binary-CUSUM          | 2/4     | 0/5    | 0/3           | 0/2        | 0/6        |       2 | 0.7  |
| Kernel-CUSUM          | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |

## LSTM models (one per fold × seed; selected by validation NLL on training data)

|                 |   val_nll |   epochs |   n_train |   n_val |   L |   hidden |
|:----------------|----------:|---------:|----------:|--------:|----:|---------:|
| Monday|seed0    |  0.252243 |       35 |       489 |      90 |  15 |       32 |
| Tuesday|seed0   |  0.238073 |       42 |       637 |     115 |  15 |       32 |
| Wednesday|seed0 |  0.120461 |       50 |       705 |     127 |  15 |       32 |
| Thursday|seed0  |  0.379154 |       20 |       641 |     116 |  15 |       32 |
| Friday|seed0    |  0.220134 |       27 |       776 |     140 |  15 |       32 |
| Monday|seed1    |  0.249068 |       38 |       489 |      90 |  15 |       32 |
| Tuesday|seed1   |  0.228532 |       37 |       637 |     115 |  15 |       32 |
| Wednesday|seed1 |  0.136002 |       32 |       705 |     127 |  15 |       32 |
| Thursday|seed1  |  0.392791 |       18 |       641 |     116 |  15 |       32 |
| Friday|seed1    |  0.205387 |       32 |       776 |     140 |  15 |       32 |
| Monday|seed2    |  0.242742 |       39 |       489 |      90 |  15 |       32 |
| Tuesday|seed2   |  0.214221 |       46 |       637 |     115 |  15 |       32 |
| Wednesday|seed2 |  0.116781 |       37 |       705 |     127 |  15 |       32 |
| Thursday|seed2  |  0.416956 |       20 |       641 |     116 |  15 |       32 |
| Friday|seed2    |  0.205771 |       29 |       776 |     140 |  15 |       32 |
| Monday|seed3    |  0.290925 |       35 |       489 |      90 |  15 |       32 |
| Tuesday|seed3   |  0.24857  |       34 |       637 |     115 |  15 |       32 |
| Wednesday|seed3 |  0.139347 |       32 |       705 |     127 |  15 |       32 |
| Thursday|seed3  |  0.449461 |       19 |       641 |     116 |  15 |       32 |
| Friday|seed3    |  0.209452 |       41 |       776 |     140 |  15 |       32 |
| Monday|seed4    |  0.262542 |       39 |       489 |      90 |  15 |       32 |
| Tuesday|seed4   |  0.24828  |       38 |       637 |     115 |  15 |       32 |
| Wednesday|seed4 |  0.122777 |       33 |       705 |     127 |  15 |       32 |
| Thursday|seed4  |  0.437602 |       18 |       641 |     116 |  15 |       32 |
| Friday|seed4    |  0.212514 |       35 |       776 |     140 |  15 |       32 |