# Day-wise CV: `pcap10_adaptive_lodo`

Folds (test ← train): [('Monday', ['Tuesday', 'Wednesday', 'Thursday', 'Friday']), ('Tuesday', ['Monday', 'Wednesday', 'Thursday', 'Friday']), ('Wednesday', ['Monday', 'Tuesday', 'Thursday', 'Friday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday', 'Friday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 162.3 min

**det @ x FA/h** = episodes detected (of 20) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| Shiryaev-Roberts      | classical: IID            | 13.4             | 16.3           | [13, 19]    | 17.3           | 18.0           |               18   |                1.85 |                           145 |                       14   |         0.4 |
| CUSUM                 | classical: IID            | 12.0             | 15.0           | [11, 18]    | 17.0           | 18.0           |               17   |                1.92 |                           150 |                       14   |         0.3 |
| GLR-CUSUM             | classical: IID            | 7.0              | 14.0           | [10, 17]    | 15.6           | 18.0           |               15   |                1.85 |                           110 |                       12   |         2.5 |
| Binary-CUSUM          | classical: non-parametric | n/r (min 0.6)    | 13.5           | [10, 17]    | 15.8           | 16.7           |               17   |                3.22 |                           130 |                       11   |         0.3 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 11.3 ± 0.5       | 12.7 ± 0.8     | [8, 16]     | 14.7 ± 0.7     | 16.2 ± 0.3     |               15.6 |                2.57 |                            67 |                       12.6 |        21.7 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | n/r (min 0.5)    | 11.8 ± 0.9     | [8, 16]     | 14.7 ± 0.7     | 16.1 ± 0.1     |               15.8 |                2.61 |                            96 |                       11.4 |        25   |
| NP-CUSUM (adaptive)   | classical: non-parametric | 5.0              | 11.7           | [8, 15]     | 14.5           | ≥17.0          |               14   |                1.92 |                           140 |                       11   |         0.2 |
| LSTM-CUSUM            | ML: LSTM forecaster       | n/r (min 0.5)    | 11.5 ± 0.9     | [8, 16]     | 14.9 ± 0.4     | 16.2 ± 0.4     |               15.6 |                2.59 |                            92 |                       11   |        16.5 |
| Kernel-CUSUM          | classical: non-parametric | n/r (min 0.8)    | 10.8           | [7, 15]     | 15.0           | 15.6           |               15   |                3.15 |                           100 |                       10   |         1.7 |
| EWMA                  | classical: IID            | 8.7              | 10.8           | [7, 15]     | 14.2           | 18.0           |               15   |                2.38 |                           100 |                        8   |         0.2 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 7.4              | 9.2            | [5, 13]     | 11.2           | 14.5           |               12   |                3.43 |                            50 |                        9   |         1.5 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 9.0              | 9.0            | [5, 13]     | 9.9            | 13.2           |                9   |                1.57 |                            50 |                        9   |         4.9 |
| AR-CUSUM              | classical: AR-whitened    | 8.2              | 9.0            | [5, 13]     | 11.0           | 14.4           |               11   |                2.87 |                            50 |                        9   |         0.8 |
| NEWMA                 | classical: non-parametric | n/r (min 0.7)    | 8.1            | [5, 12]     | 11.6           | 14.8           |               15   |                5.35 |                            70 |                        6   |        18.9 |
| AR-Shewhart           | classical: AR-whitened    | 4.3              | 7.4            | [3, 11]     | 9.6            | 12.0           |               12   |                6.5  |                           285 |                        3   |         0.7 |
| CUSUM-Poisson         | classical: IID            | n/r (min 0.9)    | 5.9            | [3, 10]     | 10.5           | 12.0           |               11   |                3.88 |                           100 |                        1   |         0.2 |
| BOCPD                 | classical: Bayesian       | 2.0              | 3.5            | [1, 7]      | 9.5            | ≥13.0          |                2   |                0.8  |                          4005 |                        6   |       242.1 |
| AR-BOCPD              | classical: AR-whitened    | n/r (min 0.9)    | 1.0            | [0, 3]      | 1.0            | 8.5            |                1   |                2.03 |                          1230 |                        6   |       177.2 |
| AE (unsup.)           | ML: autoencoder           | n/r (min 2.4)    | n/r (min 2.4)  | n/r         | n/r (min 2.4)  | 11.9           |               12   |                5.1  |                            70 |                        5   |        26.7 |
| AE + CUSUM (unsup.)   | ML: autoencoder           | n/r (min 1.8)    | n/r (min 1.8)  | n/r         | 13.0           | 16.0           |               16   |                6.47 |                            60 |                        9   |        26.7 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | n/r (min 5.2)    | n/r (min 5.2)  | n/r         | n/r (min 5.2)  | n/r (min 5.2)  |               13   |               17.03 |                            70 |                        2   |         3   |
| LSTM-Shewhart         | ML: LSTM forecaster       | n/r (min 1.6)    | n/r (min 1.6)  | n/r         | n/r (min 1.6)  | 16.1 ± 0.5     |               15.6 |                4.71 |                            67 |                        6.6 |        15.4 |
| MV-GLR (GMF)          | classical: IID            | n/r (min 1.7)    | n/r (min 1.7)  | n/r         | 12.4           | 15.4           |               15   |                4.69 |                           100 |                        8   |         1.8 |
| NUNC-Local            | classical: non-parametric | n/r (min 1.3)    | n/r (min 1.3)  | n/r         | 14.3           | 18.0           |               14   |                2.52 |                           225 |                        8   |       204.2 |
| Shewhart              | classical: IID            | n/r (min 2.6)    | n/r (min 2.6)  | n/r         | n/r (min 2.6)  | 11.7           |               10   |                3.88 |                            60 |                        0   |         0.1 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only | B_only   |   both |   p_value |     FA_A |   FA_B |
|:----------------------|:-----------------|---------:|:---------|-------:|----------:|---------:|-------:|
| LSTM-CUSUM            | CUSUM            |        0 | 5        |     10 |     0.062 | 0.64     |   0.77 |
| LSTM-CUSUM            | AR-CUSUM         |        3 | 1        |      7 |     0.625 | 0.64     |   0.42 |
| LSTM-CUSUM            | LSTM-Shewhart    |          | n/r      |        |   nan     | 0.643357 | nan    |
| AR-CUSUM              | CUSUM            |        0 | 7        |      8 |     0.016 | 0.42     |   0.77 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |        0 | 8        |      9 |     0.008 | 0.66     |   0.73 |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   |   total | FA   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|--------:|:-----|
| Shiryaev-Roberts      | 4/4     | 4/5    | 3/3           | 2/2        | 4/6        |      17 | 0.73 |
| CUSUM                 | 2/4     | 4/5    | 3/3           | 2/2        | 4/6        |      15 | 0.77 |
| GLR-CUSUM             | 2/4     | 3/5    | 3/3           | 1/2        | 3/6        |      12 | 0.8  |
| Binary-CUSUM          | 4/4     | 0/5    | 3/3           | 1/2        | 2/6        |      10 | 0.56 |
| LSTM-GLR-CUSUM        | 3/4     | 3/5    | 3/3           | 2/2        | 1/6        |      12 | 0.93 |
| LSTM-Shiryaev-Roberts | 2/4     | 2/5    | 2/3           | 2/2        | 1/6        |       9 | 0.66 |
| NP-CUSUM (adaptive)   | 2/4     | 0/5    | 1/3           | 1/2        | 2/6        |       6 | 0.8  |
| LSTM-CUSUM            | 2/4     | 3/5    | 2/3           | 2/2        | 1/6        |      10 | 0.64 |
| Kernel-CUSUM          | 4/4     | 1/5    | 3/3           | 1/2        | 1/6        |      10 | 0.84 |
| EWMA                  | 2/4     | 3/5    | 2/3           | 0/2        | 0/6        |       7 | 0.28 |
| AR-Shiryaev-Roberts   | 2/4     | 3/5    | 2/3           | 1/2        | 1/6        |       9 | 0.94 |
| AR-GLR-CUSUM          | 2/4     | 3/5    | 1/3           | 2/2        | 1/6        |       9 | 0.91 |
| AR-CUSUM              | 2/4     | 3/5    | 1/3           | 1/2        | 1/6        |       8 | 0.42 |
| NEWMA                 | 2/4     | 3/5    | 0/3           | 0/2        | 1/6        |       6 | 0.7  |
| AR-Shewhart           | 2/4     | 1/5    | 0/3           | 2/2        | 2/6        |       7 | 0.87 |
| CUSUM-Poisson         | 1/4     | 0/5    | 2/3           | 2/2        | 0/6        |       5 | 0.91 |
| BOCPD                 | 1/4     | 0/5    | 1/3           | 0/2        | 1/6        |       3 | 0.94 |
| AR-BOCPD              | 1/4     | 0/5    | 0/3           | 0/2        | 0/6        |       1 | 0.94 |
| AE (unsup.)           | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| AE + CUSUM (unsup.)   | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| AR-MV-GLR (GMF)       | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| LSTM-Shewhart         | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| MV-GLR (GMF)          | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| NUNC-Local            | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| Shewhart              | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |

## LSTM models (one per fold × seed; selected by validation NLL on training data)

|                 |    val_nll |   epochs |   n_train |   n_val |   L |   hidden |
|:----------------|-----------:|---------:|----------:|--------:|----:|---------:|
| Monday|seed0    | -0.0390615 |       27 |      3902 |     693 |  60 |       64 |
| Tuesday|seed0   |  0.14517   |       21 |      4682 |     830 |  30 |       32 |
| Wednesday|seed0 |  0.0173047 |       26 |      4783 |     847 |  30 |       32 |
| Thursday|seed0  |  0.0976957 |       17 |      4603 |     816 |  30 |       32 |
| Friday|seed0    |  0.0671666 |       15 |      5362 |     950 |  30 |       64 |
| Monday|seed1    | -0.034835  |       27 |      3902 |     693 |  60 |       64 |
| Tuesday|seed1   |  0.141833  |       15 |      4682 |     830 |  30 |       32 |
| Wednesday|seed1 |  0.0285528 |       18 |      4783 |     847 |  30 |       32 |
| Thursday|seed1  |  0.0895871 |       23 |      4603 |     816 |  30 |       32 |
| Friday|seed1    |  0.0739724 |       13 |      5362 |     950 |  30 |       64 |
| Monday|seed2    | -0.0359701 |       27 |      3902 |     693 |  60 |       64 |
| Tuesday|seed2   |  0.139397  |       15 |      4682 |     830 |  30 |       32 |
| Wednesday|seed2 |  0.0204868 |       14 |      4783 |     847 |  30 |       32 |
| Thursday|seed2  |  0.0903378 |       15 |      4603 |     816 |  30 |       32 |
| Friday|seed2    |  0.0667937 |       15 |      5362 |     950 |  30 |       64 |
| Monday|seed3    | -0.0409122 |       29 |      3902 |     693 |  60 |       64 |
| Tuesday|seed3   |  0.142964  |       14 |      4682 |     830 |  30 |       32 |
| Wednesday|seed3 |  0.0343546 |       12 |      4783 |     847 |  30 |       32 |
| Thursday|seed3  |  0.10461   |       14 |      4603 |     816 |  30 |       32 |
| Friday|seed3    |  0.0718876 |       12 |      5362 |     950 |  30 |       64 |
| Monday|seed4    | -0.0367831 |       34 |      3902 |     693 |  60 |       64 |
| Tuesday|seed4   |  0.148985  |       15 |      4682 |     830 |  30 |       32 |
| Wednesday|seed4 |  0.0232579 |       23 |      4783 |     847 |  30 |       32 |
| Thursday|seed4  |  0.101136  |       14 |      4603 |     816 |  30 |       32 |
| Friday|seed4    |  0.0696433 |       17 |      5362 |     950 |  30 |       64 |