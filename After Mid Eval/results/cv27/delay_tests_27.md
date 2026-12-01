# Paired detection-delay tests (Wilcoxon signed-rank, episodes both methods detect)

Each method at its loosest train-cal threshold with measured FA/h <= 1. A_faster / B_faster / ties = number of commonly detected episodes. p_holm = Holm-corrected within each run.


## pcap10_static_lodo

| A                     | B                |   both_detected |   A_faster |   B_faster |   ties |   median_A_s |   median_B_s |   median_diff_A_minus_B_s |   p_value |   p_holm |
|:----------------------|:-----------------|----------------:|-----------:|-----------:|-------:|-------------:|-------------:|--------------------------:|----------:|---------:|
| LSTM-CUSUM            | CUSUM            |               5 |          5 |          0 |      0 |          140 |          580 |                      -430 |    0.0625 |   0.4375 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |               5 |          5 |          0 |      0 |          390 |          580 |                      -410 |    0.0625 |   0.4375 |
| LSTM-GLR-CUSUM        | GLR-CUSUM        |               6 |          4 |          2 |      0 |          160 |          245 |                      -175 |    0.6562 |   1      |
| LSTM-Shewhart         | Shewhart         |              14 |          3 |          5 |      6 |           75 |           65 |                         0 |    0.7792 |   1      |
| LSTM-CUSUM            | AR-CUSUM         |               8 |          2 |          5 |      1 |          120 |          100 |                        10 |    0.4844 |   1      |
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
| AR-CUSUM              | CUSUM            |               9 |          5 |          2 |      2 |          150 |          340 |                       -40 |    0.4688 |   0.8673 |
| GLR-CUSUM             | CUSUM            |              13 |         11 |          1 |      1 |          140 |          220 |                      -130 |    0.0015 |   0.0105 |
| LSTM-GLR-CUSUM        | LSTM-CUSUM       |              10 |         10 |          0 |      0 |           65 |          160 |                      -100 |    0.002  |   0.012  |

## pcap60_static_lodo

| A                     | B                |   both_detected |   A_faster |   B_faster |   ties |   median_A_s |   median_B_s |   median_diff_A_minus_B_s |   p_value |   p_holm |
|:----------------------|:-----------------|----------------:|-----------:|-----------:|-------:|-------------:|-------------:|--------------------------:|----------:|---------:|
| LSTM-CUSUM            | CUSUM            |               7 |          7 |          0 |      0 |          180 |          360 |                      -120 |    0.0156 |   0.0624 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |               7 |          7 |          0 |      0 |          120 |          360 |                      -240 |    0.0156 |   0.0624 |
| LSTM-GLR-CUSUM        | GLR-CUSUM        |              11 |         11 |          0 |      0 |           60 |          120 |                       -60 |    0.001  |   0.008  |
| LSTM-Shewhart         | Shewhart         |              13 |          0 |          0 |     13 |           60 |           60 |                         0 |    1      |   1      |
| LSTM-CUSUM            | AR-CUSUM         |              11 |          4 |          2 |      5 |          120 |          120 |                         0 |    0.7812 |   1      |
| AR-CUSUM              | CUSUM            |               9 |          9 |          0 |      0 |          120 |          360 |                      -240 |    0.0039 |   0.0273 |
| GLR-CUSUM             | CUSUM            |               9 |          8 |          0 |      1 |          120 |          360 |                      -180 |    0.0078 |   0.039  |
| LSTM-GLR-CUSUM        | LSTM-CUSUM       |              11 |          9 |          0 |      2 |           60 |          120 |                       -60 |    0.0039 |   0.0273 |

## pcap60_adaptive_lodo

