# Day-wise CV: `pcap10_static_forward`

Folds (test ← train): [('Tuesday', ['Monday']), ('Wednesday', ['Monday', 'Tuesday']), ('Thursday', ['Monday', 'Tuesday', 'Wednesday']), ('Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday'])]  
Calibration: 0.2 of each training day (rotating chunk), embargo 10 min · split checks: **passed** · causality checks: **all passed** · run time 199.6 min

**det @ x FA/h** = episodes detected (of 27) at a *measured* false-alarm rate of x per benign test hour, read off each method's train-calibrated curve (thresholds from training days only). **train-cal@1** = calibrated for 1 FA/h on training days, applied blind to the test day. **oracle** = best single threshold on the pooled test days (reference only). **n/r** = not reachable: even the strictest train-calibrated threshold gave a higher measured FA/h (min shown); **≥** = beyond the loosest measured point, value is a lower bound.

| method                | family                    | det @ 0.5 FA/h   | det @ 1 FA/h   | 95% CI @1   | det @ 2 FA/h   | det @ 5 FA/h   |   train-cal@1: det |   train-cal@1: FA/h |   train-cal@1: median delay s |   oracle 1-threshold det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------------|:---------------|:------------|:---------------|:---------------|-------------------:|--------------------:|------------------------------:|---------------------------:|------------:|
| LSTM-Shewhart         | ML: LSTM forecaster       | 17.3 ± 0.7       | 18.3 ± 0.8     | [13, 23]    | ≥19.6 ± 1.2    | ≥19.6 ± 1.2    |               15.8 |                0.32 |                           127 |                       17.6 |        62.4 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | 13.2 ± 1.3       | 17.6 ± 0.5     | [13, 23]    | ≥18.8 ± 0.7    | ≥18.8 ± 0.7    |               13.8 |                0.46 |                           175 |                       14   |        54.9 |
| LSTM-CUSUM            | ML: LSTM forecaster       | 12.3 ± 1.4       | 17.5 ± 0.6     | [13, 23]    | ≥18.0 ± 0.0    | ≥18.0 ± 0.0    |               13.8 |                0.48 |                           179 |                       13.6 |        42.5 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 13.7 ± 1.2       | 16.9 ± 0.2     | [12, 22]    | ≥18.0 ± 0.6    | ≥18.0 ± 0.6    |               13.2 |                0.48 |                           148 |                       15.4 |        59.7 |
| AE + CUSUM (unsup.)   | ML: autoencoder           | 14.2             | 16.1           | [11, 21]    | 18.0           | ≥19.0          |               13   |                0.44 |                           230 |                       13   |        74.9 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 15.0             | 16.0           | [11, 21]    | 16.9           | ≥17.0          |               13   |                0.44 |                           120 |                       13   |         6   |
| AR-CUSUM              | classical: AR-whitened    | 11.5             | 15.2           | [10, 20]    | ≥17.0          | ≥17.0          |               12   |                0.34 |                           140 |                       12   |         0.5 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 11.5             | 14.5           | [9, 19]     | ≥17.0          | ≥17.0          |               12   |                0.39 |                           220 |                       14   |         0.9 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | 11.1             | 13.5           | [9, 18]     | 16.0           | ≥16.0          |               11   |                0.49 |                           300 |                        8   |         2.5 |
| Kernel-CUSUM          | classical: non-parametric | 9.1              | 13.5           | [9, 18]     | 15.0           | ≥15.0          |                9   |                0.49 |                           490 |                       11   |         1.5 |
| Binary-CUSUM          | classical: non-parametric | 11.1             | 13.0           | [8, 18]     | ≥17.0          | ≥17.0          |                8   |                0.29 |                           445 |                       12   |         0.2 |
| Shewhart              | classical: IID            | 10.6             | 13.0           | [8, 18]     | ≥16.0          | ≥16.0          |               11   |                0.59 |                            60 |                        7   |         0.2 |
| GLR-CUSUM             | classical: IID            | 8.2              | 12.6           | [8, 17]     | ≥16.0          | ≥16.0          |                6   |                0.39 |                           150 |                        9   |         6   |
| Shiryaev-Roberts      | classical: IID            | 10.5             | 12.3           | [8, 17]     | ≥13.0          | ≥13.0          |               11   |                0.34 |                           330 |                       14   |         0.4 |
| CUSUM                 | classical: IID            | 10.1             | 11.7           | [7, 17]     | ≥13.0          | ≥13.0          |               11   |                0.24 |                           340 |                       13   |         0.2 |
| MV-GLR (GMF)          | classical: IID            | 11.7             | 11.7           | [7, 16]     | 15.9           | ≥17.0          |               12   |                0.44 |                           120 |                       10   |         2.1 |
| BOCPD                 | classical: Bayesian       | 4.8              | 11.6           | [7, 17]     | 11.6           | ≥11.6          |               12   |                0.98 |                           135 |                        4   |       189.8 |
| AR-BOCPD              | classical: AR-whitened    | 10.1             | 11.5           | [7, 17]     | 14.5           | 18.7           |               14   |                1.37 |                            95 |                       10   |       189   |
| NP-CUSUM (adaptive)   | classical: non-parametric | 6.4              | 11.5           | [7, 16]     | ≥17.7          | ≥17.7          |               13   |                1.07 |                           280 |                       13   |         0.1 |
| AE (unsup.)           | ML: autoencoder           | 10.8             | 11.0           | [6, 16]     | 12.4           | ≥13.0          |               11   |                0.54 |                           200 |                        9   |        75.1 |
| EWMA                  | classical: IID            | 7.3              | 10.3           | [6, 15]     | ≥15.0          | ≥15.0          |                6   |                0.44 |                           150 |                       11   |         0.1 |
| NUNC-Local            | classical: non-parametric | 8.3              | 9.5            | [5, 14]     | 14.6           | ≥23.5          |                9   |                0.93 |                           320 |                        8   |       215.8 |
| NEWMA                 | classical: non-parametric | 5.0              | 8.5            | [4, 13]     | ≥13.0          | ≥13.0          |                6   |                0.78 |                            80 |                        4   |        28.5 |
| CUSUM-Poisson         | classical: IID            | 6.0              | 6.9            | [3, 11]     | ≥8.0           | ≥8.0           |                4   |                0.2  |                           155 |                        6   |         0.2 |
| AR-Shewhart           | classical: AR-whitened    | n/r (min 1.0)    | 5.5            | [2, 10]     | 18.5           | 20.6           |               19   |                3.07 |                            80 |                       12   |         0.5 |

