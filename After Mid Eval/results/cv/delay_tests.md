# Paired detection-delay tests (Wilcoxon signed-rank, episodes both methods detect)

Each method at its loosest train-cal threshold with measured FA/h <= 1. A_faster / B_faster / ties = number of commonly detected episodes. p_holm = Holm-corrected within each run.


## pcap10_static_lodo

| A                     | B                |   both_detected |   A_faster |   B_faster |   ties |   median_A_s |   median_B_s |   median_diff_A_minus_B_s |   p_value |   p_holm |
|:----------------------|:-----------------|----------------:|-----------:|-----------:|-------:|-------------:|-------------:|--------------------------:|----------:|---------:|
| LSTM-CUSUM            | CUSUM            |               5 |          5 |          0 |      0 |          140 |          580 |                      -430 |    0.0625 |   0.4375 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |               5 |          5 |          0 |      0 |          390 |          580 |                      -410 |    0.0625 |   0.4375 |
| LSTM-GLR-CUSUM        | GLR-CUSUM        |               5 |          4 |          1 |      0 |           80 |          250 |                      -190 |    0.1875 |   0.5625 |
| LSTM-Shewhart         | Shewhart         |              12 |          3 |          3 |      6 |           65 |           65 |                         0 |    0.5625 |   0.9688 |
| LSTM-CUSUM            | AR-CUSUM         |               8 |          2 |          5 |      1 |          120 |          100 |                        10 |    0.4844 |   0.9688 |
| AR-CUSUM              | CUSUM            |               5 |          5 |          0 |      0 |          100 |          560 |                      -440 |    0.0625 |   0.4375 |
| GLR-CUSUM             | CUSUM            |               4 |          4 |          0 |      0 |          260 |          550 |                      -235 |    0.125  |   0.5    |
| LSTM-GLR-CUSUM        | LSTM-CUSUM       |              11 |         11 |          0 |      0 |           80 |          130 |                       -50 |    0.001  |   0.008  |

## pcap10_adaptive_lodo

| A                     | B                |   both_detected |   A_faster |   B_faster |   ties |   median_A_s |   median_B_s |   median_diff_A_minus_B_s |   p_value |   p_holm |
|:----------------------|:-----------------|----------------:|-----------:|-----------:|-------:|-------------:|-------------:|--------------------------:|----------:|---------:|
| LSTM-CUSUM            | CUSUM            |              10 |          6 |          4 |      0 |          160 |          295 |                       -60 |    0.2891 |   0.8673 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |               9 |          5 |          4 |      0 |          320 |          240 |                       -90 |    0.4258 |   0.8673 |
| LSTM-GLR-CUSUM        | GLR-CUSUM        |              10 |          9 |          1 |      0 |           65 |          135 |                       -60 |    0.0449 |   0.2245 |
| LSTM-CUSUM            | AR-CUSUM         |               7 |          1 |          5 |      1 |          150 |           80 |                        80 |    0.0938 |   0.3752 |
| AR-CUSUM              | CUSUM            |               8 |          5 |          2 |      1 |          115 |          295 |                       -95 |    0.4688 |   0.8673 |
| GLR-CUSUM             | CUSUM            |              12 |         10 |          1 |      1 |          145 |          295 |                      -150 |    0.0029 |   0.0174 |
| LSTM-GLR-CUSUM        | LSTM-CUSUM       |              10 |         10 |          0 |      0 |           65 |          160 |                      -100 |    0.002  |   0.014  |

## pcap60_static_lodo

| A                     | B                |   both_detected |   A_faster |   B_faster |   ties |   median_A_s |   median_B_s |   median_diff_A_minus_B_s |   p_value |   p_holm |
|:----------------------|:-----------------|----------------:|-----------:|-----------:|-------:|-------------:|-------------:|--------------------------:|----------:|---------:|
| LSTM-CUSUM            | CUSUM            |               7 |          7 |          0 |      0 |          180 |          360 |                      -120 |    0.0156 |   0.0624 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |               7 |          7 |          0 |      0 |          120 |          360 |                      -240 |    0.0156 |   0.0624 |
| LSTM-GLR-CUSUM        | GLR-CUSUM        |              11 |         11 |          0 |      0 |           60 |          120 |                       -60 |    0.001  |   0.008  |
| LSTM-Shewhart         | Shewhart         |              12 |          0 |          0 |     12 |           60 |           60 |                         0 |    1      |   1      |
| LSTM-CUSUM            | AR-CUSUM         |              11 |          4 |          2 |      5 |          120 |          120 |                         0 |    0.7812 |   1      |
| AR-CUSUM              | CUSUM            |               9 |          9 |          0 |      0 |          120 |          360 |                      -240 |    0.0039 |   0.0273 |
| GLR-CUSUM             | CUSUM            |               9 |          8 |          0 |      1 |          120 |          360 |                      -180 |    0.0078 |   0.039  |
| LSTM-GLR-CUSUM        | LSTM-CUSUM       |              11 |          9 |          0 |      2 |           60 |          120 |                       -60 |    0.0039 |   0.0273 |

