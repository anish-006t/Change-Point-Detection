# Day-wise CV: `pcap10_adaptive_lodo`

Folds (test ← train): [('Monday', ['Tuesday', 'Wednesday', 'Thursday', 'Friday']), ('Tuesday', ['Monday', 'Wednesday', 'Thursday', 'Friday']), ('Wednesday', ['Monday', 'Tuesday', 'Thursday', 'Friday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday', 'Friday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 162.3 min

**det @ x FA/h** = episodes detected (of 27) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| Shiryaev-Roberts      | classical: IID            | 14.9             | 18.7           | [14, 23]    | 20.5           | 23.1           |               21   |                1.85 |                           140 |                       15   |         0.4 |
| CUSUM                 | classical: IID            | 13.6             | 17.6           | [13, 22]    | 20.0           | 23.5           |               20   |                1.92 |                           145 |                       15   |         0.3 |
| GLR-CUSUM             | classical: IID            | 8.0              | 15.0           | [10, 20]    | 17.1           | 22.9           |               16   |                1.85 |                           105 |                       13   |         2.5 |
| Binary-CUSUM          | classical: non-parametric | n/r (min 0.6)    | 14.5           | [10, 19]    | 16.8           | 20.5           |               18   |                3.22 |                           125 |                       12   |         0.3 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 12.2 ± 0.5       | 13.8 ± 1.0     | [8, 18]     | 17.0 ± 1.2     | 19.3 ± 0.3     |               18.2 |                2.57 |                            71 |                       13.2 |        21.7 |
| EWMA                  | classical: IID            | 11.1             | 13.7           | [9, 19]     | 17.4           | 22.3           |               19   |                2.38 |                           100 |                        9   |         0.2 |
| NP-CUSUM (adaptive)   | classical: non-parametric | 5.0              | 12.6           | [8, 16]     | 16.3           | ≥20.0          |               15   |                1.92 |                           130 |                       13   |         0.2 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 9.6              | 12.2           | [7, 17]     | 14.5           | 18.5           |               16   |                3.43 |                            50 |                       10   |         1.5 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | n/r (min 0.5)    | 12.0 ± 1.1     | [7, 17]     | 16.0 ± 1.1     | 19.1 ± 0.2     |               18   |                2.61 |                           100 |                       11.6 |        25   |
| AR-CUSUM              | classical: AR-whitened    | 10.4             | 12.0           | [7, 17]     | 15.0           | 18.4           |               15   |                2.87 |                            50 |                       10   |         0.8 |
| Kernel-CUSUM          | classical: non-parametric | n/r (min 0.8)    | 11.8           | [7, 16]     | 16.0           | 17.9           |               17   |                3.15 |                            80 |                       11   |         1.7 |
| NEWMA                 | classical: non-parametric | n/r (min 0.7)    | 11.7           | [7, 16]     | 15.6           | 18.8           |               19   |                5.35 |                            60 |                        6   |        18.9 |
| LSTM-CUSUM            | ML: LSTM forecaster       | n/r (min 0.5)    | 11.6 ± 0.9     | [7, 17]     | 16.6 ± 1.2     | 19.2 ± 0.4     |               17.8 |                2.59 |                            98 |                       11   |        16.5 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 10.0             | 10.3           | [6, 15]     | 13.2           | 17.2           |               12   |                1.57 |                            50 |                        9   |         4.9 |
| AR-Shewhart           | classical: AR-whitened    | 4.3              | 7.4            | [3, 12]     | 10.0           | 14.0           |               14   |                6.5  |                           220 |                        3   |         0.7 |
| CUSUM-Poisson         | classical: IID            | n/r (min 0.9)    | 6.0            | [2, 10]     | 11.0           | 13.5           |               12   |                3.88 |                           105 |                        1   |         0.2 |
| BOCPD                 | classical: Bayesian       | 2.7              | 5.5            | [2, 9]      | 11.8           | ≥16.0          |                3   |                0.8  |                           120 |                        7   |       242.1 |
| AR-BOCPD              | classical: AR-whitened    | n/r (min 0.9)    | 1.0            | [0, 3]      | 1.0            | 11.4           |                1   |                2.03 |                          1230 |                        7   |       177.2 |
| AE (unsup.)           | ML: autoencoder           | n/r (min 2.4)    | n/r (min 2.4)  | n/r         | n/r (min 2.4)  | 14.9           |               15   |                5.1  |                            80 |                        5   |        26.7 |
| AE + CUSUM (unsup.)   | ML: autoencoder           | n/r (min 1.8)    | n/r (min 1.8)  | n/r         | 14.4           | 19.0           |               19   |                6.47 |                            50 |                        9   |        26.7 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | n/r (min 5.2)    | n/r (min 5.2)  | n/r         | n/r (min 5.2)  | n/r (min 5.2)  |               17   |               17.03 |                            40 |                        2   |         3   |
| LSTM-Shewhart         | ML: LSTM forecaster       | n/r (min 1.6)    | n/r (min 1.6)  | n/r         | n/r (min 1.6)  | 19.2 ± 0.5     |               18.4 |                4.71 |                            85 |                        7.4 |        15.4 |
| MV-GLR (GMF)          | classical: IID            | n/r (min 1.7)    | n/r (min 1.7)  | n/r         | 15.4           | 19.4           |               19   |                4.69 |                            80 |                        9   |         1.8 |
| NUNC-Local            | classical: non-parametric | n/r (min 1.3)    | n/r (min 1.3)  | n/r         | 16.8           | 23.1           |               17   |                2.52 |                           210 |                        9   |       204.2 |
| Shewhart              | classical: IID            | n/r (min 2.6)    | n/r (min 2.6)  | n/r         | n/r (min 2.6)  | 12.7           |               11   |                3.88 |                            60 |                        0   |         0.1 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only | B_only   |   both |   p_value |     FA_A |   FA_B |
|:----------------------|:-----------------|---------:|:---------|-------:|----------:|---------:|-------:|
| LSTM-CUSUM            | CUSUM            |        0 | 7        |     10 |     0.016 | 0.64     |   0.77 |
| LSTM-CUSUM            | AR-CUSUM         |        3 | 3        |      7 |     1     | 0.64     |   0.42 |
| LSTM-CUSUM            | LSTM-Shewhart    |          | n/r      |        |   nan     | 0.643357 | nan    |
| AR-CUSUM              | CUSUM            |        1 | 8        |      9 |     0.039 | 0.42     |   0.77 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |        0 | 10       |      9 |     0.002 | 0.66     |   0.73 |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   | fragments (7)   |   total | FA   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|:----------------|--------:|:-----|
| Shiryaev-Roberts      | 4/4     | 5/7    | 3/4           | 3/4        | 4/8        | 2/7             |      19 | 0.73 |
| CUSUM                 | 2/4     | 5/7    | 3/4           | 3/4        | 4/8        | 2/7             |      17 | 0.77 |
| GLR-CUSUM             | 2/4     | 3/7    | 3/4           | 2/4        | 3/8        | 1/7             |      13 | 0.8  |
| Binary-CUSUM          | 4/4     | 0/7    | 3/4           | 2/4        | 2/8        | 1/7             |      11 | 0.56 |
| LSTM-GLR-CUSUM        | 3/4     | 4/7    | 3/4           | 2/4        | 1/8        | 1/7             |      13 | 0.93 |
| EWMA                  | 2/4     | 4/7    | 2/4           | 1/4        | 0/8        | 2/7             |       9 | 0.28 |
| NP-CUSUM (adaptive)   | 2/4     | 0/7    | 1/4           | 1/4        | 2/8        | 0/7             |       6 | 0.8  |
| AR-Shiryaev-Roberts   | 2/4     | 5/7    | 2/4           | 1/4        | 2/8        | 3/7             |      12 | 0.94 |
| LSTM-Shiryaev-Roberts | 2/4     | 2/7    | 2/4           | 2/4        | 1/8        | 0/7             |       9 | 0.66 |
| AR-CUSUM              | 2/4     | 4/7    | 1/4           | 1/4        | 2/8        | 2/7             |      10 | 0.42 |
| Kernel-CUSUM          | 4/4     | 1/7    | 3/4           | 2/4        | 1/8        | 1/7             |      11 | 0.84 |
| NEWMA                 | 2/4     | 4/7    | 0/4           | 1/4        | 2/8        | 3/7             |       9 | 0.7  |
| LSTM-CUSUM            | 2/4     | 3/7    | 2/4           | 2/4        | 1/8        | 0/7             |      10 | 0.64 |
| AR-GLR-CUSUM          | 2/4     | 4/7    | 1/4           | 2/4        | 1/8        | 1/7             |      10 | 0.91 |
| AR-Shewhart           | 2/4     | 1/7    | 0/4           | 2/4        | 2/8        | 0/7             |       7 | 0.87 |
| CUSUM-Poisson         | 1/4     | 0/7    | 2/4           | 2/4        | 0/8        | 0/7             |       5 | 0.91 |
| BOCPD                 | 1/4     | 1/7    | 1/4           | 1/4        | 1/8        | 2/7             |       5 | 0.94 |
| AR-BOCPD              | 1/4     | 0/7    | 0/4           | 0/4        | 0/8        | 0/7             |       1 | 0.94 |
| AE (unsup.)           | n/r     | n/r    | n/r           | n/r        | n/r        | nan             |     nan | n/r  |
| AE + CUSUM (unsup.)   | n/r     | n/r    | n/r           | n/r        | n/r        | nan             |     nan | n/r  |
| AR-MV-GLR (GMF)       | n/r     | n/r    | n/r           | n/r        | n/r        | nan             |     nan | n/r  |
| LSTM-Shewhart         | n/r     | n/r    | n/r           | n/r        | n/r        | nan             |     nan | n/r  |
| MV-GLR (GMF)          | n/r     | n/r    | n/r           | n/r        | n/r        | nan             |     nan | n/r  |
| NUNC-Local            | n/r     | n/r    | n/r           | n/r        | n/r        | nan             |     nan | n/r  |
| Shewhart              | n/r     | n/r    | n/r           | n/r        | n/r        | nan             |     nan | n/r  |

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