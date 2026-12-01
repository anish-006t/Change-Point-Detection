# Day-wise CV: `pcap60_adaptive_lodo`

Folds (test ← train): [('Monday', ['Tuesday', 'Wednesday', 'Thursday', 'Friday']), ('Tuesday', ['Monday', 'Wednesday', 'Thursday', 'Friday']), ('Wednesday', ['Monday', 'Tuesday', 'Thursday', 'Friday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday', 'Friday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 62.2 min

**det @ x FA/h** = episodes detected (of 27) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| CUSUM                 | classical: IID            | n/r (min 0.5)    | 20.3           | [16, 24]    | 20.6           | 23.3           |               21   |                2.55 |                            60 |                       17   |         0.6 |
| Shiryaev-Roberts      | classical: IID            | n/r (min 0.6)    | 20.0           | [16, 23]    | 21.3           | 23.7           |               22   |                2.3  |                            60 |                       16   |         0.5 |
| EWMA                  | classical: IID            | 15.7             | 18.9           | [14, 23]    | 20.0           | 24.0           |               22   |                3.03 |                            30 |                       16   |         0.2 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 16.6 ± 0.3       | 18.7 ± 0.6     | [13, 23]    | 20.3 ± 0.8     | 21.5 ± 0.5     |               21.2 |                3.33 |                             0 |                       17.4 |         6.3 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 15.5             | 18.3           | [13, 23]    | 19.0           | 20.0           |               19   |                3.87 |                             0 |                       16   |         0.9 |
| LSTM-CUSUM            | ML: LSTM forecaster       | n/r (min 0.4)    | 18.3 ± 1.2     | [13, 22]    | 20.3 ± 0.8     | 22.3 ± 0.5     |               21.4 |                3.63 |                            12 |                       18   |         4.4 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | 16.5 ± 0.3       | 18.1 ± 0.6     | [12, 22]    | 19.9 ± 0.6     | 22.2 ± 0.7     |               20.4 |                3.34 |                            36 |                       17.6 |         4.5 |
| AR-CUSUM              | classical: AR-whitened    | 15.9             | 17.9           | [13, 22]    | 19.0           | 19.0           |               19   |                4.64 |                             0 |                       16   |         0.6 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 16.6             | 17.5           | [13, 22]    | 18.2           | 19.2           |               19   |                3.59 |                             0 |                       15   |         3   |
| LSTM-Shewhart         | ML: LSTM forecaster       | 15.0 ± 0.6       | 17.0 ± 0.7     | [12, 21]    | 18.9 ± 0.4     | 21.3 ± 0.9     |               20.4 |                3.42 |                            12 |                       16.4 |         4.5 |
| GLR-CUSUM             | classical: IID            | 14.2             | 16.8           | [13, 21]    | 20.7           | 23.7           |               20   |                3.14 |                            30 |                       17   |         2.1 |
| Shewhart              | classical: IID            | 13.1             | 15.8           | [11, 21]    | 18.5           | 19.0           |               19   |                3    |                             0 |                       13   |         0.1 |
| MV-GLR (GMF)          | classical: IID            | n/r (min 0.6)    | 15.0           | [10, 20]    | 17.0           | 19.5           |               17   |                2.65 |                            60 |                       15   |         1.5 |
| AR-Shewhart           | classical: AR-whitened    | 6.6              | 14.7           | [10, 19]    | 18.2           | 19.9           |               19   |                2.68 |                             0 |                       12   |         0.5 |
| NP-CUSUM (adaptive)   | classical: non-parametric | 11.1             | 14.2           | [10, 19]    | 18.3           | 22.0           |               19   |                2.44 |                           120 |                       14   |         0.2 |
| BOCPD                 | classical: Bayesian       | n/r (min 0.5)    | 13.5           | [8, 18]     | 16.0           | 22.1           |               15   |                1.36 |                           120 |                        8   |        76.2 |
| NUNC-Local            | classical: non-parametric | 11.9             | 13.3           | [8, 17]     | ≥14.0          | ≥14.0          |               13   |                1.57 |                           300 |                       13   |       130.4 |
| NEWMA                 | classical: non-parametric | n/r (min 0.5)    | 13.1           | [8, 18]     | 14.7           | 17.0           |               17   |                2.96 |                            60 |                        9   |        22.8 |
| AE + CUSUM (unsup.)   | ML: autoencoder           | n/r (min 0.8)    | 12.4           | [8, 17]     | 16.0           | ≥17.0          |               17   |                2.93 |                            60 |                       13   |        31.9 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | n/r (min 0.6)    | 12.3           | [8, 17]     | 16.2           | 19.0           |               19   |                4.95 |                            60 |                       11   |         1.8 |
| Kernel-CUSUM          | classical: non-parametric | n/r (min 0.6)    | 12.2           | [7, 17]     | 14.0           | ≥15.0          |               14   |                2.79 |                           150 |                       12   |         1.7 |
| AE (unsup.)           | ML: autoencoder           | 12.0             | 12.2           | [7, 17]     | 16.5           | 18.0           |               18   |                3.49 |                            60 |                       13   |        32.3 |
| CUSUM-Poisson         | classical: IID            | 7.5              | 10.9           | [6, 16]     | 19.4           | 24.0           |               21   |                3.59 |                             0 |                       13   |         0.4 |
| AR-BOCPD              | classical: AR-whitened    | 6.1              | 8.6            | [4, 13]     | 10.5           | 20.7           |               11   |                2.2  |                           120 |                        9   |        82.7 |
| Binary-CUSUM          | classical: non-parametric | n/r (min 1.1)    | n/r (min 1.1)  | n/r         | 18.6           | 22.1           |               21   |                4.36 |                            60 |                       16   |         0.2 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only |   B_only |   both |   p_value |   FA_A |   FA_B |
|:----------------------|:-----------------|---------:|---------:|-------:|----------:|-------:|-------:|
| LSTM-CUSUM            | CUSUM            |        0 |        2 |     18 |     0.5   |   0.93 |   0.77 |
| LSTM-CUSUM            | AR-CUSUM         |        3 |        2 |     15 |     1     |   0.93 |   0.66 |
| LSTM-CUSUM            | LSTM-Shewhart    |        4 |        2 |     14 |     0.688 |   0.93 |   0.81 |
| AR-CUSUM              | CUSUM            |        1 |        4 |     16 |     0.375 |   0.66 |   0.77 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |        1 |        3 |     16 |     0.625 |   0.89 |   0.7  |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   | fragments (7)   |   total | FA   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|:----------------|--------:|:-----|
| CUSUM                 | 4/4     | 7/7    | 3/4           | 3/4        | 3/8        | 3/7             |      20 | 0.77 |
| Shiryaev-Roberts      | 3/4     | 6/7    | 3/4           | 3/4        | 4/8        | 3/7             |      19 | 0.7  |
| EWMA                  | 2/4     | 4/7    | 2/4           | 3/4        | 3/8        | 3/7             |      14 | 0.35 |
| LSTM-GLR-CUSUM        | 4/4     | 4/7    | 3/4           | 3/4        | 3/8        | 2/7             |      17 | 0.67 |
| AR-Shiryaev-Roberts   | 4/4     | 5/7    | 2/4           | 3/4        | 4/8        | 4/7             |      18 | 0.77 |
| LSTM-CUSUM            | 4/4     | 5/7    | 3/4           | 3/4        | 3/8        | 2/7             |      18 | 0.93 |
| LSTM-Shiryaev-Roberts | 4/4     | 4/7    | 3/4           | 3/4        | 3/8        | 2/7             |      17 | 0.89 |
| AR-CUSUM              | 4/4     | 4/7    | 2/4           | 3/4        | 4/8        | 3/7             |      17 | 0.66 |
| AR-GLR-CUSUM          | 4/4     | 5/7    | 2/4           | 3/4        | 2/8        | 3/7             |      16 | 0.31 |
| LSTM-Shewhart         | 4/4     | 4/7    | 1/4           | 2/4        | 5/8        | 2/7             |      16 | 0.81 |
| GLR-CUSUM             | 2/4     | 4/7    | 3/4           | 3/4        | 3/8        | 1/7             |      15 | 0.73 |
| Shewhart              | 1/4     | 5/7    | 2/4           | 2/4        | 2/8        | 2/7             |      12 | 0.38 |
| MV-GLR (GMF)          | 4/4     | 3/7    | 3/4           | 3/4        | 2/8        | 1/7             |      15 | 0.84 |
| AR-Shewhart           | 1/4     | 1/7    | 2/4           | 2/4        | 2/8        | 0/7             |       8 | 0.8  |
| NP-CUSUM (adaptive)   | 4/4     | 2/7    | 2/4           | 1/4        | 3/8        | 0/7             |      12 | 0.56 |
| BOCPD                 | 4/4     | 2/7    | 1/4           | 3/4        | 3/8        | 1/7             |      13 | 0.91 |
| NUNC-Local            | 3/4     | 2/7    | 3/4           | 2/4        | 3/8        | 1/7             |      13 | 0.84 |
| NEWMA                 | 4/4     | 1/7    | 2/4           | 3/4        | 3/8        | 1/7             |      13 | 0.94 |
| AE + CUSUM (unsup.)   | 3/4     | 3/7    | 0/4           | 2/4        | 3/8        | 1/7             |      11 | 0.8  |
| AR-MV-GLR (GMF)       | 1/4     | 4/7    | 0/4           | 3/4        | 1/8        | 2/7             |       9 | 0.56 |
| Kernel-CUSUM          | 4/4     | 0/7    | 2/4           | 3/4        | 2/8        | 1/7             |      11 | 0.63 |
| AE (unsup.)           | 4/4     | 4/7    | 0/4           | 3/4        | 1/8        | 2/7             |      12 | 0.98 |
| CUSUM-Poisson         | 0/4     | 0/7    | 1/4           | 2/4        | 1/8        | 0/7             |       4 | 0.24 |
| AR-BOCPD              | 1/4     | 2/7    | 2/4           | 0/4        | 1/8        | 1/7             |       6 | 0.49 |
| Binary-CUSUM          | n/r     | n/r    | n/r           | n/r        | n/r        | nan             |     nan | n/r  |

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