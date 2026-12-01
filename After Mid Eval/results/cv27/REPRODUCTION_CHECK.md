# Reproduction check: 20-episode summaries of the rerun (`results/cv27`) vs the reference (`results/cv`)

Validity check of the rerun only (not a comparison of findings). For every run the 20-episode outputs of `cv_summary.py --root cv27 --episodes 20` and `delay_analysis.py --root cv27 --episodes 20` are compared with the reference files. Deterministic rows must be identical; torch-based rows (LSTM-*, AE*) may differ within the §6 tolerance (PASS if every detection count differs by ≤ 1, WARN ≤ 2, FAIL > 2). The `µs/sample` column (timing) and the run-time line are not compared.


| run | deterministic | torch | largest torch count diff | verdict |
|---|---|---|---|---|
| pcap10_static_lodo | identical | PASS | 0 | **PASS** |
| pcap10_adaptive_lodo | identical | PASS | 0 | **PASS** |
| pcap10_static_forward | identical | PASS | 0 | **PASS** |
| pcap10_adaptive_forward | identical | PASS | 0 | **PASS** |
| pcap60_static_lodo | identical | PASS | 0 | **PASS** |
| pcap60_adaptive_lodo | identical | PASS | 0 | **PASS** |
| pcap1_static_lodo | identical | PASS | 0 | **PASS** |


## pcap10_static_lodo: **PASS**

- deterministic rows: identical
- torch rows: PASS (largest difference of a detection count in these tables: 0)
- no differences in any compared table

## pcap10_adaptive_lodo: **PASS**

- deterministic rows: identical
- torch rows: PASS (largest difference of a detection count in these tables: 0)
- no differences in any compared table

## pcap10_static_forward: **PASS**

- deterministic rows: identical
- torch rows: PASS (largest difference of a detection count in these tables: 0)
- summary_table `LSTM-CUSUM` (torch) differs in ['_eq0.5', '_eq1']: ref ['10.801800095779521', '14.733107723808374'] vs cv27 ['10.788182339765095', '14.73717106770716']

## pcap10_adaptive_forward: **PASS**

- deterministic rows: identical
- torch rows: PASS (largest difference of a detection count in these tables: 0)
- summary_table `LSTM-CUSUM` (torch) differs in ['_eq5']: ref ['15.994604630238944'] vs cv27 ['15.998193890921977']

## pcap60_static_lodo: **PASS**

- deterministic rows: identical
- torch rows: PASS (largest difference of a detection count in these tables: 0)
- no differences in any compared table

## pcap60_adaptive_lodo: **PASS**

- deterministic rows: identical
- torch rows: PASS (largest difference of a detection count in these tables: 0)
- no differences in any compared table

## pcap1_static_lodo: **PASS**

- deterministic rows: identical
- torch rows: PASS (largest difference of a detection count in these tables: 0)
- no differences in any compared table

## delay_tests (all runs): deterministic pairs identical; largest difference of a count in torch pairs 0

- no differences
