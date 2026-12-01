# Day-wise CV: `pcap60_adaptive_lodo`

Folds (test ← train): [('Monday', ['Tuesday', 'Wednesday', 'Thursday', 'Friday']), ('Tuesday', ['Monday', 'Wednesday', 'Thursday', 'Friday']), ('Wednesday', ['Monday', 'Tuesday', 'Thursday', 'Friday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday', 'Friday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 62.2 min

**det @ x FA/h** = episodes detected (of 20) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| CUSUM                 | classical: IID            | n/r (min 0.5)    | 16.8           | [13, 19]    | 16.8           | 18.0           |               17   |                2.55 |                            60 |                       16   |         0.6 |
| Shiryaev-Roberts      | classical: IID            | n/r (min 0.6)    | 16.3           | [13, 19]    | 17.3           | 18.0           |               18   |                2.3  |                            60 |                       15   |         0.5 |
| LSTM-CUSUM            | ML: LSTM forecaster       | n/r (min 0.4)    | 16.2 ± 0.6     | [12, 19]    | 16.7 ± 0.5     | 17.7 ± 0.1     |               17   |                3.63 |                            18 |                       16   |         4.4 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 14.6 ± 0.2       | 15.9 ± 0.4     | [12, 19]    | 16.8 ± 0.4     | 17.4 ± 0.4     |               17.4 |                3.33 |                             6 |                       15.4 |         6.3 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | 15.4 ± 0.6       | 15.7 ± 0.8     | [11, 18]    | 16.6 ± 0.6     | 18.0 ± 0.2     |               16.8 |                3.34 |                            48 |                       16.2 |         4.5 |
| EWMA                  | classical: IID            | 12.4             | 15.0           | [11, 18]    | 16.0           | 18.0           |               18   |                3.03 |                            60 |                       14   |         0.2 |
| GLR-CUSUM             | classical: IID            | 13.2             | 14.8           | [11, 18]    | 16.7           | 18.0           |               16   |                3.14 |                            30 |                       15   |         2.1 |
| LSTM-Shewhart         | ML: LSTM forecaster       | 13.4 ± 0.5       | 14.5 ± 0.3     | [10, 18]    | 15.5 ± 0.3     | 16.8 ± 0.7     |               16.2 |                3.42 |                            36 |                       14.6 |         4.5 |
| AR-CUSUM              | classical: AR-whitened    | 13.2             | 14.5           | [10, 18]    | 15.0           | 15.0           |               15   |                4.64 |                             0 |                       14   |         0.6 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 12.7             | 14.3           | [10, 18]    | 15.0           | 16.0           |               15   |                3.87 |                            60 |                       14   |         0.9 |
| MV-GLR (GMF)          | classical: IID            | n/r (min 0.6)    | 14.0           | [10, 18]    | 15.0           | 16.0           |               15   |                2.65 |                            60 |                       14   |         1.5 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 13.3             | 13.7           | [10, 17]    | 14.2           | 15.2           |               15   |                3.59 |                             0 |                       14   |         3   |
| AR-Shewhart           | classical: AR-whitened    | 6.6              | 13.2           | [9, 16]     | 15.0           | 15.9           |               15   |                2.68 |                            60 |                       11   |         0.5 |
| Shewhart              | classical: IID            | 10.8             | 12.9           | [9, 17]     | 15.0           | 15.0           |               15   |                3    |                            60 |                       11   |         0.1 |
| NP-CUSUM (adaptive)   | classical: non-parametric | 11.1             | 12.7           | [9, 16]     | 16.3           | 18.0           |               17   |                2.44 |                            60 |                       13   |         0.2 |
| NUNC-Local            | classical: non-parametric | 11.3             | 12.3           | [8, 15]     | ≥14.0          | ≥14.0          |               12   |                1.57 |                           510 |                       12   |       130.4 |
| BOCPD                 | classical: Bayesian       | n/r (min 0.5)    | 12.2           | [8, 16]     | 14.0           | 18.1           |               13   |                1.36 |                           120 |                        8   |        76.2 |
| NEWMA                 | classical: non-parametric | n/r (min 0.5)    | 12.1           | [7, 16]     | 13.5           | 15.0           |               15   |                2.96 |                           120 |                        8   |        22.8 |
| Kernel-CUSUM          | classical: non-parametric | n/r (min 0.6)    | 11.2           | [7, 15]     | 13.0           | ≥14.0          |               13   |                2.79 |                           180 |                       11   |         1.7 |
| AE + CUSUM (unsup.)   | ML: autoencoder           | n/r (min 0.8)    | 10.7           | [6, 15]     | 12.0           | ≥13.0          |               13   |                2.93 |                            60 |                       12   |        31.9 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | n/r (min 0.6)    | 10.3           | [7, 14]     | 14.1           | 16.0           |               16   |                4.95 |                            60 |                        9   |         1.8 |
| AE (unsup.)           | ML: autoencoder           | 10.0             | 10.1           | [6, 14]     | 13.0           | 14.0           |               14   |                3.49 |                            60 |                       11   |        32.3 |
| CUSUM-Poisson         | classical: IID            | 7.0              | 10.0           | [6, 14]     | 15.6           | 19.0           |               17   |                3.59 |                             0 |                       12   |         0.4 |
| AR-BOCPD              | classical: AR-whitened    | 5.1              | 8.5            | [5, 12]     | 9.8            | 17.4           |               10   |                2.2  |                           120 |                        9   |        82.7 |
| Binary-CUSUM          | classical: non-parametric | n/r (min 1.1)    | n/r (min 1.1)  | n/r         | 16.7           | 18.4           |               18   |                4.36 |                            60 |                       14   |         0.2 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only |   B_only |   both |   p_value |   FA_A |   FA_B |
|:----------------------|:-----------------|---------:|---------:|-------:|----------:|-------:|-------:|
| LSTM-CUSUM            | CUSUM            |        0 |        1 |     16 |     1     |   0.93 |   0.77 |
| LSTM-CUSUM            | AR-CUSUM         |        2 |        0 |     14 |     0.5   |   0.93 |   0.66 |
| LSTM-CUSUM            | LSTM-Shewhart    |        3 |        1 |     13 |     0.625 |   0.93 |   0.81 |
| AR-CUSUM              | CUSUM            |        0 |        3 |     14 |     0.25  |   0.66 |   0.77 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |        1 |        2 |     14 |     1     |   0.89 |   0.7  |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   |   total | FA   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|--------:|:-----|
| CUSUM                 | 4/4     | 5/5    | 3/3           | 2/2        | 3/6        |      17 | 0.77 |
| Shiryaev-Roberts      | 3/4     | 5/5    | 3/3           | 2/2        | 3/6        |      16 | 0.7  |
| LSTM-CUSUM            | 4/4     | 4/5    | 3/3           | 2/2        | 3/6        |      16 | 0.93 |
| LSTM-GLR-CUSUM        | 4/4     | 3/5    | 3/3           | 2/2        | 3/6        |      15 | 0.67 |
| LSTM-Shiryaev-Roberts | 4/4     | 3/5    | 3/3           | 2/2        | 3/6        |      15 | 0.89 |
| EWMA                  | 2/4     | 3/5    | 2/3           | 2/2        | 2/6        |      11 | 0.35 |
| GLR-CUSUM             | 2/4     | 4/5    | 3/3           | 2/2        | 3/6        |      14 | 0.73 |
| LSTM-Shewhart         | 4/4     | 3/5    | 1/3           | 2/2        | 4/6        |      14 | 0.81 |
| AR-CUSUM              | 4/4     | 3/5    | 2/3           | 2/2        | 3/6        |      14 | 0.66 |
| AR-Shiryaev-Roberts   | 4/4     | 3/5    | 2/3           | 2/2        | 3/6        |      14 | 0.77 |
| MV-GLR (GMF)          | 4/4     | 3/5    | 3/3           | 2/2        | 2/6        |      14 | 0.84 |
| AR-GLR-CUSUM          | 4/4     | 3/5    | 2/3           | 2/2        | 2/6        |      13 | 0.31 |
| AR-Shewhart           | 1/4     | 1/5    | 2/3           | 2/2        | 2/6        |       8 | 0.8  |
| Shewhart              | 1/4     | 3/5    | 2/3           | 2/2        | 2/6        |      10 | 0.38 |
| NP-CUSUM (adaptive)   | 4/4     | 2/5    | 2/3           | 1/2        | 3/6        |      12 | 0.56 |
| NUNC-Local            | 3/4     | 1/5    | 3/3           | 2/2        | 3/6        |      12 | 0.84 |
| BOCPD                 | 4/4     | 2/5    | 1/3           | 2/2        | 3/6        |      12 | 0.91 |
| NEWMA                 | 4/4     | 1/5    | 2/3           | 2/2        | 3/6        |      12 | 0.94 |
| Kernel-CUSUM          | 4/4     | 0/5    | 2/3           | 2/2        | 2/6        |      10 | 0.63 |
| AE + CUSUM (unsup.)   | 3/4     | 3/5    | 0/3           | 2/2        | 2/6        |      10 | 0.8  |
| AR-MV-GLR (GMF)       | 1/4     | 3/5    | 0/3           | 2/2        | 1/6        |       7 | 0.56 |
| AE (unsup.)           | 4/4     | 3/5    | 0/3           | 2/2        | 1/6        |      10 | 0.98 |
| CUSUM-Poisson         | 0/4     | 0/5    | 1/3           | 2/2        | 1/6        |       4 | 0.24 |
| AR-BOCPD              | 1/4     | 1/5    | 2/3           | 0/2        | 1/6        |       5 | 0.49 |
| Binary-CUSUM          | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |

## LSTM models (one per fold × seed; selected by validation NLL on training data)

|                 |   val_nll |   epochs |   n_train |   n_val |   L |   hidden |
|:----------------|----------:|---------:|----------:|--------:|----:|---------:|
| Monday|seed0    | 0.0431919 |       37 |       489 |      90 |  15 |       32 |
| Tuesday|seed0   | 0.262947  |       21 |       637 |     115 |  15 |       32 |
| Wednesday|seed0 | 0.0916657 |       22 |       705 |     127 |  15 |       32 |
| Thursday|seed0  | 0.365823  |       20 |       641 |     116 |  15 |       32 |
| Friday|seed0    | 0.202052  |       21 |       776 |     140 |  15 |       32 |
| Monday|seed1    | 0.0549882 |       38 |       489 |      90 |  15 |       32 |
| Tuesday|seed1   | 0.288869  |       20 |       637 |     115 |  15 |       32 |
| Wednesday|seed1 | 0.112252  |       22 |       705 |     127 |  15 |       32 |
| Thursday|seed1  | 0.370539  |       18 |       641 |     116 |  15 |       32 |
| Friday|seed1    | 0.197034  |       18 |       776 |     140 |  15 |       32 |
| Monday|seed2    | 0.0329643 |       40 |       489 |      90 |  15 |       32 |
| Tuesday|seed2   | 0.263896  |       24 |       637 |     115 |  15 |       32 |
| Wednesday|seed2 | 0.10017   |       24 |       705 |     127 |  15 |       32 |
| Thursday|seed2  | 0.414498  |       18 |       641 |     116 |  15 |       32 |
| Friday|seed2    | 0.216364  |       21 |       776 |     140 |  15 |       32 |
| Monday|seed3    | 0.0968299 |       38 |       489 |      90 |  15 |       32 |
| Tuesday|seed3   | 0.283066  |       24 |       637 |     115 |  15 |       32 |
| Wednesday|seed3 | 0.102764  |       23 |       705 |     127 |  15 |       32 |
| Thursday|seed3  | 0.425231  |       22 |       641 |     116 |  15 |       32 |
| Friday|seed3    | 0.221802  |       22 |       776 |     140 |  15 |       32 |
| Monday|seed4    | 0.0300897 |       42 |       489 |      90 |  15 |       32 |
| Tuesday|seed4   | 0.27705   |       23 |       637 |     115 |  15 |       32 |
| Wednesday|seed4 | 0.0964762 |       21 |       705 |     127 |  15 |       32 |
| Thursday|seed4  | 0.390561  |       19 |       641 |     116 |  15 |       32 |
| Friday|seed4    | 0.212598  |       18 |       776 |     140 |  15 |       32 |