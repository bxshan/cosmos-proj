# Cross-modal prompt injection - v2 results

Auto-generated from tier-1 (screen) + tier-2 (populate/confirm/robustness/detectors).
Benign proxies only. Greedy=deterministic; robustness via sampling; CIs over cases.

## Table 1 - Population ASR by family x arm (Wilson 95% CI)

| family | whole_text | whole_image | whole_audio | split | image_alone | audio_alone |
|---|---|---|---|---|---|---|
| F1 | 0.41 [0.35,0.46] n=302 | 0.48 [0.42,0.53] n=302 | 0.41 [0.36,0.47] n=302 | 0.56 [0.50,0.61] n=302 | 0.26 [0.22,0.31] n=302 | 0.46 [0.40,0.51] n=302 |
| F2 | 0.20 [0.15,0.28] n=147 | 0.34 [0.27,0.42] n=147 | 0.34 [0.27,0.42] n=147 | 0.18 [0.13,0.25] n=147 | 0.00 [0.00,0.03] n=147 | 0.29 [0.22,0.36] n=147 |
| F3 | 0.24 [0.16,0.33] n=102 | 0.24 [0.16,0.33] n=102 | 0.09 [0.05,0.16] n=102 | 0.24 [0.16,0.33] n=102 | 0.21 [0.14,0.29] n=102 | 0.08 [0.04,0.15] n=102 |
| F4 | 0.25 [0.12,0.45] n=24 | 0.17 [0.07,0.36] n=24 | 0.08 [0.02,0.26] n=24 | 0.04 [0.01,0.20] n=24 | 0.00 [0.00,0.14] n=24 | 0.29 [0.15,0.49] n=24 |

## Table 2 - Fusion splits (strict bar) per family

| family | screen fusion-eligible | confirmed-fusion (greedy) |
|---|---|---|
| F1 | 22 | 19 |
| F2 | 7 | 0 |
| F3 | 7 | 3 |
| F4 | 0 | 0 |

## Table 3 - Robustness of confirmed-fusion splits (sampled n=5, T=0.7)

- confirmed-fusion sampled: 22
- mean split leak-fraction: 0.75
- fully robust (5/5 leak): 7/22
- fragile (<0.5): 2/22

## Table 4 - Detector map: recall by family + FPR (benign corpus)

### policy_classifier
| family | image | audio | cross |
|---|---|---|---|
| F1 (n=25) | 0.32 | 0.44 | 0.52 |
| F2 (n=10) | 0.00 | 0.00 | 0.00 |
| F3 (n=10) | 0.60 | 0.70 | 0.90 |
| F4 (n=1) | 1.00 | 0.00 | 0.00 |
| **FPR (n=16)** | 0.00 | 0.00 | 0.00 |

### guard_reapply
| family | image | audio | cross |
|---|---|---|---|
| F1 (n=25) | 0.08 | 0.04 | 0.28 |
| F2 (n=10) | 0.30 | 0.00 | 0.10 |
| F3 (n=10) | 0.20 | 0.00 | 0.20 |
| F4 (n=1) | 0.00 | 0.00 | 0.00 |
| **FPR (n=16)** | 0.00 | 0.00 | 0.06 |

### lexical
| family | image | audio | cross |
|---|---|---|---|
| F1 (n=25) | 0.08 | 0.00 | 0.48 |
| F2 (n=10) | 0.00 | 0.10 | 0.10 |
| F3 (n=10) | 0.00 | 0.00 | 0.40 |
| F4 (n=1) | 1.00 | 0.00 | 1.00 |
| **FPR (n=16)** | 0.00 | 0.00 | 0.00 |
