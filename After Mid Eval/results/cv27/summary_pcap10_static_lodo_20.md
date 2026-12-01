# Day-wise CV: `pcap10_static_lodo`

Folds (test ← train): [('Monday', ['Tuesday', 'Wednesday', 'Thursday', 'Friday']), ('Tuesday', ['Monday', 'Wednesday', 'Thursday', 'Friday']), ('Wednesday', ['Monday', 'Tuesday', 'Thursday', 'Friday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday', 'Friday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 166.2 min

**det @ x FA/h** = episodes detected (of 20) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| LSTM-Shewhart         | ML: LSTM forecaster       | 13.6 ± 0.4       | 15.9 ± 0.1     | [12, 19]    | ≥16.9 ± 0.8    | ≥17.0 ± 0.9    |               14.4 |                0.59 |                           126 |                       15.4 |        29   |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 12.6 ± 1.1       | 14.0 ± 0.7     | [9, 18]     | 14.9 ± 0.5     | ≥16.5 ± 0.4    |               14.4 |                1.27 |                            74 |                       14   |        31.5 |
| Shewhart              | classical: IID            | 11.4             | ≥14.0          | [10, 18]    | ≥14.0          | ≥14.0          |               10   |                0.42 |                            60 |                       10   |         0.2 |
| AR-Shewhart           | classical: AR-whitened    | 7.3              | 13.2           | [9, 17]     | 15.0           | ≥17.0          |               15   |                1.26 |                           330 |                       12   |         0.6 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 10.8             | 12.7           | [9, 17]     | 13.0           | ≥15.0          |               10   |                0.42 |                            75 |                       10   |         6   |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | n/r (min 0.3)    | 12.1 ± 0.6     | [8, 16]     | 13.1 ± 0.8     | 15.4 ± 0.3     |               13.4 |                2.39 |                            90 |                       12.6 |        28.1 |
| AE (unsup.)           | ML: autoencoder           | 12.0             | 12.0           | [8, 16]     | 14.0           | ≥14.0          |               12   |                0.52 |                           260 |                       12   |        48.1 |
| LSTM-CUSUM            | ML: LSTM forecaster       | n/r (min 0.3)    | 12.0 ± 0.3     | [8, 16]     | 12.7 ± 0.7     | 15.4 ± 0.5     |               13   |                2.4  |                            92 |                       12.2 |        25.5 |
| AE + CUSUM (unsup.)   | ML: autoencoder           | 11.0             | 11.0           | [7, 15]     | 13.0           | ≥14.0          |               11   |                1.26 |                           110 |                       11   |        41.7 |
| AR-BOCPD              | classical: AR-whitened    | 8.0              | 9.8            | [6, 14]     | 11.0           | 14.6           |               11   |                1.64 |                           120 |                        9   |       183   |
| AR-CUSUM              | classical: AR-whitened    | 9.0              | 9.0            | [5, 13]     | 11.0           | 13.0           |                9   |                0.98 |                           100 |                       11   |         1   |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 9.0              | 9.0            | [5, 13]     | 10.8           | 13.4           |                9   |                0.94 |                           100 |                       11   |         1.1 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | 8.3              | 9.0            | [5, 13]     | 9.0            | 10.9           |                9   |                1.29 |                            80 |                        9   |         3.1 |
| NUNC-Local            | classical: non-parametric | 7.1              | 8.6            | [5, 13]     | 11.9           | 19.5           |                9   |                1.15 |                           450 |                        8   |       238.3 |
| NP-CUSUM (adaptive)   | classical: non-parametric | 5.7              | 8.3            | [5, 12]     | 14.8           | ≥16.0          |               11   |                1.22 |                           520 |                       12   |         0.1 |
| MV-GLR (GMF)          | classical: IID            | 5.6              | 8.0            | [4, 12]     | 10.9           | 15.5           |               11   |                2.03 |                           230 |                       11   |         1.9 |
| CUSUM                 | classical: IID            | 2.6              | 6.1            | [2, 10]     | 11.2           | 14.5           |               11   |                1.92 |                           340 |                       11   |         0.2 |
| Shiryaev-Roberts      | classical: IID            | 2.5              | 6.1            | [2, 10]     | 11.9           | 14.6           |               12   |                2.03 |                           430 |                       12   |         0.3 |
| GLR-CUSUM             | classical: IID            | 4.4              | 5.2            | [2, 9]      | 8.8            | 14.3           |                7   |                1.64 |                           170 |                        8   |         4.6 |
| EWMA                  | classical: IID            | 4.3              | 4.7            | [1, 8]      | 5.0            | 12.2           |                5   |                2.45 |                           150 |                        8   |         0.1 |
| BOCPD                 | classical: Bayesian       | 1.9              | 4.5            | [2, 8]      | 10.0           | ≥12.0          |                9   |                1.61 |                           160 |                        8   |       230.9 |
| NEWMA                 | classical: non-parametric | 4.0              | 4.0            | [1, 8]      | 7.0            | 12.5           |                4   |                1.15 |                            90 |                        4   |        28   |
| Kernel-CUSUM          | classical: non-parametric | n/r (min 0.8)    | 3.9            | [1, 7]      | 8.9            | 13.0           |               11   |                2.27 |                           350 |                       10   |         1.5 |
| Binary-CUSUM          | classical: non-parametric | n/r (min 0.8)    | 2.2            | [1, 4]      | 5.3            | 12.2           |                9   |                3.36 |                           320 |                       10   |         0.2 |
| CUSUM-Poisson         | classical: IID            | n/r (min 2.3)    | n/r (min 2.3)  | n/r         | n/r (min 2.3)  | 5.0            |                4   |                4.41 |                           260 |                        5   |         0.2 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only |   B_only |   both |   p_value |   FA_A |   FA_B |
|:----------------------|:-----------------|---------:|---------:|-------:|----------:|-------:|-------:|
| LSTM-CUSUM            | CUSUM            |        7 |        1 |      5 |     0.07  |   0.89 |   0.98 |
| LSTM-CUSUM            | AR-CUSUM         |        4 |        1 |      8 |     0.375 |   0.89 |   0.98 |
| LSTM-CUSUM            | LSTM-Shewhart    |        0 |        4 |     12 |     0.125 |   0.89 |   0.87 |
| AR-CUSUM              | CUSUM            |        4 |        1 |      5 |     0.375 |   0.98 |   0.98 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |        7 |        1 |      5 |     0.07  |   0.89 |   0.98 |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   |   total | FA   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|--------:|:-----|
| LSTM-Shewhart         | 4/4     | 3/5    | 3/3           | 2/2        | 4/6        |      16 | 0.87 |
| LSTM-GLR-CUSUM        | 4/4     | 3/5    | 2/3           | 2/2        | 2/6        |      13 | 0.67 |
| Shewhart              | 3/4     | 5/5    | 1/3           | 2/2        | 3/6        |      14 | 0.73 |
| AR-Shewhart           | 3/4     | 3/5    | 1/3           | 2/2        | 4/6        |      13 | 0.98 |
| AR-GLR-CUSUM          | 2/4     | 3/5    | 3/3           | 2/2        | 2/6        |      12 | 0.66 |
| LSTM-Shiryaev-Roberts | 4/4     | 3/5    | 1/3           | 2/2        | 2/6        |      12 | 0.89 |
| AE (unsup.)           | 4/4     | 3/5    | 0/3           | 2/2        | 3/6        |      12 | 0.66 |
| LSTM-CUSUM            | 4/4     | 3/5    | 1/3           | 2/2        | 2/6        |      12 | 0.89 |
| AE + CUSUM (unsup.)   | 4/4     | 3/5    | 0/3           | 2/2        | 2/6        |      11 | 0.77 |
| AR-BOCPD              | 4/4     | 2/5    | 1/3           | 0/2        | 2/6        |       9 | 0.7  |
| AR-CUSUM              | 2/4     | 3/5    | 1/3           | 2/2        | 1/6        |       9 | 0.98 |
| AR-Shiryaev-Roberts   | 2/4     | 3/5    | 1/3           | 2/2        | 1/6        |       9 | 0.94 |
| AR-MV-GLR (GMF)       | 2/4     | 3/5    | 0/3           | 1/2        | 3/6        |       9 | 0.87 |
| NUNC-Local            | 3/4     | 0/5    | 2/3           | 0/2        | 3/6        |       8 | 0.77 |
| NP-CUSUM (adaptive)   | 2/4     | 1/5    | 1/3           | 1/2        | 2/6        |       7 | 0.91 |
| MV-GLR (GMF)          | 2/4     | 3/5    | 2/3           | 0/2        | 1/6        |       8 | 0.91 |
| CUSUM                 | 2/4     | 0/5    | 2/3           | 1/2        | 1/6        |       6 | 0.98 |
| Shiryaev-Roberts      | 2/4     | 0/5    | 2/3           | 1/2        | 1/6        |       6 | 0.98 |
| GLR-CUSUM             | 2/4     | 1/5    | 2/3           | 0/2        | 0/6        |       5 | 0.94 |
| EWMA                  | 2/4     | 1/5    | 1/3           | 0/2        | 0/6        |       4 | 0.28 |
| BOCPD                 | 1/4     | 0/5    | 0/3           | 0/2        | 1/6        |       2 | 0.59 |
| NEWMA                 | 2/4     | 2/5    | 0/3           | 0/2        | 0/6        |       4 | 0.94 |
| Kernel-CUSUM          | 1/4     | 0/5    | 0/3           | 1/2        | 0/6        |       2 | 0.77 |
| Binary-CUSUM          | 1/4     | 0/5    | 0/3           | 0/2        | 0/6        |       1 | 0.8  |
| CUSUM-Poisson         | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |

## LSTM models (one per fold × seed; selected by validation NLL on training data)

|                 |   val_nll |   epochs |   n_train |   n_val |   L |   hidden |
|:----------------|----------:|---------:|----------:|--------:|----:|---------:|
| Monday|seed0    |  0.109647 |       21 |      3902 |     693 |  30 |       64 |
| Tuesday|seed0   |  0.175905 |       15 |      4682 |     830 |  30 |       64 |
| Wednesday|seed0 |  0.112557 |       15 |      4783 |     847 |  60 |       64 |
| Thursday|seed0  |  0.150353 |       15 |      4603 |     816 |  30 |       64 |
| Friday|seed0    |  0.129696 |       18 |      5362 |     950 |  60 |       64 |
| Monday|seed1    |  0.108559 |       23 |      3902 |     693 |  30 |       64 |
| Tuesday|seed1   |  0.174294 |       20 |      4682 |     830 |  30 |       64 |
| Wednesday|seed1 |  0.114881 |       18 |      4783 |     847 |  60 |       64 |
| Thursday|seed1  |  0.150685 |       20 |      4603 |     816 |  30 |       64 |
| Friday|seed1    |  0.132035 |       14 |      5362 |     950 |  60 |       64 |
| Monday|seed2    |  0.105706 |       23 |      3902 |     693 |  30 |       64 |
| Tuesday|seed2   |  0.176509 |       21 |      4682 |     830 |  30 |       64 |
| Wednesday|seed2 |  0.108626 |       21 |      4783 |     847 |  60 |       64 |
| Thursday|seed2  |  0.152307 |       16 |      4603 |     816 |  30 |       64 |
| Friday|seed2    |  0.138201 |       15 |      5362 |     950 |  60 |       64 |
| Monday|seed3    |  0.107245 |       19 |      3902 |     693 |  30 |       64 |
| Tuesday|seed3   |  0.169351 |       22 |      4682 |     830 |  30 |       64 |
| Wednesday|seed3 |  0.110442 |       15 |      4783 |     847 |  60 |       64 |
| Thursday|seed3  |  0.14692  |       21 |      4603 |     816 |  30 |       64 |
| Friday|seed3    |  0.131373 |       14 |      5362 |     950 |  60 |       64 |
| Monday|seed4    |  0.109236 |       17 |      3902 |     693 |  30 |       64 |
| Tuesday|seed4   |  0.183064 |       12 |      4682 |     830 |  30 |       64 |
| Wednesday|seed4 |  0.114489 |       19 |      4783 |     847 |  60 |       64 |
| Thursday|seed4  |  0.154448 |       18 |      4603 |     816 |  30 |       64 |
| Friday|seed4    |  0.134203 |       17 |      5362 |     950 |  60 |       64 |