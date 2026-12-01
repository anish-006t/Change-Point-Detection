# Day-wise CV: `pcap10_static_lodo`

Folds (test ← train): [('Monday', ['Tuesday', 'Wednesday', 'Thursday', 'Friday']), ('Tuesday', ['Monday', 'Wednesday', 'Thursday', 'Friday']), ('Wednesday', ['Monday', 'Tuesday', 'Thursday', 'Friday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday', 'Friday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 166.2 min

**det @ x FA/h** = episodes detected (of 27) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| LSTM-Shewhart         | ML: LSTM forecaster       | 16.6 ± 0.4       | 18.9 ± 0.1     | [14, 23]    | ≥20.1 ± 0.9    | ≥20.4 ± 1.0    |               17.4 |                0.59 |                           181 |                       18.4 |        29   |
| AR-Shewhart           | classical: AR-whitened    | 9.0              | 17.2           | [12, 22]    | 19.0           | ≥21.0          |               19   |                1.26 |                           140 |                       15   |         0.6 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 14.9 ± 1.3       | 17.0 ± 0.7     | [12, 21]    | 18.0 ± 0.6     | ≥20.5 ± 0.5    |               17.4 |                1.27 |                            83 |                       17   |        31.5 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 13.4             | 16.0           | [11, 21]    | 17.0           | ≥19.0          |               13   |                0.42 |                            70 |                       13   |         6   |
| Shewhart              | classical: IID            | 13.4             | ≥16.0          | [11, 21]    | ≥16.0          | ≥16.0          |               11   |                0.42 |                            60 |                       11   |         0.2 |
| AE (unsup.)           | ML: autoencoder           | 14.9             | 15.0           | [10, 20]    | 17.0           | ≥17.0          |               15   |                0.52 |                           190 |                       15   |        48.1 |
| AE + CUSUM (unsup.)   | ML: autoencoder           | 12.9             | 14.5           | [10, 20]    | 17.0           | ≥19.0          |               14   |                1.26 |                           100 |                       15   |        41.7 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | n/r (min 0.3)    | 12.5 ± 1.0     | [8, 18]     | 14.9 ± 1.5     | 19.3 ± 0.6     |               15.6 |                2.39 |                           110 |                       13.6 |        28.1 |
| AR-BOCPD              | classical: AR-whitened    | 10.0             | 12.5           | [8, 17]     | 14.7           | 19.6           |               15   |                1.64 |                           100 |                       12   |       183   |
| LSTM-CUSUM            | ML: LSTM forecaster       | n/r (min 0.3)    | 12.5 ± 0.6     | [7, 17]     | 14.4 ± 1.4     | 19.1 ± 0.8     |               15   |                2.4  |                           104 |                       13   |        25.5 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 10.6             | 11.0           | [6, 16]     | 12.8           | 17.2           |               11   |                0.94 |                           100 |                       13   |         1.1 |
| AR-CUSUM              | classical: AR-whitened    | 10.0             | 10.0           | [5, 15]     | 13.0           | 17.0           |               10   |                0.98 |                           100 |                       13   |         1   |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | 9.2              | 10.0           | [5, 15]     | 11.9           | 14.9           |               10   |                1.29 |                           190 |                       10   |         3.1 |
| MV-GLR (GMF)          | classical: IID            | 6.6              | 10.0           | [5, 15]     | 13.9           | 19.5           |               14   |                2.03 |                           185 |                       14   |         1.9 |
| NUNC-Local            | classical: non-parametric | 8.1              | 9.6            | [5, 14]     | 12.9           | 23.5           |               10   |                1.15 |                           375 |                        9   |       238.3 |
| NP-CUSUM (adaptive)   | classical: non-parametric | 5.7              | 9.6            | [6, 13]     | 16.1           | ≥17.0          |               13   |                1.22 |                           510 |                       13   |         0.1 |
| GLR-CUSUM             | classical: IID            | 5.1              | 6.2            | [2, 10]     | 9.8            | 17.1           |                8   |                1.64 |                           130 |                        9   |         4.6 |
| CUSUM                 | classical: IID            | 2.6              | 6.1            | [2, 10]     | 12.2           | 17.1           |               12   |                1.92 |                           340 |                       12   |         0.2 |
| Shiryaev-Roberts      | classical: IID            | 2.5              | 6.1            | [2, 10]     | 12.8           | 17.6           |               13   |                2.03 |                           330 |                       13   |         0.3 |
| BOCPD                 | classical: Bayesian       | 2.8              | 5.5            | [2, 9]      | 12.7           | ≥14.0          |               12   |                1.61 |                           155 |                       10   |       230.9 |
| EWMA                  | classical: IID            | 4.7              | 5.4            | [2, 9]      | 6.0            | 15.5           |                6   |                2.45 |                           125 |                        9   |         0.1 |
| NEWMA                 | classical: non-parametric | 4.0              | 4.3            | [1, 8]      | 9.0            | 15.5           |                5   |                1.15 |                           100 |                        6   |        28   |
| Kernel-CUSUM          | classical: non-parametric | n/r (min 0.8)    | 3.9            | [1, 7]      | 9.9            | 15.1           |               12   |                2.27 |                           305 |                       12   |         1.5 |
| Binary-CUSUM          | classical: non-parametric | n/r (min 0.8)    | 3.0            | [1, 6]      | 5.7            | 13.2           |               10   |                3.36 |                           260 |                       11   |         0.2 |
| CUSUM-Poisson         | classical: IID            | n/r (min 2.3)    | n/r (min 2.3)  | n/r         | n/r (min 2.3)  | 7.0            |                5   |                4.41 |                           160 |                        7   |         0.2 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only |   B_only |   both |   p_value |   FA_A |   FA_B |
|:----------------------|:-----------------|---------:|---------:|-------:|----------:|-------:|-------:|
| LSTM-CUSUM            | CUSUM            |        7 |        1 |      5 |     0.07  |   0.89 |   0.98 |
| LSTM-CUSUM            | AR-CUSUM         |        4 |        2 |      8 |     0.688 |   0.89 |   0.98 |
| LSTM-CUSUM            | LSTM-Shewhart    |        0 |        7 |     12 |     0.016 |   0.89 |   0.87 |
| AR-CUSUM              | CUSUM            |        5 |        1 |      5 |     0.219 |   0.98 |   0.98 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |        7 |        1 |      5 |     0.07  |   0.89 |   0.98 |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   | fragments (7)   |   total | FA   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|:----------------|--------:|:-----|
| LSTM-Shewhart         | 4/4     | 4/7    | 3/4           | 3/4        | 5/8        | 3/7             |      19 | 0.87 |
| AR-Shewhart           | 3/4     | 5/7    | 1/4           | 4/4        | 4/8        | 4/7             |      17 | 0.98 |
| LSTM-GLR-CUSUM        | 4/4     | 4/7    | 2/4           | 3/4        | 3/8        | 3/7             |      16 | 0.67 |
| AR-GLR-CUSUM          | 2/4     | 4/7    | 3/4           | 2/4        | 3/8        | 2/7             |      14 | 0.66 |
| Shewhart              | 3/4     | 6/7    | 1/4           | 2/4        | 4/8        | 2/7             |      16 | 0.73 |
| AE (unsup.)           | 4/4     | 4/7    | 0/4           | 3/4        | 4/8        | 3/7             |      15 | 0.66 |
| AE + CUSUM (unsup.)   | 4/4     | 5/7    | 0/4           | 3/4        | 3/8        | 4/7             |      15 | 0.77 |
| LSTM-Shiryaev-Roberts | 4/4     | 3/7    | 1/4           | 2/4        | 2/8        | 0/7             |      12 | 0.89 |
| AR-BOCPD              | 4/4     | 3/7    | 1/4           | 1/4        | 2/8        | 2/7             |      11 | 0.7  |
| LSTM-CUSUM            | 4/4     | 3/7    | 1/4           | 2/4        | 2/8        | 0/7             |      12 | 0.89 |
| AR-Shiryaev-Roberts   | 2/4     | 4/7    | 1/4           | 3/4        | 1/8        | 2/7             |      11 | 0.94 |
| AR-CUSUM              | 2/4     | 3/7    | 1/4           | 3/4        | 1/8        | 1/7             |      10 | 0.98 |
| AR-MV-GLR (GMF)       | 2/4     | 4/7    | 0/4           | 1/4        | 3/8        | 1/7             |      10 | 0.87 |
| MV-GLR (GMF)          | 2/4     | 4/7    | 2/4           | 1/4        | 1/8        | 2/7             |      10 | 0.91 |
| NUNC-Local            | 3/4     | 0/7    | 2/4           | 1/4        | 3/8        | 1/7             |       9 | 0.77 |
| NP-CUSUM (adaptive)   | 2/4     | 1/7    | 1/4           | 2/4        | 2/8        | 1/7             |       8 | 0.91 |
| GLR-CUSUM             | 2/4     | 1/7    | 2/4           | 1/4        | 0/8        | 1/7             |       6 | 0.94 |
| CUSUM                 | 2/4     | 0/7    | 2/4           | 1/4        | 1/8        | 0/7             |       6 | 0.98 |
| Shiryaev-Roberts      | 2/4     | 0/7    | 2/4           | 1/4        | 1/8        | 0/7             |       6 | 0.98 |
| BOCPD                 | 1/4     | 0/7    | 0/4           | 1/4        | 1/8        | 1/7             |       3 | 0.59 |
| EWMA                  | 2/4     | 1/7    | 1/4           | 0/4        | 0/8        | 0/7             |       4 | 0.28 |
| NEWMA                 | 2/4     | 2/7    | 0/4           | 0/4        | 0/8        | 0/7             |       4 | 0.94 |
| Kernel-CUSUM          | 1/4     | 0/7    | 0/4           | 1/4        | 0/8        | 0/7             |       2 | 0.77 |
| Binary-CUSUM          | 1/4     | 0/7    | 0/4           | 1/4        | 0/8        | 1/7             |       2 | 0.8  |
| CUSUM-Poisson         | n/r     | n/r    | n/r           | n/r        | n/r        | nan             |     nan | n/r  |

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