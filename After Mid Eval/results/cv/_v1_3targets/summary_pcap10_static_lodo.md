# Day-wise CV results: `pcap10_static_lodo`

Folds: [['Monday', ['Tuesday', 'Wednesday', 'Thursday', 'Friday']], ['Tuesday', ['Monday', 'Wednesday', 'Thursday', 'Friday']], ['Wednesday', ['Monday', 'Tuesday', 'Thursday', 'Friday']], ['Thursday', ['Monday', 'Tuesday', 'Wednesday', 'Friday']], ['Friday', ['Monday', 'Tuesday', 'Wednesday', 'Thursday']]]  ·  calibration chunk 0.2 of each training day, embargo 10 min  ·  split checks: passed  ·  run time 47.4 min

**det@x** = episodes detected (of 20) with the threshold set on TRAINING data for x FA/h; **FA/h** = false alarms per hour actually measured on the test days; **oracle det@1** = best threshold chosen on the pooled test days (upper bound). LSTM: mean ± sd over seeds.

| method                | family                    | det@1      | det@1 95% CI   |   FA/h (target 1) |   median delay s | det@0.5    | det@2      |   oracle det@1 |   µs/sample |
|:----------------------|:--------------------------|:-----------|:---------------|------------------:|-----------------:|:-----------|:-----------|---------------:|------------:|
| LSTM-Shewhart         | ML: LSTM forecaster       | 14.2 ± 0.7 | [10, 18]       |              0.46 |              146 | 12.4 ± 1.4 | 16.0 ± 0.0 |           14.4 |        23.1 |
| LSTM-Shiryaev-Roberts | ML: LSTM forecaster       | 13.2 ± 0.7 | [9, 17]        |              1.28 |              100 | 12.0 ± 0.6 | 15.0 ± 0.6 |           12.2 |        26.7 |
| LSTM-GLR-CUSUM        | ML: LSTM forecaster       | 12.8 ± 0.7 | [9, 17]        |              0.37 |               98 | 9.6 ± 1.4  | 15.0 ± 0.0 |           13.8 |        31.9 |
| LSTM-CUSUM            | ML: LSTM forecaster       | 12.6 ± 0.5 | [9, 17]        |              1.24 |               99 | 12.0 ± 0.6 | 15.0 ± 0.6 |           12.2 |        22.8 |
| Shiryaev-Roberts      | classical: IID            | 12         | [8, 16]        |              2.03 |              430 | 6          | 14         |            9   |         0.4 |
| AE + CUSUM (unsup.)   | ML: autoencoder           | 11         | [7, 15]        |              0.7  |              110 | 11         | 13         |           11   |         0.9 |
| MV-GLR (GMF)          | classical: IID            | 11         | [7, 15]        |              0.98 |              230 | 8          | 13         |           11   |         1.8 |
| NP-CUSUM (adaptive)   | classical: non-parametric | 11         | [7, 15]        |              1.22 |              520 | 5          | 16         |           12   |         0.2 |
| Kernel-CUSUM          | classical: non-parametric | 11         | [7, 15]        |              1.68 |              350 | 7          | 12         |           10   |         1   |
| CUSUM                 | classical: IID            | 11         | [6, 15]        |              1.92 |              340 | 6          | 14         |           12   |         0.2 |
| AR-CUSUM              | classical: AR-whitened    | 9          | [5, 13]        |              0.14 |              100 | 8          | 11         |            9   |         0.5 |
| AR-Shiryaev-Roberts   | classical: AR-whitened    | 9          | [5, 13]        |              0.17 |              100 | 8          | 12         |            9   |         0.7 |
| AR-GLR-CUSUM          | classical: AR-whitened    | 9          | [5, 13]        |              0.21 |              120 | 8          | 10         |           10   |         3.9 |
| NUNC-Local            | classical: non-parametric | 9          | [5, 13]        |              1.15 |              450 | 8          | 17         |            2   |       103.7 |
| Binary-CUSUM          | classical: non-parametric | 9          | [5, 13]        |              2.76 |              320 | 4          | 12         |           10   |         0.4 |
| AE (unsup.)           | ML: autoencoder           | 8          | [4, 12]        |              0.03 |              185 | 6          | 12         |           11   |         0.7 |
| AR-Shewhart           | classical: AR-whitened    | 8          | [4, 13]        |              0.63 |              385 | 7          | 15         |            3   |         0.5 |
| GLR-CUSUM             | classical: IID            | 7          | [3, 11]        |              1.15 |              170 | 5          | 12         |            7   |         4   |
| Shewhart              | classical: IID            | 6          | [2, 10]        |              0.07 |               55 | 6          | 10         |            6   |         0.2 |
| AR-MV-GLR (GMF)       | classical: AR-whitened    | 6          | [2, 10]        |              0.56 |              100 | 6          | 9          |            9   |         1.8 |
| EWMA                  | classical: IID            | 5          | [2, 9]         |              0.87 |              150 | 5          | 9          |            5   |         0.2 |
| NEWMA                 | classical: non-parametric | 4          | [1, 8]         |              0.31 |               90 | 3          | 7          |            4   |        13.7 |
| CUSUM-Poisson         | classical: IID            | 4          | [1, 8]         |              4.09 |              260 | 3          | 6          |            6   |         0.1 |
| AR-BOCPD              | classical: AR-whitened    | 0          | [0, 0]         |              0    |              nan | 0          | 0          |            0   |       100.2 |
| BOCPD                 | classical: Bayesian       | 0          | [0, 0]         |              0    |              nan | 0          | 0          |            0   |       106.3 |

