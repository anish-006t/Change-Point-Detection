# Day-wise CV: `pcap60_static_lodo`

Folds (test ← train): [('Monday', ['Tuesday', 'Wednesday', 'Thursday', 'Friday']), ('Tuesday', ['Monday', 'Wednesday', 'Thursday', 'Friday']), ('Wednesday', ['Monday', 'Tuesday', 'Thursday', 'Friday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday', 'Friday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 51.1 min

**det @ x FA/h** = episodes detected (of 27) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| AR-GLR-CUSUM          | classical: AR-whitened    | 15.5             | 16.5           | [12, 21]    | 17.0           | ≥19.0          |               17   |                0.7  |                            60 |                       14   |         3.1 |
| LSTM-Shewhart         | ML: LSTM forecaster       | 15.3 ± 0.4       | 16.4 ± 0.5     | [11, 21]    | 17.0 ± 0.1     | ≥18.2 ± 0.5    |               16   |                0.77 |                            60 |                       16.4 |         2.9 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 13.4             | 16.1           | [11, 21]    | 18.5           | 18.9           |               17   |                1.12 |                            60 |                       18   |         0.8 |
| AR-Shewhart           | classical: AR-whitened    | 12.5             | 16.0           | [11, 21]    | 16.0           | ≥19.0          |               16   |                0.94 |                            60 |                       13   |         0.5 |
| Shewhart              | classical: IID            | 12.8             | 15.8           | [11, 21]    | 17.0           | ≥18.0          |               14   |                0.8  |                            60 |                       12   |         0.2 |
| AR-CUSUM              | classical: AR-whitened    | 13.8             | 15.5           | [11, 20]    | 17.9           | 19.0           |               16   |                1.15 |                            60 |                       17   |         0.5 |
| GLR-CUSUM             | classical: IID            | 9.5              | 15.5           | [11, 20]    | 18.1           | 19.8           |               17   |                1.36 |                            60 |                       18   |         2.5 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 14.1 ± 0.5       | 14.9 ± 0.5     | [10, 20]    | 16.7 ± 0.7     | 18.3 ± 0.4     |               15.2 |                1.27 |                            66 |                       15.6 |         5.7 |
| MV-GLR (GMF)          | classical: IID            | 11.8             | 14.1           | [9, 19]     | 17.0           | 19.7           |               16   |                1.64 |                            60 |                       16   |         1.3 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | 12.4             | 13.9           | [9, 19]     | 15.6           | 17.9           |               14   |                1.05 |                            90 |                       14   |         1.7 |
| AE + CUSUM (unsup.)   | ML: autoencoder           | 12.6             | 13.5           | [9, 18]     | 15.9           | ≥16.0          |               12   |                1.08 |                           120 |                       14   |        32.2 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | 11.2 ± 0.5       | 13.4 ± 1.2     | [8, 17]     | 17.2 ± 0.5     | 19.3 ± 0.6     |               16   |                1.41 |                            84 |                       16.8 |         3.2 |
| AE (unsup.)           | ML: autoencoder           | 10.4             | 13.2           | [8, 18]     | 16.8           | 17.8           |               13   |                0.91 |                            60 |                       14   |        31   |
| AR-BOCPD              | classical: AR-whitened    | 12.0             | 13.0           | [9, 18]     | 16.6           | 21.8           |               13   |                1.39 |                            60 |                       12   |        66.7 |
| NP-CUSUM (adaptive)   | classical: non-parametric | 8.9              | 12.1           | [8, 17]     | 19.4           | ≥20.0          |               13   |                1.05 |                           180 |                       14   |         0.1 |
| EWMA                  | classical: IID            | 10.7             | 12.1           | [8, 17]     | 15.5           | 20.0           |               15   |                1.64 |                           120 |                       15   |         0.2 |
| LSTM-CUSUM            | ML: LSTM forecaster       | 11.4 ± 0.6       | 12.0 ± 0.6     | [7, 17]     | 16.9 ± 0.7     | 18.5 ± 0.4     |               16.4 |                1.64 |                           120 |                       16.4 |         3   |
| Shiryaev-Roberts      | classical: IID            | 7.3              | 10.4           | [6, 15]     | 16.5           | ≥21.0          |               12   |                1.32 |                           270 |                       16   |         0.4 |
| NUNC-Local            | classical: non-parametric | 9.5              | 10.2           | [6, 15]     | ≥14.0          | ≥14.0          |               10   |                0.98 |                           510 |                        9   |       121.8 |
| CUSUM                 | classical: IID            | 7.5              | 9.9            | [6, 15]     | 14.9           | ≥20.0          |               14   |                1.32 |                           240 |                       16   |         0.1 |
| NEWMA                 | classical: non-parametric | 7.1              | 8.2            | [4, 13]     | 10.9           | 18.2           |               12   |                2.2  |                           180 |                       12   |         7.4 |
| BOCPD                 | classical: Bayesian       | 5.0              | 5.0            | [1, 9]      | 12.9           | ≥17.0          |                5   |                1.43 |                            60 |                       10   |        71.5 |
| CUSUM-Poisson         | classical: IID            | n/r (min 0.7)    | 3.9            | [1, 8]      | 6.9            | 12.4           |                6   |                1.12 |                            90 |                        8   |         0.2 |
| Binary-CUSUM          | classical: non-parametric | n/r (min 0.7)    | 2.5            | [1, 4]      | 10.8           | ≥19.0          |               13   |                2.41 |                           300 |                       12   |         0.2 |
| Kernel-CUSUM          | classical: non-parametric | n/r (min 1.2)    | n/r (min 1.2)  | n/r         | 9.7            | ≥15.0          |               11   |                2.16 |                           300 |                       11   |         1.4 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only |   B_only |   both |   p_value |   FA_A |   FA_B |
|:----------------------|:-----------------|---------:|---------:|-------:|----------:|-------:|-------:|
| LSTM-CUSUM            | CUSUM            |        4 |        2 |      7 |     0.688 |   0.5  |   0.98 |
| LSTM-CUSUM            | AR-CUSUM         |        0 |        3 |     11 |     0.25  |   0.5  |   0.73 |
| LSTM-CUSUM            | LSTM-Shewhart    |        0 |        5 |     11 |     0.062 |   0.5  |   0.98 |
| AR-CUSUM              | CUSUM            |        5 |        0 |      9 |     0.062 |   0.73 |   0.98 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |        4 |        2 |      7 |     0.688 |   0.95 |   0.98 |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   | fragments (7)   |   total | FA   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|:----------------|--------:|:-----|
| AR-GLR-CUSUM          | 4/4     | 4/7    | 2/4           | 3/4        | 3/8        | 2/7             |      16 | 0.94 |
| LSTM-Shewhart         | 4/4     | 4/7    | 2/4           | 2/4        | 4/8        | 1/7             |      16 | 0.98 |
| AR-Shiryaev-Roberts   | 4/4     | 3/7    | 2/4           | 3/4        | 2/8        | 1/7             |      14 | 0.77 |
| AR-Shewhart           | 4/4     | 4/7    | 2/4           | 2/4        | 4/8        | 1/7             |      16 | 0.94 |
| Shewhart              | 3/4     | 5/7    | 1/4           | 2/4        | 3/8        | 2/7             |      14 | 0.8  |
| AR-CUSUM              | 4/4     | 3/7    | 2/4           | 3/4        | 2/8        | 1/7             |      14 | 0.73 |
| GLR-CUSUM             | 4/4     | 4/7    | 2/4           | 3/4        | 2/8        | 2/7             |      15 | 0.91 |
| LSTM-GLR-CUSUM        | 4/4     | 4/7    | 1/4           | 2/4        | 2/8        | 1/7             |      13 | 0.4  |
| MV-GLR (GMF)          | 2/4     | 4/7    | 1/4           | 2/4        | 3/8        | 1/7             |      12 | 0.77 |
| AR-MV-GLR (GMF)       | 2/4     | 4/7    | 0/4           | 3/4        | 3/8        | 2/7             |      12 | 0.42 |
| AE + CUSUM (unsup.)   | 4/4     | 3/7    | 1/4           | 3/4        | 4/8        | 2/7             |      15 | 0.91 |
| LSTM-Shiryaev-Roberts | 4/4     | 3/7    | 1/4           | 2/4        | 1/8        | 0/7             |      11 | 0.95 |
| AE (unsup.)           | 4/4     | 4/7    | 0/4           | 2/4        | 3/8        | 1/7             |      13 | 0.91 |
| AR-BOCPD              | 4/4     | 3/7    | 2/4           | 1/4        | 3/8        | 1/7             |      13 | 0.63 |
| NP-CUSUM (adaptive)   | 3/4     | 2/7    | 2/4           | 1/4        | 3/8        | 0/7             |      11 | 0.94 |
| EWMA                  | 2/4     | 3/7    | 2/4           | 2/4        | 2/8        | 0/7             |      11 | 0.87 |
| LSTM-CUSUM            | 4/4     | 3/7    | 1/4           | 2/4        | 1/8        | 0/7             |      11 | 0.5  |
| Shiryaev-Roberts      | 2/4     | 1/7    | 2/4           | 2/4        | 2/8        | 0/7             |       9 | 0.98 |
| NUNC-Local            | 2/4     | 1/7    | 2/4           | 2/4        | 3/8        | 0/7             |      10 | 0.98 |
| CUSUM                 | 2/4     | 1/7    | 2/4           | 2/4        | 2/8        | 0/7             |       9 | 0.98 |
| NEWMA                 | 2/4     | 1/7    | 2/4           | 1/4        | 1/8        | 0/7             |       7 | 0.45 |
| BOCPD                 | 2/4     | 1/7    | 1/4           | 0/4        | 1/8        | 0/7             |       5 | 0.94 |
| CUSUM-Poisson         | 1/4     | 0/7    | 2/4           | 1/4        | 0/8        | 1/7             |       4 | 0.94 |
| Binary-CUSUM          | 2/4     | 0/7    | 0/4           | 0/4        | 0/8        | 0/7             |       2 | 0.7  |
| Kernel-CUSUM          | n/r     | n/r    | n/r           | n/r        | n/r        | nan             |     nan | n/r  |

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