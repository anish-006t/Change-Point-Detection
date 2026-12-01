# Day-wise CV: `pcap10_adaptive_forward`

Folds (test ← train): [('Tuesday', ['Monday']), ('Wednesday', ['Monday', 'Tuesday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 209.7 min

**det @ x FA/h** = episodes detected (of 20) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| AR-BOCPD              | classical: AR-whitened    | 6.4              | ≥7.0           | [3, 11]     | ≥7.0           | ≥7.0           |                1   |                0    |                          1230 |                        9   |       190.4 |
| BOCPD                 | classical: Bayesian       | n/r (min 0.8)    | 5.5            | [2, 9]      | ≥12.0          | ≥12.0          |                4   |                0.83 |                           135 |                        2   |       187   |
| AE (unsup.)           | ML: autoencoder           | n/r (min 23.4)   | n/r (min 23.4) | n/r         | n/r (min 23.4) | n/r (min 23.4) |               13   |               27.17 |                            40 |                       11   |        75   |
| AE + CUSUM (unsup.)   | ML: autoencoder           | n/r (min 24.9)   | n/r (min 24.9) | n/r         | n/r (min 24.9) | n/r (min 24.9) |               15   |               29.07 |                            40 |                       13   |        49.4 |
| AR-CUSUM              | classical: AR-whitened    | n/r (min 5.8)    | n/r (min 5.8)  | n/r         | n/r (min 5.8)  | n/r (min 5.8)  |               15   |               12.83 |                            50 |                       10   |         0.5 |
| AR-GLR-CUSUM          | classical: AR-whitened    | n/r (min 10.5)   | n/r (min 10.5) | n/r         | n/r (min 10.5) | n/r (min 10.5) |               14   |               12.49 |                            55 |                       10   |         3.6 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | n/r (min 31.7)   | n/r (min 31.7) | n/r         | n/r (min 31.7) | n/r (min 31.7) |               15   |               47.75 |                            40 |                        4   |         2.5 |
| AR-Shewhart           | classical: AR-whitened    | n/r (min 15.9)   | n/r (min 15.9) | n/r         | n/r (min 15.9) | n/r (min 15.9) |               14   |               20    |                           260 |                        5   |         0.5 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | n/r (min 3.9)    | n/r (min 3.9)  | n/r         | n/r (min 3.9)  | 10.8           |               14   |                8.83 |                            50 |                       10   |         0.8 |
| Binary-CUSUM          | classical: non-parametric | n/r (min 4.4)    | n/r (min 4.4)  | n/r         | n/r (min 4.4)  | 15.0           |               17   |               11.22 |                            60 |                       10   |         0.2 |
| CUSUM                 | classical: IID            | n/r (min 2.9)    | n/r (min 2.9)  | n/r         | n/r (min 2.9)  | 17.0           |               17   |                6.83 |                            40 |                       17   |         0.2 |
| CUSUM-Poisson         | classical: IID            | n/r (min 4.2)    | n/r (min 4.2)  | n/r         | n/r (min 4.2)  | 11.0           |               12   |                6.78 |                           105 |                       12   |         0.2 |
| EWMA                  | classical: IID            | n/r (min 4.2)    | n/r (min 4.2)  | n/r         | n/r (min 4.2)  | 15.0           |               15   |                8.97 |                            30 |                        7   |         0.1 |
| GLR-CUSUM             | classical: IID            | n/r (min 4.4)    | n/r (min 4.4)  | n/r         | n/r (min 4.4)  | 15.9           |               16   |                9.02 |                            70 |                       12   |         2.4 |
| Kernel-CUSUM          | classical: non-parametric | n/r (min 8.1)    | n/r (min 8.1)  | n/r         | n/r (min 8.1)  | n/r (min 8.1)  |               15   |               13.75 |                            80 |                        7   |         1.6 |
| LSTM-CUSUM            | ML: LSTM forecaster       | n/r (min 0.8)    | n/r (min 0.8)  | n/r         | 15.2 ± 0.3     | 16.0 ± 0.0     |               16   |                5.21 |                            52 |                       13.2 |        26.2 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | n/r (min 0.8)    | n/r (min 0.8)  | n/r         | 14.4 ± 1.2     | 15.5 ± 0.5     |               16.2 |                6.65 |                            35 |                       13.2 |        29   |
| LSTM-Shewhart         | ML: LSTM forecaster       | n/r (min 3.0)    | n/r (min 3.0)  | n/r         | n/r (min 3.0)  | n/r (min 3.0)  |               16.4 |               10.94 |                            66 |                       11.6 |        31.5 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | n/r (min 0.7)    | n/r (min 0.7)  | n/r         | 15.4 ± 0.3     | 15.8 ± 0.4     |               16   |                4.69 |                            58 |                       13.4 |        24.6 |
| MV-GLR (GMF)          | classical: IID            | n/r (min 14.7)   | n/r (min 14.7) | n/r         | n/r (min 14.7) | n/r (min 14.7) |               15   |               26.05 |                            40 |                        5   |         2   |
| NEWMA                 | classical: non-parametric | n/r (min 12.2)   | n/r (min 12.2) | n/r         | n/r (min 12.2) | n/r (min 12.2) |               15   |               17.95 |                            50 |                        7   |        25.2 |
| NP-CUSUM (adaptive)   | classical: non-parametric | n/r (min 1.8)    | n/r (min 1.8)  | n/r         | 8.0            | 16.7           |               15   |                4.58 |                           130 |                        9   |         0.1 |
| NUNC-Local            | classical: non-parametric | n/r (min 2.0)    | n/r (min 2.0)  | n/r         | 12.0           | 14.7           |               14   |                4.93 |                           215 |                        8   |       192   |
| Shewhart              | classical: IID            | n/r (min 8.9)    | n/r (min 8.9)  | n/r         | n/r (min 8.9)  | n/r (min 8.9)  |               14   |               12.63 |                            60 |                        5   |         0   |
| Shiryaev-Roberts      | classical: IID            | n/r (min 3.0)    | n/r (min 3.0)  | n/r         | n/r (min 3.0)  | 17.0           |               18   |                6.39 |                            70 |                       15   |         0.3 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                | A_only   | B_only   | both   |   p_value | FA_A   | FA_B   |
|:----------------------|:-----------------|:---------|:---------|:-------|----------:|:-------|:-------|
| LSTM-CUSUM            | CUSUM            | n/r      | n/r      |        |       nan |        |        |
| LSTM-CUSUM            | AR-CUSUM         | n/r      | n/r      |        |       nan |        |        |
| LSTM-CUSUM            | LSTM-Shewhart    | n/r      | n/r      |        |       nan |        |        |
| AR-CUSUM              | CUSUM            | n/r      | n/r      |        |       nan |        |        |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts | n/r      | n/r      |        |       nan |        |        |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   |   total | FA   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|--------:|:-----|
| AR-BOCPD              | 3/4     | 2/5    | 1/3           | 0/2        | 1/6        |       7 | 0.73 |
| BOCPD                 | 3/4     | 0/5    | 0/3           | 0/2        | 1/6        |       4 | 0.83 |
| AE (unsup.)           | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| AE + CUSUM (unsup.)   | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| AR-CUSUM              | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| AR-GLR-CUSUM          | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| AR-MV-GLR (GMF)       | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| AR-Shewhart           | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| AR-Shiryaev-Roberts   | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| Binary-CUSUM          | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| CUSUM                 | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| CUSUM-Poisson         | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| EWMA                  | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| GLR-CUSUM             | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| Kernel-CUSUM          | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| LSTM-CUSUM            | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| LSTM-GLR-CUSUM        | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| LSTM-Shewhart         | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| LSTM-Shiryaev-Roberts | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| MV-GLR (GMF)          | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| NEWMA                 | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| NP-CUSUM (adaptive)   | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| NUNC-Local            | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| Shewhart              | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |
| Shiryaev-Roberts      | n/r     | n/r    | n/r           | n/r        | n/r        |     nan | n/r  |

## LSTM models (one per fold × seed; selected by validation NLL on training data)

|                 |   val_nll |   epochs |   n_train |   n_val |   L |   hidden |
|:----------------|----------:|---------:|----------:|--------:|----:|---------:|
| Tuesday|seed0   | 0.306599  |       11 |      1931 |     341 |  60 |       64 |
| Wednesday|seed0 | 0.0797231 |       20 |      3082 |     545 |  30 |       32 |
| Thursday|seed0  | 0.111622  |       21 |      4132 |     732 |  30 |       32 |
| Friday|seed0    | 0.0671666 |       15 |      5362 |     950 |  30 |       64 |
| Tuesday|seed1   | 0.335521  |        9 |      1931 |     341 |  60 |       64 |
| Wednesday|seed1 | 0.0995835 |       12 |      3082 |     545 |  30 |       32 |
| Thursday|seed1  | 0.107539  |       30 |      4132 |     732 |  30 |       32 |
| Friday|seed1    | 0.0739724 |       13 |      5362 |     950 |  30 |       64 |
| Tuesday|seed2   | 0.293911  |       11 |      1931 |     341 |  60 |       64 |
| Wednesday|seed2 | 0.074316  |       20 |      3082 |     545 |  30 |       32 |
| Thursday|seed2  | 0.116262  |       18 |      4132 |     732 |  30 |       32 |
| Friday|seed2    | 0.0667937 |       15 |      5362 |     950 |  30 |       64 |
| Tuesday|seed3   | 0.335736  |        9 |      1931 |     341 |  60 |       64 |
| Wednesday|seed3 | 0.0729531 |       13 |      3082 |     545 |  30 |       32 |
| Thursday|seed3  | 0.117443  |       15 |      4132 |     732 |  30 |       32 |
| Friday|seed3    | 0.0718876 |       12 |      5362 |     950 |  30 |       64 |
| Tuesday|seed4   | 0.286075  |       10 |      1931 |     341 |  60 |       64 |
| Wednesday|seed4 | 0.0519328 |       17 |      3082 |     545 |  30 |       32 |
| Thursday|seed4  | 0.113313  |       13 |      4132 |     732 |  30 |       32 |
| Friday|seed4    | 0.0696433 |       17 |      5362 |     950 |  30 |       64 |