## Pre-specified paired tests (exact McNemar, per-episode, train-cal @ 1 FA/h)

| A                     | B                   |   A_only |   B_only |   both |   p_value |
|:----------------------|:--------------------|---------:|---------:|-------:|----------:|
| LSTM-CUSUM            | CUSUM               |        3 |        1 |     10 |     0.625 |
| LSTM-CUSUM            | AR-CUSUM            |        4 |        0 |      9 |     0.125 |
| LSTM-CUSUM            | LSTM-Shewhart       |        1 |        2 |     12 |     1     |
| AR-CUSUM              | CUSUM               |        2 |        4 |      7 |     0.688 |
| LSTM-Shiryaev-Roberts | AR-Shiryaev-Roberts |        4 |        0 |      9 |     0.125 |

## Detected per attack group (train-cal @ 1 FA/h)

| method                | flood   | scan   | brute force   | slow DoS   | stealthy   |
|:----------------------|:--------|:-------|:--------------|:-----------|:-----------|
| LSTM-Shewhart         | 3/4     | 3/5    | 3/3           | 2/2        | 3/6        |
| LSTM-Shiryaev-Roberts | 4/4     | 3/5    | 2/3           | 2/2        | 2/6        |
| LSTM-GLR-CUSUM        | 4/4     | 3/5    | 2/3           | 2/2        | 2/6        |
| LSTM-CUSUM            | 4/4     | 3/5    | 2/3           | 2/2        | 2/6        |
| Shiryaev-Roberts      | 3/4     | 1/5    | 3/3           | 2/2        | 3/6        |
| AE + CUSUM (unsup.)   | 4/4     | 3/5    | 0/3           | 2/2        | 2/6        |
| MV-GLR (GMF)          | 3/4     | 3/5    | 2/3           | 1/2        | 2/6        |
| NP-CUSUM (adaptive)   | 3/4     | 1/5    | 3/3           | 1/2        | 3/6        |
| Kernel-CUSUM          | 4/4     | 1/5    | 2/3           | 1/2        | 3/6        |
| CUSUM                 | 3/4     | 1/5    | 2/3           | 2/2        | 3/6        |
| AR-CUSUM              | 2/4     | 3/5    | 1/3           | 2/2        | 1/6        |
| AR-Shiryaev-Roberts   | 2/4     | 3/5    | 1/3           | 2/2        | 1/6        |
| AR-GLR-CUSUM          | 2/4     | 3/5    | 0/3           | 2/2        | 2/6        |
| NUNC-Local            | 3/4     | 0/5    | 2/3           | 1/2        | 3/6        |
| Binary-CUSUM          | 4/4     | 0/5    | 2/3           | 1/2        | 2/6        |
| AE (unsup.)           | 3/4     | 3/5    | 0/3           | 1/2        | 1/6        |
| AR-Shewhart           | 1/4     | 1/5    | 1/3           | 1/2        | 4/6        |
| GLR-CUSUM             | 3/4     | 1/5    | 2/3           | 1/2        | 0/6        |
| Shewhart              | 1/4     | 1/5    | 0/3           | 2/2        | 2/6        |
| AR-MV-GLR (GMF)       | 0/4     | 3/5    | 0/3           | 0/2        | 3/6        |
| EWMA                  | 2/4     | 1/5    | 2/3           | 0/2        | 0/6        |
| NEWMA                 | 2/4     | 2/5    | 0/3           | 0/2        | 0/6        |
| CUSUM-Poisson         | 2/4     | 0/5    | 2/3           | 0/2        | 0/6        |
| AR-BOCPD              | 0/4     | 0/5    | 0/3           | 0/2        | 0/6        |
| BOCPD                 | 0/4     | 0/5    | 0/3           | 0/2        | 0/6        |

## LSTM models (one per fold and seed)

|                 |   val_nll |   epochs |   n_train |   n_val |   L |   hidden |
|:----------------|----------:|---------:|----------:|--------:|----:|---------:|
| Monday|seed0    |  0.109647 |       21 |      3902 |     693 |  30 |       64 |
| Tuesday|seed0   |  0.175905 |       15 |      4682 |     830 |  30 |       64 |
| Wednesday|seed0 |  0.112557 |       15 |      4783 |     847 |  60 |       64 |
| Thursday|seed0  |  0.150353 |       15 |      4603 |     816 |  30 |       64 |
| Friday|seed0    |  0.129696 |       18 |      5362 |     950 |  60 |       64 |
| Monday|seed1    |  0.108559 |       23 |      3902 |     693 |  30 |       64 |
| Tuesday|seed1   |  0.174294 |       20 |      4682 |     830 |  30 |       64 |
| Wednesday|seed1 |  0.113328 |       18 |      4783 |     847 |  60 |       64 |
| Thursday|seed1  |  0.150685 |       20 |      4603 |     816 |  30 |       64 |
| Friday|seed1    |  0.129201 |       23 |      5362 |     950 |  60 |       64 |
| Monday|seed2    |  0.105706 |       23 |      3902 |     693 |  30 |       64 |
| Tuesday|seed2   |  0.176509 |       21 |      4682 |     830 |  30 |       64 |
| Wednesday|seed2 |  0.108257 |       21 |      4783 |     847 |  60 |       64 |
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