## Pre-specified paired tests (exact McNemar, per episode, each method at its loosest train-cal target with measured FA/h ≤ 1; FA_A/FA_B = realised FA/h)

| A                     | B                |   A_only |   B_only |   both |   p_value |   FA_A |   FA_B |
|:----------------------|:-----------------|---------:|---------:|-------:|----------:|-------:|-------:|
| LSTM-CUSUM            | CUSUM            |        7 |        0 |     11 |     0.016 |   0.92 |   0.83 |
| LSTM-CUSUM            | AR-CUSUM         |        5 |        0 |     13 |     0.062 |   0.92 |   0.83 |
| LSTM-CUSUM            | LSTM-Shewhart    |        1 |        1 |     17 |     1     |   0.92 |   0.65 |
| AR-CUSUM              | CUSUM            |        3 |        1 |     10 |     0.625 |   0.83 |   0.83 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |        7 |        1 |     11 |     0.07  |   0.89 |   0.88 |

## Detected per attack group (matched: loosest train-cal target with measured FA/h ≤ 1)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   | fragments (7)   |   total |   FA |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|:----------------|--------:|-----:|
| LSTM-Shewhart         | 4/4     | 4/7    | 3/4           | 2/4        | 5/8        | 2/7             |      18 | 0.65 |
| LSTM-Shiryaev-Roberts | 4/4     | 4/7    | 2/4           | 3/4        | 5/8        | 3/7             |      18 | 0.89 |
| LSTM-CUSUM            | 4/4     | 4/7    | 2/4           | 3/4        | 5/8        | 3/7             |      18 | 0.92 |
| LSTM-GLR-CUSUM        | 4/4     | 4/7    | 2/4           | 3/4        | 4/8        | 3/7             |      17 | 0.82 |
| AE + CUSUM (unsup.)   | 4/4     | 5/7    | 1/4           | 2/4        | 4/8        | 4/7             |      16 | 0.98 |
| AR-GLR-CUSUM          | 3/4     | 5/7    | 2/4           | 3/4        | 3/8        | 4/7             |      16 | 0.83 |
| AR-CUSUM              | 4/4     | 4/7    | 2/4           | 2/4        | 1/8        | 2/7             |      13 | 0.83 |
| AR-Shiryaev-Roberts   | 4/4     | 4/7    | 2/4           | 2/4        | 1/8        | 2/7             |      13 | 0.73 |
| AR-MV-GLR (GMF)       | 3/4     | 5/7    | 1/4           | 1/4        | 3/8        | 3/7             |      13 | 0.98 |
| Kernel-CUSUM          | 4/4     | 3/7    | 2/4           | 2/4        | 2/8        | 2/7             |      13 | 0.93 |
| Binary-CUSUM          | 4/4     | 1/7    | 2/4           | 3/4        | 3/8        | 1/7             |      13 | 0.68 |
| Shewhart              | 2/4     | 4/7    | 2/4           | 2/4        | 3/8        | 2/7             |      13 | 0.63 |
| GLR-CUSUM             | 3/4     | 3/7    | 2/4           | 2/4        | 2/8        | 1/7             |      12 | 0.93 |
| Shiryaev-Roberts      | 3/4     | 3/7    | 2/4           | 2/4        | 2/8        | 2/7             |      12 | 0.88 |
| CUSUM                 | 3/4     | 2/7    | 2/4           | 2/4        | 2/8        | 1/7             |      11 | 0.83 |
| MV-GLR (GMF)          | 2/4     | 5/7    | 2/4           | 1/4        | 2/8        | 3/7             |      12 | 0.78 |
| BOCPD                 | 4/4     | 3/7    | 1/4           | 1/4        | 3/8        | 3/7             |      12 | 0.98 |
| AR-BOCPD              | 4/4     | 2/7    | 2/4           | 1/4        | 1/8        | 2/7             |      10 | 0.49 |
| NP-CUSUM (adaptive)   | 1/4     | 1/7    | 2/4           | 1/4        | 2/8        | 0/7             |       7 | 0.73 |
| AE (unsup.)           | 2/4     | 4/7    | 0/4           | 1/4        | 4/8        | 3/7             |      11 | 0.78 |
| EWMA                  | 2/4     | 3/7    | 2/4           | 1/4        | 0/8        | 1/7             |       8 | 0.68 |
| NUNC-Local            | 3/4     | 0/7    | 2/4           | 1/4        | 3/8        | 1/7             |       9 | 0.93 |
| NEWMA                 | 1/4     | 3/7    | 2/4           | 1/4        | 1/8        | 2/7             |       8 | 0.93 |
| CUSUM-Poisson         | 2/4     | 0/7    | 2/4           | 1/4        | 1/8        | 2/7             |       6 | 0.78 |
| AR-Shewhart           | 1/4     | 1/7    | 2/4           | 0/4        | 1/8        | 0/7             |       5 | 0.98 |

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