| A                     | B                |   both_detected |   A_faster |   B_faster |   ties |   median_A_s |   median_B_s |   median_diff_A_minus_B_s |   p_value |   p_holm |
|:----------------------|:-----------------|----------------:|-----------:|-----------:|-------:|-------------:|-------------:|--------------------------:|----------:|---------:|
| LSTM-CUSUM            | CUSUM            |              18 |         11 |          5 |      2 |           60 |          120 |                       -60 |    0.2439 |   1      |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |              16 |          8 |          2 |      6 |           60 |          120 |                       -30 |    0.217  |   1      |
| LSTM-GLR-CUSUM        | GLR-CUSUM        |              13 |          6 |          1 |      6 |           60 |           60 |                         0 |    0.2188 |   1      |
| LSTM-Shewhart         | Shewhart         |              10 |          2 |          0 |      8 |           60 |           60 |                         0 |    0.5    |   1      |
| LSTM-CUSUM            | AR-CUSUM         |              15 |         10 |          2 |      3 |           60 |          120 |                       -60 |    0.0149 |   0.1192 |
| AR-CUSUM              | CUSUM            |              16 |          6 |          5 |      5 |           90 |          120 |                         0 |    0.5243 |   1      |
| GLR-CUSUM             | CUSUM            |              15 |          7 |          5 |      3 |          120 |          120 |                         0 |    0.5428 |   1      |
| LSTM-GLR-CUSUM        | LSTM-CUSUM       |              16 |          4 |          3 |      9 |           60 |           60 |                         0 |    0.8631 |   1      |

## pcap1_static_lodo

| A                     | B                |   both_detected |   A_faster |   B_faster |   ties |   median_A_s |   median_B_s |   median_diff_A_minus_B_s |   p_value |   p_holm |
|:----------------------|:-----------------|----------------:|-----------:|-----------:|-------:|-------------:|-------------:|--------------------------:|----------:|---------:|
| LSTM-CUSUM            | CUSUM            |               5 |          4 |          1 |      0 |        432   |        605   |                    -304.5 |    0.625  |        1 |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |               1 |          0 |          1 |      0 |       1587   |         27   |                    1560   |    1      |        1 |
| LSTM-GLR-CUSUM        | GLR-CUSUM        |               3 |          2 |          1 |      0 |         83   |        104   |                     -19   |    1      |        1 |
| LSTM-Shewhart         | Shewhart         |               7 |          0 |          3 |      4 |        301   |         53   |                       0   |    0.25   |        1 |
| LSTM-CUSUM            | AR-CUSUM         |               4 |          0 |          4 |      0 |         70   |         57   |                      13   |    0.125  |        1 |
| AR-CUSUM              | CUSUM            |               3 |          3 |          0 |      0 |        474   |        799   |                    -460   |    0.25   |        1 |
| GLR-CUSUM             | CUSUM            |               2 |          2 |          0 |      0 |        251   |        561.5 |                    -310.5 |    0.5    |        1 |
| LSTM-GLR-CUSUM        | LSTM-CUSUM       |              11 |          3 |          8 |      0 |        161.5 |        132.5 |                      10   |    0.4521 |        1 |

## pcap10_static_forward

| A                     | B                |   both_detected |   A_faster |   B_faster |   ties |   median_A_s |   median_B_s |   median_diff_A_minus_B_s |   p_value |   p_holm |
|:----------------------|:-----------------|----------------:|-----------:|-----------:|-------:|-------------:|-------------:|--------------------------:|----------:|---------:|
| LSTM-CUSUM            | CUSUM            |              11 |          8 |          3 |      0 |          150 |          160 |                       -50 |    0.2676 |   1      |
| LSTM-Shiryaev-Roberts | Shiryaev-Roberts |              11 |          8 |          3 |      0 |          150 |          140 |                       -50 |    0.3525 |   1      |
| LSTM-GLR-CUSUM        | GLR-CUSUM        |              12 |          9 |          3 |      0 |           85 |          110 |                       -45 |    0.2256 |   1      |
| LSTM-Shewhart         | Shewhart         |              13 |          2 |          6 |      5 |           70 |           60 |                         0 |    0.3125 |   1      |
| LSTM-CUSUM            | AR-CUSUM         |              13 |          9 |          3 |      1 |          140 |           90 |                       -10 |    0.3892 |   1      |
| AR-CUSUM              | CUSUM            |              10 |          6 |          4 |      0 |          115 |          160 |                       -25 |    0.7168 |   1      |
| GLR-CUSUM             | CUSUM            |              11 |          8 |          3 |      0 |          110 |          160 |                       -50 |    0.3301 |   1      |
| LSTM-GLR-CUSUM        | LSTM-CUSUM       |              17 |         13 |          2 |      2 |           70 |          150 |                       -20 |    0.0197 |   0.1576 |