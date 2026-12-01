# Day-wise CV: `pcap10_static_forward`

Folds (test ← train): [('Tuesday', ['Monday']), ('Wednesday', ['Monday', 'Tuesday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 199.6 min

**det @ x FA/h** = episodes detected (of 20) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| LSTM-Shewhart         | ML: LSTM forecaster       | 15.3 ± 0.7       | 16.1 ± 0.5     | [12, 19]    | ≥17.0 ± 0.6    | ≥17.0 ± 0.6    |               13.8 |                0.32 |                           123 |                       15.6 |        62.4 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | 11.5 ± 1.1       | 14.8 ± 0.3     | [11, 18]    | ≥15.8 ± 0.7    | ≥15.8 ± 0.7    |               11.6 |                0.46 |                           179 |                       12.4 |        54.9 |
| LSTM-CUSUM            | ML: LSTM forecaster       | 10.8 ± 1.1       | 14.7 ± 0.3     | [11, 18]    | ≥15.0 ± 0.0    | ≥15.0 ± 0.0    |               11.6 |                0.48 |                           180 |                       12.4 |        42.5 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 10.7 ± 1.2       | 13.9 ± 0.2     | [10, 18]    | ≥15.0 ± 0.6    | ≥15.0 ± 0.6    |               10.2 |                0.48 |                           165 |                       12.4 |        59.7 |
| AR-CUSUM              | classical: AR-whitened    | 10.0             | 12.1           | [8, 16]     | ≥13.0          | ≥13.0          |               11   |                0.34 |                           100 |                       11   |         0.5 |
| AE + CUSUM (unsup.)   | ML: autoencoder           | 10.6             | 12.1           | [8, 16]     | 13.5           | ≥14.0          |               10   |                0.44 |                           280 |                       12   |        74.9 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 12.0             | 12.0           | [8, 16]     | 12.9           | ≥13.0          |               10   |                0.44 |                           245 |                       12   |         6   |
| Binary-CUSUM          | classical: non-parametric | 10.1             | 12.0           | [8, 16]     | ≥15.0          | ≥15.0          |                7   |                0.29 |                           570 |                       11   |         0.2 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 9.5              | 11.7           | [7, 16]     | ≥13.0          | ≥13.0          |               10   |                0.39 |                           200 |                       12   |         0.9 |
| Kernel-CUSUM          | classical: non-parametric | 8.1              | 11.5           | [7, 15]     | 13.0           | ≥13.0          |                8   |                0.49 |                           525 |                       10   |         1.5 |
| GLR-CUSUM             | classical: IID            | 7.2              | 11.3           | [7, 15]     | ≥13.0          | ≥13.0          |                5   |                0.39 |                           170 |                        8   |         6   |
| Shewhart              | classical: IID            | 9.6              | 11.0           | [7, 15]     | ≥14.0          | ≥14.0          |               10   |                0.59 |                            60 |                        7   |         0.2 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | 9.0              | 10.4           | [6, 14]     | 12.0           | ≥12.0          |                9   |                0.49 |                           330 |                        7   |         2.5 |
| CUSUM                 | classical: IID            | 10.0             | 10.4           | [6, 15]     | ≥11.0          | ≥11.0          |               10   |                0.24 |                           375 |                       12   |         0.2 |
| Shiryaev-Roberts      | classical: IID            | 10.0             | 10.3           | [6, 15]     | ≥11.0          | ≥11.0          |               10   |                0.34 |                           365 |                       13   |         0.4 |
| NP-CUSUM (adaptive)   | classical: non-parametric | 5.8              | 9.9            | [6, 13]     | ≥16.7          | ≥16.7          |               11   |                1.07 |                           330 |                       13   |         0.1 |
| AR-BOCPD              | classical: AR-whitened    | 8.1              | 9.5            | [6, 14]     | 11.0           | 13.7           |               11   |                1.37 |                           100 |                        8   |       189   |
| MV-GLR (GMF)          | classical: IID            | 9.0              | 9.0            | [5, 13]     | 11.9           | ≥13.0          |                9   |                0.44 |                           140 |                        9   |         2.1 |
| BOCPD                 | classical: Bayesian       | 3.9              | 9.0            | [5, 13]     | 9.0            | ≥9.0           |                9   |                0.98 |                           150 |                        3   |       189.8 |
| NUNC-Local            | classical: non-parametric | 7.3              | 8.5            | [5, 13]     | 13.0           | ≥19.5          |                8   |                0.93 |                           380 |                        7   |       215.8 |
| AE (unsup.)           | ML: autoencoder           | 7.8              | 8.0            | [4, 12]     | 9.4            | ≥10.0          |                8   |                0.54 |                           265 |                        8   |        75.1 |
| EWMA                  | classical: IID            | 6.3              | 7.8            | [4, 12]     | ≥11.0          | ≥11.0          |                5   |                0.44 |                           160 |                       10   |         0.1 |
| NEWMA                 | classical: non-parametric | 4.0              | 6.0            | [2, 10]     | ≥10.0          | ≥10.0          |                5   |                0.78 |                            80 |                        3   |        28.5 |
| AR-Shewhart           | classical: AR-whitened    | n/r (min 1.0)    | 5.0            | [2, 9]      | 14.8           | 16.6           |               15   |                3.07 |                            80 |                       10   |         0.5 |
| CUSUM-Poisson         | classical: IID            | 4.0              | 4.9            | [2, 9]      | ≥6.0           | ≥6.0           |                3   |                0.2  |                           170 |                        4   |         0.2 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only |   B_only |   both |   p_value |   FA_A |   FA_B |
|:----------------------|:-----------------|---------:|---------:|-------:|----------:|-------:|-------:|
| LSTM-CUSUM            | CUSUM            |        5 |        0 |     10 |     0.062 |   0.92 |   0.83 |
| LSTM-CUSUM            | AR-CUSUM         |        4 |        0 |     11 |     0.125 |   0.92 |   0.83 |
| LSTM-CUSUM            | LSTM-Shewhart    |        0 |        1 |     15 |     1     |   0.92 |   0.65 |
| AR-CUSUM              | CUSUM            |        2 |        1 |      9 |     1     |   0.83 |   0.83 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |        5 |        0 |     10 |     0.062 |   0.89 |   0.88 |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   |   total |   FA |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|--------:|-----:|
| LSTM-Shewhart         | 4/4     | 3/5    | 3/3           | 2/2        | 4/6        |      16 | 0.65 |
| LSTM-Shiryaev-Roberts | 4/4     | 3/5    | 2/3           | 2/2        | 4/6        |      15 | 0.89 |
| LSTM-CUSUM            | 4/4     | 3/5    | 2/3           | 2/2        | 4/6        |      15 | 0.92 |
| LSTM-GLR-CUSUM        | 4/4     | 3/5    | 2/3           | 2/2        | 3/6        |      14 | 0.82 |
| AR-CUSUM              | 4/4     | 3/5    | 2/3           | 1/2        | 1/6        |      11 | 0.83 |
| AE + CUSUM (unsup.)   | 4/4     | 3/5    | 1/3           | 1/2        | 3/6        |      12 | 0.98 |
| AR-GLR-CUSUM          | 3/4     | 3/5    | 2/3           | 2/2        | 2/6        |      12 | 0.83 |
| Binary-CUSUM          | 4/4     | 1/5    | 2/3           | 2/2        | 3/6        |      12 | 0.68 |
| AR-Shiryaev-Roberts   | 4/4     | 3/5    | 2/3           | 1/2        | 1/6        |      11 | 0.73 |
| Kernel-CUSUM          | 4/4     | 2/5    | 2/3           | 1/2        | 2/6        |      11 | 0.93 |
| GLR-CUSUM             | 3/4     | 3/5    | 2/3           | 1/2        | 2/6        |      11 | 0.93 |
| Shewhart              | 2/4     | 3/5    | 2/3           | 2/2        | 2/6        |      11 | 0.63 |
| AR-MV-GLR (GMF)       | 3/4     | 3/5    | 1/3           | 0/2        | 3/6        |      10 | 0.98 |
| CUSUM                 | 3/4     | 2/5    | 2/3           | 1/2        | 2/6        |      10 | 0.83 |
| Shiryaev-Roberts      | 3/4     | 2/5    | 2/3           | 1/2        | 2/6        |      10 | 0.88 |
| NP-CUSUM (adaptive)   | 1/4     | 1/5    | 2/3           | 1/2        | 2/6        |       7 | 0.73 |
| AR-BOCPD              | 4/4     | 1/5    | 2/3           | 0/2        | 1/6        |       8 | 0.49 |
| MV-GLR (GMF)          | 2/4     | 3/5    | 2/3           | 0/2        | 2/6        |       9 | 0.78 |
| BOCPD                 | 4/4     | 1/5    | 1/3           | 0/2        | 3/6        |       9 | 0.98 |
| NUNC-Local            | 3/4     | 0/5    | 2/3           | 0/2        | 3/6        |       8 | 0.93 |
| AE (unsup.)           | 2/4     | 3/5    | 0/3           | 0/2        | 3/6        |       8 | 0.78 |
| EWMA                  | 2/4     | 3/5    | 2/3           | 0/2        | 0/6        |       7 | 0.68 |
| NEWMA                 | 1/4     | 3/5    | 2/3           | 0/2        | 0/6        |       6 | 0.93 |
| AR-Shewhart           | 1/4     | 1/5    | 2/3           | 0/2        | 1/6        |       5 | 0.98 |
| CUSUM-Poisson         | 2/4     | 0/5    | 2/3           | 0/2        | 0/6        |       4 | 0.78 |

## LSTM models (one per fold × seed; selected by validation NLL on training data)

|                 |   val_nll |   epochs |   n_train |   n_val |   L |   hidden |
|:----------------|----------:|---------:|----------:|--------:|----:|---------:|
| Tuesday|seed0   |  0.299529 |       30 |      1931 |     341 |  30 |       32 |
| Wednesday|seed0 |  0.142278 |       19 |      3082 |     545 |  60 |       64 |
| Thursday|seed0  |  0.160677 |       15 |      4132 |     732 |  60 |       64 |
| Friday|seed0    |  0.129696 |       18 |      5362 |     950 |  60 |       64 |
| Tuesday|seed1   |  0.300298 |       30 |      1931 |     341 |  30 |       32 |
| Wednesday|seed1 |  0.145442 |       19 |      3082 |     545 |  60 |       64 |
| Thursday|seed1  |  0.164241 |       22 |      4132 |     732 |  60 |       64 |
| Friday|seed1    |  0.132035 |       14 |      5362 |     950 |  60 |       64 |
| Tuesday|seed2   |  0.311318 |       17 |      1931 |     341 |  30 |       32 |
| Wednesday|seed2 |  0.142633 |       24 |      3082 |     545 |  60 |       64 |
| Thursday|seed2  |  0.164416 |       15 |      4132 |     732 |  60 |       64 |
| Friday|seed2    |  0.138201 |       15 |      5362 |     950 |  60 |       64 |
| Tuesday|seed3   |  0.305171 |       27 |      1931 |     341 |  30 |       32 |
| Wednesday|seed3 |  0.140519 |       23 |      3082 |     545 |  60 |       64 |
| Thursday|seed3  |  0.159005 |       16 |      4132 |     732 |  60 |       64 |
| Friday|seed3    |  0.131373 |       14 |      5362 |     950 |  60 |       64 |
| Tuesday|seed4   |  0.309621 |       25 |      1931 |     341 |  30 |       32 |
| Wednesday|seed4 |  0.139719 |       21 |      3082 |     545 |  60 |       64 |
| Thursday|seed4  |  0.162422 |       19 |      4132 |     732 |  60 |       64 |
| Friday|seed4    |  0.134203 |       17 |      5362 |     950 |  60 |       64 |