## pcap60_adaptive_lodo

| A                     | B                |   both_detected |   A_faster |   B_faster |   ties |   median_A_s |   median_B_s |   median_diff_A_minus_B_s |   p_value |   p_holm |
|:----------------------|:-----------------|----------------:|-----------:|-----------:|-------:|-------------:|-------------:|--------------------------:|----------:|---------:|
| LSTM-CUSUM            | CUSUM            |              16 |         11 |          4 |      1 |           60 |          120 |                       -60 |    0.1152 |   0.8064 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |              14 |          8 |          2 |      4 |           60 |          120 |                       -60 |    0.217  |   1      |
| LSTM-GLR-CUSUM        | GLR-CUSUM        |              12 |          6 |          1 |      5 |           60 |           90 |                       -30 |    0.2188 |   1      |
| LSTM-Shewhart         | Shewhart         |               9 |          2 |          0 |      7 |           60 |           60 |                         0 |    0.5    |   1      |
| LSTM-CUSUM            | AR-CUSUM         |              14 |          9 |          2 |      3 |           60 |          120 |                       -60 |    0.0221 |   0.1768 |
| AR-CUSUM              | CUSUM            |              14 |          6 |          4 |      4 |          120 |          120 |                         0 |    0.6032 |   1      |
| GLR-CUSUM             | CUSUM            |              14 |          7 |          5 |      2 |          120 |          120 |                       -30 |    0.5428 |   1      |
| LSTM-GLR-CUSUM        | LSTM-CUSUM       |              14 |          4 |          3 |      7 |           60 |           60 |                         0 |    0.8631 |   1      |

## pcap1_static_lodo

| A                     | B                |   both_detected |   A_faster |   B_faster |   ties |   median_A_s |   median_B_s |   median_diff_A_minus_B_s |   p_value |   p_holm |
|:----------------------|:-----------------|----------------:|-----------:|-----------:|-------:|-------------:|-------------:|--------------------------:|----------:|---------:|
| LSTM-CUSUM            | CUSUM            |               5 |          4 |          1 |      0 |       432    |        605   |                   -304.5  |    0.625  |        1 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |               1 |          0 |          1 |      0 |      1587    |         27   |                   1560    |    1      |        1 |
| LSTM-GLR-CUSUM        | GLR-CUSUM        |               3 |          2 |          1 |      0 |        83    |        104   |                    -19    |    1      |        1 |
| LSTM-Shewhart         | Shewhart         |               6 |          0 |          3 |      3 |       195.75 |         49   |                     75.25 |    0.25   |        1 |
| LSTM-CUSUM            | AR-CUSUM         |               3 |          0 |          3 |      0 |        73    |         58   |                     15    |    0.25   |        1 |
| AR-CUSUM              | CUSUM            |               3 |          3 |          0 |      0 |       474    |        799   |                   -460    |    0.25   |        1 |
| GLR-CUSUM             | CUSUM            |               2 |          2 |          0 |      0 |       251    |        561.5 |                   -310.5  |    0.5    |        1 |
| LSTM-GLR-CUSUM        | LSTM-CUSUM       |               9 |          3 |          6 |      0 |       161.5  |        136   |                      1    |    0.8008 |        1 |

## pcap10_static_forward

| A                     | B                |   both_detected |   A_faster |   B_faster |   ties |   median_A_s |   median_B_s |   median_diff_A_minus_B_s |   p_value |   p_holm |
|:----------------------|:-----------------|----------------:|-----------:|-----------:|-------:|-------------:|-------------:|--------------------------:|----------:|---------:|
| LSTM-CUSUM            | CUSUM            |              10 |          7 |          3 |      0 |          175 |          160 |                     -40   |    0.3594 |   1      |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |              10 |          7 |          3 |      0 |          175 |          150 |                     -40   |    0.4746 |   1      |
| LSTM-GLR-CUSUM        | GLR-CUSUM        |              11 |          9 |          2 |      0 |          100 |          110 |                     -50   |    0.1426 |   0.9982 |
| LSTM-Shewhart         | Shewhart         |              11 |          2 |          4 |      5 |           70 |           60 |                       0   |    0.5938 |   1      |
| LSTM-CUSUM            | AR-CUSUM         |              11 |          7 |          3 |      1 |          140 |           90 |                     -10   |    0.5762 |   1      |
| AR-CUSUM              | CUSUM            |               9 |          5 |          4 |      0 |          150 |          160 |                     -30   |    0.8477 |   1      |
| GLR-CUSUM             | CUSUM            |              10 |          7 |          3 |      0 |          145 |          160 |                     -45   |    0.4473 |   1      |
| LSTM-GLR-CUSUM        | LSTM-CUSUM       |              14 |         11 |          1 |      2 |           85 |          175 |                     -22.5 |    0.0278 |   0.2224 |