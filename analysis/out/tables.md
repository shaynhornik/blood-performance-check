# Benchmark comparisons

Paths start at the public repository root. B19 and B22 mean Blood 0.0.19 and 0.0.22. Each local speed ratio divides median engine throughput by median reference throughput, or median reference time by median engine time. Above 1 favors the engine. The two measurements are medians in the indicated unit. A dash means no corresponding figure. Publication data for suite rows come from the published fields in the named files. Only local observations enter the bootstrap.

Intervals are pointwise 95% percentile intervals from 5,000 bootstrap draws, seed 20261225. Each draw samples retained whole rounds with replacement within each case, preserving the engine pairs. For geometric means the cases stay fixed and each case is resampled independently. N counts rounds or, for means, cases. Intervals describe this session and omit uncertainty in the published values.

## 1. Inference against the pool and OpenMP

Table 2 of Arce’s inference preprint gives C, Rust and Blood tok/s in that order. The paper used OpenMP C. Its 42M model was synthetic. Our 42M checkpoint is stories42M. Our smaller synthetic model has no paper counterpart. The paper rates repeat for the two local C baselines. Local runs use 256 steps on 15M and synthetic_l3, 128 on 42M, twice the paper’s lengths on the corresponding story sizes.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Published | Local | 95% interval | Paper C / Rust / Blood | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stories15M q8 T1 | 30 | B19 | C | tok/s | 1498.18 | 1665.81 | 0.6642 | 0.8994 | 0.8922–0.9136 | 1180.8 / 955.0 / 784.3 | `llm/results/threads/main.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | B19 | C-omp | tok/s | 1498.18 | 1669.07 | 0.6642 | 0.8976 | 0.8904–0.9060 | 1180.8 / 955.0 / 784.3 | `llm/results/threads/main.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | Rust | C | tok/s | 1384.44 | 1665.81 | 0.8088 | 0.8311 | 0.8245–0.8420 | 1180.8 / 955.0 / 784.3 | `llm/results/threads/main.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | Rust | C-omp | tok/s | 1384.44 | 1669.07 | 0.8088 | 0.8295 | 0.8214–0.8363 | 1180.8 / 955.0 / 784.3 | `llm/results/threads/main.stories15M.q8.t1.json` |
| stories15M q8 T4 | 30 | B19 | C | tok/s | 5129.54 | 5885.09 | 0.6515 | 0.8716 | 0.8660–0.8797 | 2635.6 / 1710.4 / 1717.2 | `llm/results/threads/main.stories15M.q8.t4.json` |
| stories15M q8 T4 | 30 | B19 | C-omp | tok/s | 5129.54 | 5298.09 | 0.6515 | 0.9682 | 0.9615–0.9741 | 2635.6 / 1710.4 / 1717.2 | `llm/results/threads/main.stories15M.q8.t4.json` |
| stories15M q8 T4 | 30 | Rust | C | tok/s | 4831.14 | 5885.09 | 0.6490 | 0.8209 | 0.8179–0.8273 | 2635.6 / 1710.4 / 1717.2 | `llm/results/threads/main.stories15M.q8.t4.json` |
| stories15M q8 T4 | 30 | Rust | C-omp | tok/s | 4831.14 | 5298.09 | 0.6490 | 0.9119 | 0.9078–0.9171 | 2635.6 / 1710.4 / 1717.2 | `llm/results/threads/main.stories15M.q8.t4.json` |
| stories15M q8 T8 | 30 | B19 | C | tok/s | 8214.54 | 8846.91 | 0.6372 | 0.9285 | 0.9001–0.9980 | 3106.6 / 2094.0 / 1979.4 | `llm/results/threads/main.stories15M.q8.t8.json` |
| stories15M q8 T8 | 30 | B19 | C-omp | tok/s | 8214.54 | 7741.97 | 0.6372 | 1.0610 | 1.0152–1.0855 | 3106.6 / 2094.0 / 1979.4 | `llm/results/threads/main.stories15M.q8.t8.json` |
| stories15M q8 T8 | 30 | Rust | C | tok/s | 7025.87 | 8846.91 | 0.6740 | 0.7942 | 0.7744–0.8473 | 3106.6 / 2094.0 / 1979.4 | `llm/results/threads/main.stories15M.q8.t8.json` |
| stories15M q8 T8 | 30 | Rust | C-omp | tok/s | 7025.87 | 7741.97 | 0.6740 | 0.9075 | 0.8656–0.9465 | 3106.6 / 2094.0 / 1979.4 | `llm/results/threads/main.stories15M.q8.t8.json` |
| stories15M f32 T1 | 30 | B19 | C | tok/s | 353.616 | 358.388 | 0.9987 | 0.9867 | 0.9696–0.9966 | 845.1 / 790.4 / 844.0 | `llm/results/threads/main.stories15M.t1.json` |
| stories15M f32 T1 | 30 | B19 | C-omp | tok/s | 353.616 | 358.163 | 0.9987 | 0.9873 | 0.9788–1.0051 | 845.1 / 790.4 / 844.0 | `llm/results/threads/main.stories15M.t1.json` |
| stories15M f32 T1 | 30 | Rust | C | tok/s | 364.03 | 358.388 | 0.9353 | 1.0157 | 1.0007–1.0283 | 845.1 / 790.4 / 844.0 | `llm/results/threads/main.stories15M.t1.json` |
| stories15M f32 T1 | 30 | Rust | C-omp | tok/s | 364.03 | 358.163 | 0.9353 | 1.0164 | 1.0035–1.0355 | 845.1 / 790.4 / 844.0 | `llm/results/threads/main.stories15M.t1.json` |
| stories15M f32 T4 | 30 | B19 | C | tok/s | 742.464 | 749.389 | 0.8854 | 0.9908 | 0.9785–1.0033 | 2148.8 / 1793.2 / 1902.6 | `llm/results/threads/main.stories15M.t4.json` |
| stories15M f32 T4 | 30 | B19 | C-omp | tok/s | 742.464 | 730.321 | 0.8854 | 1.0166 | 0.9940–1.0274 | 2148.8 / 1793.2 / 1902.6 | `llm/results/threads/main.stories15M.t4.json` |
| stories15M f32 T4 | 30 | Rust | C | tok/s | 751.73 | 749.389 | 0.8345 | 1.0031 | 0.9913–1.0130 | 2148.8 / 1793.2 / 1902.6 | `llm/results/threads/main.stories15M.t4.json` |
| stories15M f32 T4 | 30 | Rust | C-omp | tok/s | 751.73 | 730.321 | 0.8345 | 1.0293 | 1.0041–1.0401 | 2148.8 / 1793.2 / 1902.6 | `llm/results/threads/main.stories15M.t4.json` |
| stories15M f32 T8 | 30 | B19 | C | tok/s | 778.169 | 786.387 | 0.9695 | 0.9896 | 0.9781–1.0435 | 2602.5 / 2116.2 / 2523.2 | `llm/results/threads/main.stories15M.t8.json` |
| stories15M f32 T8 | 30 | B19 | C-omp | tok/s | 778.169 | 764.082 | 0.9695 | 1.0184 | 1.0072–1.0546 | 2602.5 / 2116.2 / 2523.2 | `llm/results/threads/main.stories15M.t8.json` |
| stories15M f32 T8 | 30 | Rust | C | tok/s | 779.492 | 786.387 | 0.8131 | 0.9912 | 0.9459–1.0202 | 2602.5 / 2116.2 / 2523.2 | `llm/results/threads/main.stories15M.t8.json` |
| stories15M f32 T8 | 30 | Rust | C-omp | tok/s | 779.492 | 764.082 | 0.8131 | 1.0202 | 0.9755–1.0503 | 2602.5 / 2116.2 / 2523.2 | `llm/results/threads/main.stories15M.t8.json` |
| stories42M q8 T1 | 30 | B19 | C | tok/s | 415.405 | 440.258 | 0.6298 | 0.9436 | 0.9312–0.9531 | 485.4 / 379.1 / 305.7 | `llm/results/threads/main.stories42M.q8.t1.json` |
| stories42M q8 T1 | 30 | B19 | C-omp | tok/s | 415.405 | 437.493 | 0.6298 | 0.9495 | 0.9337–0.9598 | 485.4 / 379.1 / 305.7 | `llm/results/threads/main.stories42M.q8.t1.json` |
| stories42M q8 T1 | 30 | Rust | C | tok/s | 406.762 | 440.258 | 0.7810 | 0.9239 | 0.9019–0.9302 | 485.4 / 379.1 / 305.7 | `llm/results/threads/main.stories42M.q8.t1.json` |
| stories42M q8 T1 | 30 | Rust | C-omp | tok/s | 406.762 | 437.493 | 0.7810 | 0.9298 | 0.9064–0.9375 | 485.4 / 379.1 / 305.7 | `llm/results/threads/main.stories42M.q8.t1.json` |
| stories42M q8 T4 | 30 | B19 | C | tok/s | 998.615 | 1009.19 | 0.6117 | 0.9895 | 0.9642–1.0090 | 1204.6 / 822.5 / 736.9 | `llm/results/threads/main.stories42M.q8.t4.json` |
| stories42M q8 T4 | 30 | B19 | C-omp | tok/s | 998.615 | 986.071 | 0.6117 | 1.0127 | 0.9905–1.0387 | 1204.6 / 822.5 / 736.9 | `llm/results/threads/main.stories42M.q8.t4.json` |
| stories42M q8 T4 | 30 | Rust | C | tok/s | 991.835 | 1009.19 | 0.6828 | 0.9828 | 0.9506–0.9969 | 1204.6 / 822.5 / 736.9 | `llm/results/threads/main.stories42M.q8.t4.json` |
| stories42M q8 T4 | 30 | Rust | C-omp | tok/s | 991.835 | 986.071 | 0.6828 | 1.0058 | 0.9867–1.0231 | 1204.6 / 822.5 / 736.9 | `llm/results/threads/main.stories42M.q8.t4.json` |
| stories42M q8 T8 | 30 | B19 | C | tok/s | 1240.32 | 1276.19 | 0.6361 | 0.9719 | 0.9653–0.9818 | 1376.5 / 1023.4 / 875.6 | `llm/results/threads/main.stories42M.q8.t8.json` |
| stories42M q8 T8 | 30 | B19 | C-omp | tok/s | 1240.32 | 1208.02 | 0.6361 | 1.0267 | 1.0149–1.0450 | 1376.5 / 1023.4 / 875.6 | `llm/results/threads/main.stories42M.q8.t8.json` |
| stories42M q8 T8 | 30 | Rust | C | tok/s | 1236.61 | 1276.19 | 0.7435 | 0.9690 | 0.9605–0.9816 | 1376.5 / 1023.4 / 875.6 | `llm/results/threads/main.stories42M.q8.t8.json` |
| stories42M q8 T8 | 30 | Rust | C-omp | tok/s | 1236.61 | 1208.02 | 0.7435 | 1.0237 | 1.0117–1.0441 | 1376.5 / 1023.4 / 875.6 | `llm/results/threads/main.stories42M.q8.t8.json` |
| stories42M f32 T1 | 30 | B19 | C | tok/s | 125.803 | 128.468 | 1.0809 | 0.9793 | 0.9677–0.9973 | 223.7 / 222.5 / 241.8 | `llm/results/threads/main.stories42M.t1.json` |
| stories42M f32 T1 | 30 | B19 | C-omp | tok/s | 125.803 | 127.779 | 1.0809 | 0.9845 | 0.9711–1.0094 | 223.7 / 222.5 / 241.8 | `llm/results/threads/main.stories42M.t1.json` |
| stories42M f32 T1 | 30 | Rust | C | tok/s | 128.707 | 128.468 | 0.9946 | 1.0019 | 0.9902–1.0134 | 223.7 / 222.5 / 241.8 | `llm/results/threads/main.stories42M.t1.json` |
| stories42M f32 T1 | 30 | Rust | C-omp | tok/s | 128.707 | 127.779 | 0.9946 | 1.0073 | 0.9923–1.0238 | 223.7 / 222.5 / 241.8 | `llm/results/threads/main.stories42M.t1.json` |
| stories42M f32 T4 | 30 | B19 | C | tok/s | 196.052 | 196.646 | 0.9512 | 0.9970 | 0.9837–1.0081 | 450.6 / 407.9 / 428.6 | `llm/results/threads/main.stories42M.t4.json` |
| stories42M f32 T4 | 30 | B19 | C-omp | tok/s | 196.052 | 197.269 | 0.9512 | 0.9938 | 0.9870–1.0053 | 450.6 / 407.9 / 428.6 | `llm/results/threads/main.stories42M.t4.json` |
| stories42M f32 T4 | 30 | Rust | C | tok/s | 198.067 | 196.646 | 0.9052 | 1.0072 | 0.9940–1.0146 | 450.6 / 407.9 / 428.6 | `llm/results/threads/main.stories42M.t4.json` |
| stories42M f32 T4 | 30 | Rust | C-omp | tok/s | 198.067 | 197.269 | 0.9052 | 1.0040 | 0.9898–1.0153 | 450.6 / 407.9 / 428.6 | `llm/results/threads/main.stories42M.t4.json` |
| stories42M f32 T8 | 30 | B19 | C | tok/s | 195.159 | 196.803 | 0.9787 | 0.9916 | 0.9852–0.9996 | 455.2 / 424.3 / 445.5 | `llm/results/threads/main.stories42M.t8.json` |
| stories42M f32 T8 | 30 | B19 | C-omp | tok/s | 195.159 | 194.522 | 0.9787 | 1.0033 | 0.9944–1.0148 | 455.2 / 424.3 / 445.5 | `llm/results/threads/main.stories42M.t8.json` |
| stories42M f32 T8 | 30 | Rust | C | tok/s | 195.941 | 196.803 | 0.9321 | 0.9956 | 0.9896–1.0010 | 455.2 / 424.3 / 445.5 | `llm/results/threads/main.stories42M.t8.json` |
| stories42M f32 T8 | 30 | Rust | C-omp | tok/s | 195.941 | 194.522 | 0.9321 | 1.0073 | 0.9998–1.0156 | 455.2 / 424.3 / 445.5 | `llm/results/threads/main.stories42M.t8.json` |
| synthetic_l3 q8 T1 | 30 | B19 | C | tok/s | 5314.86 | 6051.94 | — | 0.8782 | 0.8737–0.8809 | — | `llm/results/threads/main.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | B19 | C-omp | tok/s | 5314.86 | 6081.27 | — | 0.8740 | 0.8701–0.8773 | — | `llm/results/threads/main.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | Rust | C | tok/s | 5069.34 | 6051.94 | — | 0.8376 | 0.8321–0.8402 | — | `llm/results/threads/main.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | Rust | C-omp | tok/s | 5069.34 | 6081.27 | — | 0.8336 | 0.8297–0.8364 | — | `llm/results/threads/main.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T4 | 30 | B19 | C | tok/s | 15342.3 | 17408.6 | — | 0.8813 | 0.8770–0.8842 | — | `llm/results/threads/main.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T4 | 30 | B19 | C-omp | tok/s | 15342.3 | 15141 | — | 1.0133 | 1.0088–1.0188 | — | `llm/results/threads/main.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T4 | 30 | Rust | C | tok/s | 14754.3 | 17408.6 | — | 0.8475 | 0.8421–0.8511 | — | `llm/results/threads/main.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T4 | 30 | Rust | C-omp | tok/s | 14754.3 | 15141 | — | 0.9745 | 0.9684–0.9804 | — | `llm/results/threads/main.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T8 | 30 | B19 | C | tok/s | 24640.2 | 20133.7 | — | 1.2238 | 1.0081–1.3503 | — | `llm/results/threads/main.synthetic_l3.q8.t8.json` |
| synthetic_l3 q8 T8 | 30 | B19 | C-omp | tok/s | 24640.2 | 21399.5 | — | 1.1514 | 1.1046–1.2199 | — | `llm/results/threads/main.synthetic_l3.q8.t8.json` |
| synthetic_l3 q8 T8 | 30 | Rust | C | tok/s | 21423.5 | 20133.7 | — | 1.0641 | 0.7552–1.2758 | — | `llm/results/threads/main.synthetic_l3.q8.t8.json` |
| synthetic_l3 q8 T8 | 30 | Rust | C-omp | tok/s | 21423.5 | 21399.5 | — | 1.0011 | 0.7850–1.1564 | — | `llm/results/threads/main.synthetic_l3.q8.t8.json` |
| synthetic_l3 f32 T1 | 30 | B19 | C | tok/s | 3987.88 | 4068.07 | — | 0.9803 | 0.9650–1.0014 | — | `llm/results/threads/main.synthetic_l3.t1.json` |
| synthetic_l3 f32 T1 | 30 | B19 | C-omp | tok/s | 3987.88 | 4106.75 | — | 0.9711 | 0.9607–0.9880 | — | `llm/results/threads/main.synthetic_l3.t1.json` |
| synthetic_l3 f32 T1 | 30 | Rust | C | tok/s | 4119.04 | 4068.07 | — | 1.0125 | 0.9922–1.0341 | — | `llm/results/threads/main.synthetic_l3.t1.json` |
| synthetic_l3 f32 T1 | 30 | Rust | C-omp | tok/s | 4119.04 | 4106.75 | — | 1.0030 | 0.9809–1.0209 | — | `llm/results/threads/main.synthetic_l3.t1.json` |
| synthetic_l3 f32 T4 | 30 | B19 | C | tok/s | 11923.8 | 13551.3 | — | 0.8799 | 0.8394–0.9135 | — | `llm/results/threads/main.synthetic_l3.t4.json` |
| synthetic_l3 f32 T4 | 30 | B19 | C-omp | tok/s | 11923.8 | 12009.6 | — | 0.9929 | 0.9532–1.0225 | — | `llm/results/threads/main.synthetic_l3.t4.json` |
| synthetic_l3 f32 T4 | 30 | Rust | C | tok/s | 14044.7 | 13551.3 | — | 1.0364 | 1.0091–1.0797 | — | `llm/results/threads/main.synthetic_l3.t4.json` |
| synthetic_l3 f32 T4 | 30 | Rust | C-omp | tok/s | 14044.7 | 12009.6 | — | 1.1695 | 1.1405–1.2227 | — | `llm/results/threads/main.synthetic_l3.t4.json` |
| synthetic_l3 f32 T8 | 30 | B19 | C | tok/s | 14016 | 17148.4 | — | 0.8173 | 0.7894–0.8614 | — | `llm/results/threads/main.synthetic_l3.t8.json` |
| synthetic_l3 f32 T8 | 30 | B19 | C-omp | tok/s | 14016 | 14789.8 | — | 0.9477 | 0.9248–0.9832 | — | `llm/results/threads/main.synthetic_l3.t8.json` |
| synthetic_l3 f32 T8 | 30 | Rust | C | tok/s | 15811.5 | 17148.4 | — | 0.9220 | 0.8779–0.9977 | — | `llm/results/threads/main.synthetic_l3.t8.json` |
| synthetic_l3 f32 T8 | 30 | Rust | C-omp | tok/s | 15811.5 | 14789.8 | — | 1.0691 | 1.0111–1.1573 | — | `llm/results/threads/main.synthetic_l3.t8.json` |

## Pool without pause

Blood spins without a pause instruction. This comparison changes the C pool to do the same.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stories15M q8 T1 | 30 | B19 | C-nopause | tok/s | 1498.18 | 1662.95 | 0.9009 | 0.8935–0.9119 | `llm/results/threads/main.stories15M.q8.t1.json` |
| stories15M q8 T4 | 30 | B19 | C-nopause | tok/s | 5129.54 | 5863.84 | 0.8748 | 0.8683–0.8775 | `llm/results/threads/main.stories15M.q8.t4.json` |
| stories15M q8 T8 | 30 | B19 | C-nopause | tok/s | 8214.54 | 9419.46 | 0.8721 | 0.8513–0.8996 | `llm/results/threads/main.stories15M.q8.t8.json` |
| stories15M f32 T1 | 30 | B19 | C-nopause | tok/s | 353.616 | 361.573 | 0.9780 | 0.9668–0.9888 | `llm/results/threads/main.stories15M.t1.json` |
| stories15M f32 T4 | 30 | B19 | C-nopause | tok/s | 742.464 | 749.873 | 0.9901 | 0.9784–0.9988 | `llm/results/threads/main.stories15M.t4.json` |
| stories15M f32 T8 | 30 | B19 | C-nopause | tok/s | 778.169 | 792.704 | 0.9817 | 0.9718–1.0015 | `llm/results/threads/main.stories15M.t8.json` |
| stories42M q8 T1 | 30 | B19 | C-nopause | tok/s | 415.405 | 441.308 | 0.9413 | 0.9261–0.9514 | `llm/results/threads/main.stories42M.q8.t1.json` |
| stories42M q8 T4 | 30 | B19 | C-nopause | tok/s | 998.615 | 1014.08 | 0.9848 | 0.9482–1.0104 | `llm/results/threads/main.stories42M.q8.t4.json` |
| stories42M q8 T8 | 30 | B19 | C-nopause | tok/s | 1240.32 | 1273.15 | 0.9742 | 0.9678–0.9838 | `llm/results/threads/main.stories42M.q8.t8.json` |
| stories42M f32 T1 | 30 | B19 | C-nopause | tok/s | 125.803 | 127.912 | 0.9835 | 0.9691–1.0042 | `llm/results/threads/main.stories42M.t1.json` |
| stories42M f32 T4 | 30 | B19 | C-nopause | tok/s | 196.052 | 198.697 | 0.9867 | 0.9782–0.9981 | `llm/results/threads/main.stories42M.t4.json` |
| stories42M f32 T8 | 30 | B19 | C-nopause | tok/s | 195.159 | 197.274 | 0.9893 | 0.9820–1.0058 | `llm/results/threads/main.stories42M.t8.json` |
| synthetic_l3 q8 T1 | 30 | B19 | C-nopause | tok/s | 5314.86 | 6060.87 | 0.8769 | 0.8719–0.8807 | `llm/results/threads/main.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T4 | 30 | B19 | C-nopause | tok/s | 15342.3 | 17756.8 | 0.8640 | 0.8517–0.8849 | `llm/results/threads/main.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T8 | 30 | B19 | C-nopause | tok/s | 24640.2 | 15857 | 1.5539 | 1.3981–1.6409 | `llm/results/threads/main.synthetic_l3.q8.t8.json` |
| synthetic_l3 f32 T1 | 30 | B19 | C-nopause | tok/s | 3987.88 | 4092.52 | 0.9744 | 0.9619–0.9949 | `llm/results/threads/main.synthetic_l3.t1.json` |
| synthetic_l3 f32 T4 | 30 | B19 | C-nopause | tok/s | 11923.8 | 12532.6 | 0.9514 | 0.9123–0.9706 | `llm/results/threads/main.synthetic_l3.t4.json` |
| synthetic_l3 f32 T8 | 30 | B19 | C-nopause | tok/s | 14016 | 19809 | 0.7076 | 0.6917–0.7328 | `llm/results/threads/main.synthetic_l3.t8.json` |

## Shared math functions

Additional f32 runs use common math functions. Compare only within a run.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stories15M f32 T1 | 30 | B19 | C | tok/s | 380.428 | 385.009 | 0.9881 | 0.9771–1.0079 | `llm/results/threads/shared.stories15M.t1.json` |
| stories15M f32 T1 | 30 | Rust | C | tok/s | 389.757 | 385.009 | 1.0123 | 1.0035–1.0327 | `llm/results/threads/shared.stories15M.t1.json` |
| stories15M f32 T8 | 30 | B19 | C | tok/s | 782.971 | 795.989 | 0.9836 | 0.9746–0.9957 | `llm/results/threads/shared.stories15M.t8.json` |
| stories15M f32 T8 | 30 | Rust | C | tok/s | 790.39 | 795.989 | 0.9930 | 0.9826–1.0015 | `llm/results/threads/shared.stories15M.t8.json` |
| stories42M f32 T1 | 30 | B19 | C | tok/s | 125.656 | 127.524 | 0.9853 | 0.9766–0.9960 | `llm/results/threads/shared.stories42M.t1.json` |
| stories42M f32 T1 | 30 | Rust | C | tok/s | 127.825 | 127.524 | 1.0024 | 0.9929–1.0093 | `llm/results/threads/shared.stories42M.t1.json` |
| stories42M f32 T8 | 30 | B19 | C | tok/s | 180.397 | 182.513 | 0.9884 | 0.9771–1.0021 | `llm/results/threads/shared.stories42M.t8.json` |
| stories42M f32 T8 | 30 | Rust | C | tok/s | 181.382 | 182.513 | 0.9938 | 0.9882–1.0071 | `llm/results/threads/shared.stories42M.t8.json` |
| synthetic_l3 f32 T1 | 30 | B19 | C | tok/s | 4108.96 | 4248.75 | 0.9671 | 0.9535–0.9818 | `llm/results/threads/shared.synthetic_l3.t1.json` |
| synthetic_l3 f32 T1 | 30 | Rust | C | tok/s | 4233.14 | 4248.75 | 0.9963 | 0.9804–1.0141 | `llm/results/threads/shared.synthetic_l3.t1.json` |

## 2. Throughput at +16 bytes relative to +0

Loss is 100 × (1 − ratio). A negative loss means a gain. Slower counts rounds where +16 trails +0. Each pair ran in the same rounds. The allocator intercepts ordinary allocations from 256 bytes by default. Q8 has two models and three engines.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Loss | 95% loss interval | Slower | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stories15M q8 T1 | 30 | C+16 | C | tok/s | 1644.97 | 1648.89 | 0.9976 | 0.9785–1.0117 | 0.2% | -1.2% to 2.2% | 15/30 | `llm/results/threads/place8.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | Rust+16 | Rust | tok/s | 1338.63 | 1372.27 | 0.9755 | 0.9718–0.9966 | 2.5% | 0.3% to 2.8% | 23/30 | `llm/results/threads/place8.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | B19+16 | B19 | tok/s | 1478.9 | 1471.94 | 1.0047 | 0.9874–1.0296 | -0.5% | -3.0% to 1.3% | 11/30 | `llm/results/threads/place8.stories15M.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | C+16 | C | tok/s | 6004.29 | 6078.41 | 0.9878 | 0.9855–0.9906 | 1.2% | 0.9% to 1.4% | 29/30 | `llm/results/threads/place8.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | Rust+16 | Rust | tok/s | 4987.9 | 5087.56 | 0.9804 | 0.9742–0.9831 | 2.0% | 1.7% to 2.6% | 29/30 | `llm/results/threads/place8.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | B19+16 | B19 | tok/s | 5285.77 | 5342.64 | 0.9894 | 0.9867–0.9924 | 1.1% | 0.8% to 1.3% | 27/30 | `llm/results/threads/place8.synthetic_l3.q8.t1.json` |
| synthetic_l3 f32 T1 | 60 | C-16 | C-0 | tok/s | 3252.09 | 3887.01 | 0.8367 | 0.8276–0.8469 | 16.3% | 15.3% to 17.2% | 60/60 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | Rust-16 | Rust-0 | tok/s | 3283.01 | 3892.55 | 0.8434 | 0.8311–0.8554 | 15.7% | 14.5% to 16.9% | 60/60 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B19-16 | B19-0 | tok/s | 3141.66 | 3703.21 | 0.8484 | 0.8377–0.8608 | 15.2% | 13.9% to 16.2% | 60/60 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B22-16 | B22-0 | tok/s | 3171.26 | 3699.91 | 0.8571 | 0.8436–0.8709 | 14.3% | 12.9% to 15.6% | 59/60 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| stories15M f32 T1 | 30 | C-16 | C-0 | tok/s | 339.486 | 363.603 | 0.9337 | 0.9019–0.9512 | 6.6% | 4.9% to 9.8% | 30/30 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | Rust-16 | Rust-0 | tok/s | 334.966 | 369.078 | 0.9076 | 0.8824–0.9469 | 9.2% | 5.3% to 11.8% | 29/30 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | B19-16 | B19-0 | tok/s | 334.709 | 350.89 | 0.9539 | 0.9283–0.9847 | 4.6% | 1.5% to 7.2% | 29/30 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | B22-16 | B22-0 | tok/s | 335.51 | 349.286 | 0.9606 | 0.9329–0.9933 | 3.9% | 0.7% to 6.7% | 27/30 | `llm/results/placed/stories15M.s256.mix.json` |
| stories42M f32 T1 | 20 | C-16 | C-0 | tok/s | 111.488 | 114.892 | 0.9704 | 0.9473–1.0295 | 3.0% | -3.0% to 5.3% | 15/20 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | Rust-16 | Rust-0 | tok/s | 111.459 | 115.722 | 0.9632 | 0.9359–1.0316 | 3.7% | -3.2% to 6.4% | 18/20 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | B19-16 | B19-0 | tok/s | 110.753 | 113.043 | 0.9797 | 0.9494–1.0071 | 2.0% | -0.7% to 5.1% | 16/20 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | B22-16 | B22-0 | tok/s | 110.447 | 113.472 | 0.9733 | 0.9393–1.0371 | 2.7% | -3.7% to 6.1% | 15/20 | `llm/results/placed/stories42M.s128.mix.json` |

## Languages at the same offset

The suffix gives the page offset in bytes. Unsuffixed Q8 names mean +0.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stories15M q8 T1 | 30 | Rust | C | tok/s | 1372.27 | 1648.89 | 0.8322 | 0.8130–0.8376 | `llm/results/threads/place8.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | B19 | C | tok/s | 1471.94 | 1648.89 | 0.8927 | 0.8745–0.9028 | `llm/results/threads/place8.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | B19 | Rust | tok/s | 1471.94 | 1372.27 | 1.0726 | 1.0567–1.0962 | `llm/results/threads/place8.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | Rust+16 | C+16 | tok/s | 1338.63 | 1644.97 | 0.8138 | 0.8062–0.8291 | `llm/results/threads/place8.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | B19+16 | C+16 | tok/s | 1478.9 | 1644.97 | 0.8990 | 0.8867–0.9174 | `llm/results/threads/place8.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | B19+16 | Rust+16 | tok/s | 1478.9 | 1338.63 | 1.1048 | 1.0880–1.1183 | `llm/results/threads/place8.stories15M.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | Rust | C | tok/s | 5087.56 | 6078.41 | 0.8370 | 0.8338–0.8411 | `llm/results/threads/place8.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | B19 | C | tok/s | 5342.64 | 6078.41 | 0.8790 | 0.8772–0.8817 | `llm/results/threads/place8.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | B19 | Rust | tok/s | 5342.64 | 5087.56 | 1.0501 | 1.0458–1.0545 | `llm/results/threads/place8.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | Rust+16 | C+16 | tok/s | 4987.9 | 6004.29 | 0.8307 | 0.8274–0.8329 | `llm/results/threads/place8.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | B19+16 | C+16 | tok/s | 5285.77 | 6004.29 | 0.8803 | 0.8783–0.8832 | `llm/results/threads/place8.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | B19+16 | Rust+16 | tok/s | 5285.77 | 4987.9 | 1.0597 | 1.0573–1.0638 | `llm/results/threads/place8.synthetic_l3.q8.t1.json` |
| synthetic_l3 f32 T1 | 60 | Rust-0 | C-0 | tok/s | 3892.55 | 3887.01 | 1.0014 | 0.9852–1.0175 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B19-0 | C-0 | tok/s | 3703.21 | 3887.01 | 0.9527 | 0.9375–0.9666 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B19-0 | Rust-0 | tok/s | 3703.21 | 3892.55 | 0.9514 | 0.9374–0.9644 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B22-0 | C-0 | tok/s | 3699.91 | 3887.01 | 0.9519 | 0.9346–0.9664 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B22-0 | Rust-0 | tok/s | 3699.91 | 3892.55 | 0.9505 | 0.9346–0.9646 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | Rust-16 | C-16 | tok/s | 3283.01 | 3252.09 | 1.0095 | 0.9974–1.0222 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B19-16 | C-16 | tok/s | 3141.66 | 3252.09 | 0.9660 | 0.9550–0.9783 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B19-16 | Rust-16 | tok/s | 3141.66 | 3283.01 | 0.9569 | 0.9473–0.9689 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B22-16 | C-16 | tok/s | 3171.26 | 3252.09 | 0.9751 | 0.9571–0.9892 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B22-16 | Rust-16 | tok/s | 3171.26 | 3283.01 | 0.9660 | 0.9510–0.9781 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| stories15M f32 T1 | 30 | Rust-0 | C-0 | tok/s | 369.078 | 363.603 | 1.0151 | 0.9692–1.0265 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | B19-0 | C-0 | tok/s | 350.89 | 363.603 | 0.9650 | 0.9466–0.9774 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | B19-0 | Rust-0 | tok/s | 350.89 | 369.078 | 0.9507 | 0.9332–0.9937 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | B22-0 | C-0 | tok/s | 349.286 | 363.603 | 0.9606 | 0.9271–0.9822 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | B22-0 | Rust-0 | tok/s | 349.286 | 369.078 | 0.9464 | 0.9138–0.9889 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | Rust-16 | C-16 | tok/s | 334.966 | 339.486 | 0.9867 | 0.9662–1.0155 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | B19-16 | C-16 | tok/s | 334.709 | 339.486 | 0.9859 | 0.9571–1.0321 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | B19-16 | Rust-16 | tok/s | 334.709 | 334.966 | 0.9992 | 0.9686–1.0410 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | B22-16 | C-16 | tok/s | 335.51 | 339.486 | 0.9883 | 0.9618–1.0200 | `llm/results/placed/stories15M.s256.mix.json` |
| stories15M f32 T1 | 30 | B22-16 | Rust-16 | tok/s | 335.51 | 334.966 | 1.0016 | 0.9753–1.0302 | `llm/results/placed/stories15M.s256.mix.json` |
| stories42M f32 T1 | 20 | Rust-0 | C-0 | tok/s | 115.722 | 114.892 | 1.0072 | 0.9429–1.0406 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | B19-0 | C-0 | tok/s | 113.043 | 114.892 | 0.9839 | 0.9572–1.0301 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | B19-0 | Rust-0 | tok/s | 113.043 | 115.722 | 0.9768 | 0.9589–1.0287 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | B22-0 | C-0 | tok/s | 113.472 | 114.892 | 0.9876 | 0.9364–1.0523 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | B22-0 | Rust-0 | tok/s | 113.472 | 115.722 | 0.9806 | 0.9308–1.0587 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | Rust-16 | C-16 | tok/s | 111.459 | 111.488 | 0.9997 | 0.9536–1.0136 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | B19-16 | C-16 | tok/s | 110.753 | 111.488 | 0.9934 | 0.9702–1.0229 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | B19-16 | Rust-16 | tok/s | 110.753 | 111.459 | 0.9937 | 0.9800–1.0404 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | B22-16 | C-16 | tok/s | 110.447 | 111.488 | 0.9907 | 0.9660–1.0259 | `llm/results/placed/stories42M.s128.mix.json` |
| stories42M f32 T1 | 20 | B22-16 | Rust-16 | tok/s | 110.447 | 111.459 | 0.9909 | 0.9724–1.0451 | `llm/results/placed/stories42M.s128.mix.json` |

## Ordinary heap and aligned C

The direct tests are the two heap files and the synthetic mix. No paired heap data for 42M.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic_l3 f32 T1 | 60 | C-malloc | C-aligned_alloc | tok/s | 3207.15 | 3886.38 | 0.8252 | 0.8150–0.8362 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | Rust-default | C-aligned_alloc | tok/s | 3349.06 | 3886.38 | 0.8617 | 0.8502–0.8772 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | Rust-default | C-malloc | tok/s | 3349.06 | 3207.15 | 1.0442 | 1.0313–1.0608 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B19-default | C-aligned_alloc | tok/s | 3570.77 | 3886.38 | 0.9188 | 0.9074–0.9296 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B19-default | C-malloc | tok/s | 3570.77 | 3207.15 | 1.1134 | 1.0994–1.1271 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B22-default | C-aligned_alloc | tok/s | 3463.89 | 3886.38 | 0.8913 | 0.8789–0.9084 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B22-default | C-malloc | tok/s | 3463.89 | 3207.15 | 1.0801 | 1.0654–1.0980 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 30 | C-malloc | C-aligned | tok/s | 3390.9 | 4069.81 | 0.8332 | 0.8223–0.8475 | `llm/results/synthetic_l3.heap.json` |
| synthetic_l3 f32 T1 | 30 | Rust | C-aligned | tok/s | 3458.48 | 4069.81 | 0.8498 | 0.8371–0.8696 | `llm/results/synthetic_l3.heap.json` |
| synthetic_l3 f32 T1 | 30 | Rust | C-malloc | tok/s | 3458.48 | 3390.9 | 1.0199 | 1.0048–1.0436 | `llm/results/synthetic_l3.heap.json` |
| synthetic_l3 f32 T1 | 30 | Blood-0.0.19 | C-aligned | tok/s | 3789.69 | 4069.81 | 0.9312 | 0.9170–0.9450 | `llm/results/synthetic_l3.heap.json` |
| synthetic_l3 f32 T1 | 30 | Blood-0.0.19 | C-malloc | tok/s | 3789.69 | 3390.9 | 1.1176 | 1.0968–1.1329 | `llm/results/synthetic_l3.heap.json` |
| synthetic_l3 f32 T1 | 30 | Blood-0.0.22 | C-aligned | tok/s | 3647.31 | 4069.81 | 0.8962 | 0.8807–0.9087 | `llm/results/synthetic_l3.heap.json` |
| synthetic_l3 f32 T1 | 30 | Blood-0.0.22 | C-malloc | tok/s | 3647.31 | 3390.9 | 1.0756 | 1.0520–1.0904 | `llm/results/synthetic_l3.heap.json` |
| stories15M f32 T1 | 30 | C-malloc | C-aligned | tok/s | 355.594 | 381.017 | 0.9333 | 0.9212–0.9562 | `llm/results/stories15M.heap.json` |
| stories15M f32 T1 | 30 | Rust | C-aligned | tok/s | 358.716 | 381.017 | 0.9415 | 0.9295–0.9697 | `llm/results/stories15M.heap.json` |
| stories15M f32 T1 | 30 | Rust | C-malloc | tok/s | 358.716 | 355.594 | 1.0088 | 0.9917–1.0231 | `llm/results/stories15M.heap.json` |
| stories15M f32 T1 | 30 | Blood-0.0.19 | C-aligned | tok/s | 357.962 | 381.017 | 0.9395 | 0.9291–0.9708 | `llm/results/stories15M.heap.json` |
| stories15M f32 T1 | 30 | Blood-0.0.19 | C-malloc | tok/s | 357.962 | 355.594 | 1.0067 | 0.9933–1.0235 | `llm/results/stories15M.heap.json` |
| stories15M f32 T1 | 30 | Blood-0.0.22 | C-aligned | tok/s | 369.101 | 381.017 | 0.9687 | 0.9490–0.9891 | `llm/results/stories15M.heap.json` |
| stories15M f32 T1 | 30 | Blood-0.0.22 | C-malloc | tok/s | 369.101 | 355.594 | 1.0380 | 1.0123–1.0533 | `llm/results/stories15M.heap.json` |

## Earlier single-thread runs

In run2, default means aligned_alloc for C and default vectors for the others. Aligned and unaligned use a mapping threshold and starts of four and zero floats. Small vectors can escape that control. There is no ordinary malloc C arm alongside aligned_alloc in these files.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic_l3 f32 T1 | 30 | Rust | C | tok/s | 3516.63 | 4156.64 | 0.8460 | 0.8259–0.8648 | `llm/results/run2/synthetic_l3.default.json` |
| synthetic_l3 f32 T1 | 30 | Blood-0.0.19 | C | tok/s | 3777.45 | 4156.64 | 0.9088 | 0.8893–0.9248 | `llm/results/run2/synthetic_l3.default.json` |
| synthetic_l3 f32 T1 | 30 | Blood-0.0.22 | C | tok/s | 3717.21 | 4156.64 | 0.8943 | 0.8638–0.9155 | `llm/results/run2/synthetic_l3.default.json` |
| synthetic_l3 f32 T1 | 30 | Rust | C | tok/s | 3817.18 | 3879.09 | 0.9840 | 0.9597–1.0070 | `llm/results/run2/synthetic_l3.aligned.json` |
| synthetic_l3 f32 T1 | 30 | Blood-0.0.19 | C | tok/s | 3463.37 | 3879.09 | 0.8928 | 0.8706–0.9038 | `llm/results/run2/synthetic_l3.aligned.json` |
| synthetic_l3 f32 T1 | 30 | Blood-0.0.22 | C | tok/s | 3662.76 | 3879.09 | 0.9442 | 0.9128–0.9603 | `llm/results/run2/synthetic_l3.aligned.json` |
| synthetic_l3 f32 T1 | 30 | Rust | C | tok/s | 3448.22 | 3439.83 | 1.0024 | 0.9863–1.0203 | `llm/results/run2/synthetic_l3.unaligned.json` |
| synthetic_l3 f32 T1 | 30 | Blood-0.0.19 | C | tok/s | 3476.16 | 3439.83 | 1.0106 | 0.9927–1.0258 | `llm/results/run2/synthetic_l3.unaligned.json` |
| synthetic_l3 f32 T1 | 30 | Blood-0.0.22 | C | tok/s | 3367.2 | 3439.83 | 0.9789 | 0.9588–0.9927 | `llm/results/run2/synthetic_l3.unaligned.json` |
| stories15M f32 T1 | 30 | Rust | C | tok/s | 360.221 | 379.191 | 0.9500 | 0.9395–0.9616 | `llm/results/run2/stories15M.default.json` |
| stories15M f32 T1 | 30 | Blood-0.0.19 | C | tok/s | 361.231 | 379.191 | 0.9526 | 0.9433–0.9666 | `llm/results/run2/stories15M.default.json` |
| stories15M f32 T1 | 30 | Blood-0.0.22 | C | tok/s | 368.614 | 379.191 | 0.9721 | 0.9599–0.9909 | `llm/results/run2/stories15M.default.json` |
| stories15M f32 T1 | 30 | Rust | C | tok/s | 381.749 | 373.981 | 1.0208 | 0.9822–1.0341 | `llm/results/run2/stories15M.aligned.json` |
| stories15M f32 T1 | 30 | Blood-0.0.19 | C | tok/s | 355.816 | 373.981 | 0.9514 | 0.9330–0.9826 | `llm/results/run2/stories15M.aligned.json` |
| stories15M f32 T1 | 30 | Blood-0.0.22 | C | tok/s | 367.555 | 373.981 | 0.9828 | 0.9602–1.0032 | `llm/results/run2/stories15M.aligned.json` |
| stories15M f32 T1 | 30 | Rust | C | tok/s | 333.346 | 330.645 | 1.0082 | 0.9946–1.0192 | `llm/results/run2/stories15M.unaligned.json` |
| stories15M f32 T1 | 30 | Blood-0.0.19 | C | tok/s | 337.359 | 330.645 | 1.0203 | 1.0112–1.0301 | `llm/results/run2/stories15M.unaligned.json` |
| stories15M f32 T1 | 30 | Blood-0.0.22 | C | tok/s | 328.335 | 330.645 | 0.9930 | 0.9867–1.0057 | `llm/results/run2/stories15M.unaligned.json` |
| stories42M f32 T1 | 30 | Rust | C | tok/s | 119.452 | 123.825 | 0.9647 | 0.9315–0.9842 | `llm/results/run2/stories42M.default.json` |
| stories42M f32 T1 | 30 | Blood-0.0.19 | C | tok/s | 123.281 | 123.825 | 0.9956 | 0.9662–1.0134 | `llm/results/run2/stories42M.default.json` |
| stories42M f32 T1 | 30 | Blood-0.0.22 | C | tok/s | 119.136 | 123.825 | 0.9621 | 0.9422–0.9950 | `llm/results/run2/stories42M.default.json` |
| stories42M f32 T1 | 30 | Rust | C | tok/s | 125.434 | 122.763 | 1.0218 | 1.0133–1.0395 | `llm/results/run2/stories42M.aligned.json` |
| stories42M f32 T1 | 30 | Blood-0.0.19 | C | tok/s | 121.834 | 122.763 | 0.9924 | 0.9867–1.0097 | `llm/results/run2/stories42M.aligned.json` |
| stories42M f32 T1 | 30 | Blood-0.0.22 | C | tok/s | 121.322 | 122.763 | 0.9883 | 0.9811–1.0064 | `llm/results/run2/stories42M.aligned.json` |
| stories42M f32 T1 | 30 | Rust | C | tok/s | 121.967 | 125.168 | 0.9744 | 0.9604–0.9851 | `llm/results/run2/stories42M.unaligned.json` |
| stories42M f32 T1 | 30 | Blood-0.0.19 | C | tok/s | 120.032 | 125.168 | 0.9590 | 0.9461–0.9715 | `llm/results/run2/stories42M.unaligned.json` |
| stories42M f32 T1 | 30 | Blood-0.0.22 | C | tok/s | 122.567 | 125.168 | 0.9792 | 0.9620–0.9874 | `llm/results/run2/stories42M.unaligned.json` |

## Other offsets in the same rounds

The reference is +0 in the same implementation.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic_l3 f32 T1 | 60 | C-32 | C-0 | tok/s | 3902.36 | 3887.01 | 1.0039 | 0.9924–1.0161 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B22-32 | B22-0 | tok/s | 3730.57 | 3699.91 | 1.0083 | 0.9968–1.0239 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | C-stag | C-0 | tok/s | 3883.17 | 3887.01 | 0.9990 | 0.9882–1.0117 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | Rust-stag | Rust-0 | tok/s | 3945.28 | 3892.55 | 1.0135 | 0.9995–1.0296 | `llm/results/placed/synthetic_l3.s256.mix.json` |
| synthetic_l3 f32 T1 | 60 | B22-stag | B22-0 | tok/s | 3711.57 | 3699.91 | 1.0032 | 0.9925–1.0216 | `llm/results/placed/synthetic_l3.s256.mix.json` |

## Separate placement and rewrite runs

These are within-file comparisons only. Files at different offsets have independent rounds. The names in the axpy and offsets files identify the individual variants.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic_l3 f32 T1 | 12 | Rust | C | tok/s | 3949.8 | 4019.37 | 0.9827 | 0.9557–0.9984 | `llm/results/placed/quick.synthetic_l3.off0.json` |
| synthetic_l3 f32 T1 | 12 | Blood-0.0.19 | C | tok/s | 3844.31 | 4019.37 | 0.9564 | 0.9135–0.9829 | `llm/results/placed/quick.synthetic_l3.off0.json` |
| synthetic_l3 f32 T1 | 12 | Blood-0.0.22 | C | tok/s | 3757.53 | 4019.37 | 0.9349 | 0.9095–0.9794 | `llm/results/placed/quick.synthetic_l3.off0.json` |
| synthetic_l3 f32 T1 | 12 | Rust | C | tok/s | 3305.41 | 3283.43 | 1.0067 | 0.9770–1.0425 | `llm/results/placed/quick.synthetic_l3.off16.json` |
| synthetic_l3 f32 T1 | 12 | Blood-0.0.19 | C | tok/s | 3126.75 | 3283.43 | 0.9523 | 0.9282–0.9839 | `llm/results/placed/quick.synthetic_l3.off16.json` |
| synthetic_l3 f32 T1 | 12 | Blood-0.0.22 | C | tok/s | 3203.76 | 3283.43 | 0.9757 | 0.9326–1.0016 | `llm/results/placed/quick.synthetic_l3.off16.json` |
| synthetic_l3 f32 T1 | 60 | C-malloc | C | tok/s | 3072.04 | 3702.58 | 0.8297 | 0.8187–0.8538 | `llm/results/placed/synthetic_l3.s256.axpy.json` |
| synthetic_l3 f32 T1 | 60 | Rust | C | tok/s | 3688.3 | 3702.58 | 0.9961 | 0.9636–1.0176 | `llm/results/placed/synthetic_l3.s256.axpy.json` |
| synthetic_l3 f32 T1 | 60 | B19 | C | tok/s | 3506.18 | 3702.58 | 0.9470 | 0.9331–0.9766 | `llm/results/placed/synthetic_l3.s256.axpy.json` |
| synthetic_l3 f32 T1 | 60 | B19-axpy | C | tok/s | 3574.45 | 3702.58 | 0.9654 | 0.9470–0.9876 | `llm/results/placed/synthetic_l3.s256.axpy.json` |
| synthetic_l3 f32 T1 | 60 | B22 | C | tok/s | 3375.71 | 3702.58 | 0.9117 | 0.8988–0.9464 | `llm/results/placed/synthetic_l3.s256.axpy.json` |
| synthetic_l3 f32 T1 | 60 | B22-axpy | C | tok/s | 3542.17 | 3702.58 | 0.9567 | 0.9438–0.9858 | `llm/results/placed/synthetic_l3.s256.axpy.json` |
| synthetic_l3 f32 T1 | 60 | B22-axpy-default | C | tok/s | 3297.03 | 3702.58 | 0.8905 | 0.8738–0.9219 | `llm/results/placed/synthetic_l3.s256.axpy.json` |
| synthetic_l3 f32 T1 | 60 | B22-axpy-16 | C-16 | tok/s | 3035.53 | 3044.37 | 0.9971 | 0.9665–1.0200 | `llm/results/placed/synthetic_l3.s256.axpy.json` |
| synthetic_l3 f32 T1 | 60 | C-16 | C-16 | tok/s | 3044.37 | 3044.37 | 1.0000 | 1.0000–1.0000 | `llm/results/placed/synthetic_l3.s256.axpy.json` |
| synthetic_l3 f32 T1 | 60 | Rust | C | tok/s | 3924.36 | 3876.9 | 1.0122 | 0.9992–1.0246 | `llm/results/placed/synthetic_l3.s256.off0.st0.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.19 | C | tok/s | 3639.05 | 3876.9 | 0.9386 | 0.9301–0.9521 | `llm/results/placed/synthetic_l3.s256.off0.st0.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.22 | C | tok/s | 3659.71 | 3876.9 | 0.9440 | 0.9354–0.9590 | `llm/results/placed/synthetic_l3.s256.off0.st0.json` |
| synthetic_l3 f32 T1 | 60 | Rust | C | tok/s | 3562.56 | 3552.33 | 1.0029 | 0.9916–1.0180 | `llm/results/placed/synthetic_l3.s256.off0.st64.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.19 | C | tok/s | 3350.46 | 3552.33 | 0.9432 | 0.9307–0.9568 | `llm/results/placed/synthetic_l3.s256.off0.st64.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.22 | C | tok/s | 3342.48 | 3552.33 | 0.9409 | 0.9277–0.9536 | `llm/results/placed/synthetic_l3.s256.off0.st64.json` |
| synthetic_l3 f32 T1 | 60 | Rust | C | tok/s | 3245.11 | 3208.82 | 1.0113 | 1.0000–1.0302 | `llm/results/placed/synthetic_l3.s256.off16.st0.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.19 | C | tok/s | 3113.68 | 3208.82 | 0.9703 | 0.9558–0.9838 | `llm/results/placed/synthetic_l3.s256.off16.st0.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.22 | C | tok/s | 3153.43 | 3208.82 | 0.9827 | 0.9725–0.9971 | `llm/results/placed/synthetic_l3.s256.off16.st0.json` |
| synthetic_l3 f32 T1 | 60 | Rust | C | tok/s | 3838.48 | 3782.53 | 1.0148 | 0.9976–1.0302 | `llm/results/placed/synthetic_l3.s256.off32.st0.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.19 | C | tok/s | 3656.83 | 3782.53 | 0.9668 | 0.9490–0.9793 | `llm/results/placed/synthetic_l3.s256.off32.st0.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.22 | C | tok/s | 3662.31 | 3782.53 | 0.9682 | 0.9511–0.9811 | `llm/results/placed/synthetic_l3.s256.off32.st0.json` |
| synthetic_l3 f32 T1 | 60 | Rust | C | tok/s | 3646.7 | 3622.53 | 1.0067 | 0.9892–1.0266 | `llm/results/placed/synthetic_l3.s256.off32.st64.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.19 | C | tok/s | 3527.08 | 3622.53 | 0.9736 | 0.9519–0.9901 | `llm/results/placed/synthetic_l3.s256.off32.st64.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.22 | C | tok/s | 3500.01 | 3622.53 | 0.9662 | 0.9468–0.9926 | `llm/results/placed/synthetic_l3.s256.off32.st64.json` |
| synthetic_l3 f32 T1 | 60 | Rust | C | tok/s | 3001.05 | 2889.42 | 1.0386 | 1.0237–1.0563 | `llm/results/placed/synthetic_l3.s256.off48.st0.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.19 | C | tok/s | 2884.94 | 2889.42 | 0.9985 | 0.9841–1.0087 | `llm/results/placed/synthetic_l3.s256.off48.st0.json` |
| synthetic_l3 f32 T1 | 60 | Blood-0.0.22 | C | tok/s | 2892.98 | 2889.42 | 1.0012 | 0.9853–1.0113 | `llm/results/placed/synthetic_l3.s256.off48.st0.json` |
| synthetic_l3 f32 T1 | 60 | Rust | C | tok/s | 3833.65 | 3795.58 | 1.0100 | 0.9971–1.0182 | `llm/results/placed/synthetic_l3.s256.offsets.json` |
| synthetic_l3 f32 T1 | 60 | B19 | C | tok/s | 3626.5 | 3795.58 | 0.9555 | 0.9442–0.9641 | `llm/results/placed/synthetic_l3.s256.offsets.json` |
| synthetic_l3 f32 T1 | 60 | B19-matmul | C | tok/s | 3591 | 3795.58 | 0.9461 | 0.9352–0.9605 | `llm/results/placed/synthetic_l3.s256.offsets.json` |
| synthetic_l3 f32 T1 | 60 | B19-both | C | tok/s | 3616.99 | 3795.58 | 0.9529 | 0.9411–0.9655 | `llm/results/placed/synthetic_l3.s256.offsets.json` |
| synthetic_l3 f32 T1 | 60 | B22 | C | tok/s | 3638.57 | 3795.58 | 0.9586 | 0.9467–0.9663 | `llm/results/placed/synthetic_l3.s256.offsets.json` |
| synthetic_l3 f32 T1 | 60 | B22-matmul | C | tok/s | 3628.25 | 3795.58 | 0.9559 | 0.9420–0.9691 | `llm/results/placed/synthetic_l3.s256.offsets.json` |
| synthetic_l3 f32 T1 | 60 | B22-both | C | tok/s | 3639.99 | 3795.58 | 0.9590 | 0.9441–0.9679 | `llm/results/placed/synthetic_l3.s256.offsets.json` |
| synthetic_l3 f32 T1 | 60 | B22-both-again | C | tok/s | 3660.88 | 3795.58 | 0.9645 | 0.9500–0.9719 | `llm/results/placed/synthetic_l3.s256.offsets.json` |

## Placement in the standalone matrix test

The same byte offset applies to both inputs. N counts processes. Sweep 0 times the +0 pair first in each process. Sweep 1 changes the order. Compare the two before inferring an alignment effect.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mv-L3b C sweep 0 | 12 | 16 B | 0 B | ns | 226154 | 422212 | 1.8669 | 1.5981–1.9792 | `suites/alignment/results/grid.json` |
| mv-L3b C sweep 0 | 12 | 32 B | 0 B | ns | 208653 | 422212 | 2.0235 | 1.7606–2.1974 | `suites/alignment/results/grid.json` |
| mv-L3b C sweep 0 | 12 | 48 B | 0 B | ns | 237673 | 422212 | 1.7764 | 1.5206–1.8970 | `suites/alignment/results/grid.json` |
| mv-L3b C sweep 1 | 12 | 16 B | 0 B | ns | 239206 | 214154 | 0.8953 | 0.8446–1.0386 | `suites/alignment/results/grid.json` |
| mv-L3b C sweep 1 | 12 | 32 B | 0 B | ns | 210803 | 214154 | 1.0159 | 0.9472–1.1854 | `suites/alignment/results/grid.json` |
| mv-L3b C sweep 1 | 12 | 48 B | 0 B | ns | 247998 | 214154 | 0.8635 | 0.8146–0.9649 | `suites/alignment/results/grid.json` |
| mv-L3b Rust sweep 0 | 12 | 16 B | 0 B | ns | 233340 | 429308 | 1.8398 | 1.6521–2.0152 | `suites/alignment/results/grid.json` |
| mv-L3b Rust sweep 0 | 12 | 32 B | 0 B | ns | 198542 | 429308 | 2.1623 | 1.8812–2.3861 | `suites/alignment/results/grid.json` |
| mv-L3b Rust sweep 0 | 12 | 48 B | 0 B | ns | 238859 | 429308 | 1.7973 | 1.5758–1.9934 | `suites/alignment/results/grid.json` |
| mv-L3b Rust sweep 1 | 12 | 16 B | 0 B | ns | 241312 | 200668 | 0.8316 | 0.8141–0.8807 | `suites/alignment/results/grid.json` |
| mv-L3b Rust sweep 1 | 12 | 32 B | 0 B | ns | 194500 | 200668 | 1.0317 | 0.9992–1.1045 | `suites/alignment/results/grid.json` |
| mv-L3b Rust sweep 1 | 12 | 48 B | 0 B | ns | 236320 | 200668 | 0.8491 | 0.8011–0.8987 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.19 sweep 0 | 12 | 16 B | 0 B | ns | 241476 | 369453 | 1.5300 | 1.2679–1.6364 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.19 sweep 0 | 12 | 32 B | 0 B | ns | 201838 | 369453 | 1.8304 | 1.5608–1.9477 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.19 sweep 0 | 12 | 48 B | 0 B | ns | 245044 | 369453 | 1.5077 | 1.2437–1.6222 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.19 sweep 1 | 12 | 16 B | 0 B | ns | 246270 | 205445 | 0.8342 | 0.7968–0.8851 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.19 sweep 1 | 12 | 32 B | 0 B | ns | 202790 | 205445 | 1.0131 | 0.8119–1.0781 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.19 sweep 1 | 12 | 48 B | 0 B | ns | 243906 | 205445 | 0.8423 | 0.6729–0.8964 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.22 sweep 0 | 12 | 16 B | 0 B | ns | 240690 | 340652 | 1.4153 | 1.1283–1.5580 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.22 sweep 0 | 12 | 32 B | 0 B | ns | 199846 | 340652 | 1.7046 | 1.4078–1.8838 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.22 sweep 0 | 12 | 48 B | 0 B | ns | 233466 | 340652 | 1.4591 | 1.2190–1.5848 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.22 sweep 1 | 12 | 16 B | 0 B | ns | 230600 | 195474 | 0.8477 | 0.7922–0.8920 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.22 sweep 1 | 12 | 32 B | 0 B | ns | 190565 | 195474 | 1.0258 | 0.9797–1.0781 | `suites/alignment/results/grid.json` |
| mv-L3b Blood-0.0.22 sweep 1 | 12 | 48 B | 0 B | ns | 232810 | 195474 | 0.8396 | 0.7778–0.8986 | `suites/alignment/results/grid.json` |

## Instrumented phases

Speed ratios use the inverse of elapsed time. The phase file has no model or step metadata.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| matrix | 60 | Rust | C | ms | 56.6397 | 57.024 | 1.0068 | 0.9920–1.0284 | `llm/results/placed/phases.json` |
| matrix | 60 | B19 | C | ms | 56.0811 | 57.024 | 1.0168 | 0.9990–1.0347 | `llm/results/placed/phases.json` |
| matrix | 60 | B19-axpy | C | ms | 56.5917 | 57.024 | 1.0076 | 0.9964–1.0338 | `llm/results/placed/phases.json` |
| matrix | 60 | B19-both | C | ms | 56.2512 | 57.024 | 1.0137 | 1.0029–1.0380 | `llm/results/placed/phases.json` |
| matrix | 60 | B22 | C | ms | 56.5468 | 57.024 | 1.0084 | 0.9934–1.0370 | `llm/results/placed/phases.json` |
| matrix | 60 | B22-axpy | C | ms | 56.5223 | 57.024 | 1.0089 | 0.9912–1.0318 | `llm/results/placed/phases.json` |
| matrix | 60 | B22-both | C | ms | 56.1867 | 57.024 | 1.0149 | 1.0026–1.0398 | `llm/results/placed/phases.json` |
| attention | 60 | Rust | C | ms | 7.45218 | 7.37071 | 0.9891 | 0.9762–1.0064 | `llm/results/placed/phases.json` |
| attention | 60 | B19 | C | ms | 10.0515 | 7.37071 | 0.7333 | 0.7260–0.7466 | `llm/results/placed/phases.json` |
| attention | 60 | B19-axpy | C | ms | 8.7394 | 7.37071 | 0.8434 | 0.8282–0.8633 | `llm/results/placed/phases.json` |
| attention | 60 | B19-both | C | ms | 8.55198 | 7.37071 | 0.8619 | 0.8501–0.8829 | `llm/results/placed/phases.json` |
| attention | 60 | B22 | C | ms | 10.0507 | 7.37071 | 0.7334 | 0.7245–0.7506 | `llm/results/placed/phases.json` |
| attention | 60 | B22-axpy | C | ms | 8.80386 | 7.37071 | 0.8372 | 0.8247–0.8589 | `llm/results/placed/phases.json` |
| attention | 60 | B22-both | C | ms | 8.24226 | 7.37071 | 0.8943 | 0.8835–0.9146 | `llm/results/placed/phases.json` |
| rest | 60 | Rust | C | ms | 2.43438 | 2.33519 | 0.9593 | 0.9453–0.9714 | `llm/results/placed/phases.json` |
| rest | 60 | B19 | C | ms | 2.38712 | 2.33519 | 0.9782 | 0.9651–0.9854 | `llm/results/placed/phases.json` |
| rest | 60 | B19-axpy | C | ms | 2.53205 | 2.33519 | 0.9223 | 0.9070–0.9301 | `llm/results/placed/phases.json` |
| rest | 60 | B19-both | C | ms | 2.44821 | 2.33519 | 0.9538 | 0.9369–0.9629 | `llm/results/placed/phases.json` |
| rest | 60 | B22 | C | ms | 2.40337 | 2.33519 | 0.9716 | 0.9477–0.9801 | `llm/results/placed/phases.json` |
| rest | 60 | B22-axpy | C | ms | 2.45988 | 2.33519 | 0.9493 | 0.9312–0.9591 | `llm/results/placed/phases.json` |
| rest | 60 | B22-both | C | ms | 2.43407 | 2.33519 | 0.9594 | 0.9446–0.9678 | `llm/results/placed/phases.json` |
| total | 60 | Rust | C | ms | 66.4219 | 66.7248 | 1.0046 | 0.9900–1.0256 | `llm/results/placed/phases.json` |
| total | 60 | B19 | C | ms | 70.1194 | 66.7248 | 0.9516 | 0.9400–0.9689 | `llm/results/placed/phases.json` |
| total | 60 | B19-axpy | C | ms | 69.2023 | 66.7248 | 0.9642 | 0.9510–0.9861 | `llm/results/placed/phases.json` |
| total | 60 | B19-both | C | ms | 68.5396 | 66.7248 | 0.9735 | 0.9617–0.9943 | `llm/results/placed/phases.json` |
| total | 60 | B22 | C | ms | 70.4199 | 66.7248 | 0.9475 | 0.9329–0.9708 | `llm/results/placed/phases.json` |
| total | 60 | B22-axpy | C | ms | 69.2791 | 66.7248 | 0.9631 | 0.9499–0.9850 | `llm/results/placed/phases.json` |
| total | 60 | B22-both | C | ms | 68.1521 | 66.7248 | 0.9791 | 0.9664–0.9994 | `llm/results/placed/phases.json` |

## 3. Q8 variants against pool C

Tokens compares the generated IDs with C. A different sequence changes the subsequent inputs. B19 uses eight blocks together. The one-block versions use vector reduction (block), scalar wrapping additions (scalar) or checked additions (checked).

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Tokens | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stories15M q8 T1 | 30 | C-lanes | C | tok/s | 1604.48 | 1638.88 | 0.9790 | 0.9625–0.9950 | DIFFER | `llm/results/threads/kernels.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | C-maddubs | C | tok/s | 1780.49 | 1638.88 | 1.0864 | 1.0581–1.1072 | same | `llm/results/threads/kernels.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | C-omp | C | tok/s | 1655.1 | 1638.88 | 1.0099 | 0.9946–1.0188 | same | `llm/results/threads/kernels.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | Rust | C | tok/s | 1375.66 | 1638.88 | 0.8394 | 0.8262–0.8499 | same | `llm/results/threads/kernels.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | B19 | C | tok/s | 1475.29 | 1638.88 | 0.9002 | 0.8875–0.9170 | same | `llm/results/threads/kernels.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | B19-block | C | tok/s | 1075.72 | 1638.88 | 0.6564 | 0.6467–0.6655 | DIFFER | `llm/results/threads/kernels.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | B19-scalar | C | tok/s | 1221.98 | 1638.88 | 0.7456 | 0.7348–0.7579 | DIFFER | `llm/results/threads/kernels.stories15M.q8.t1.json` |
| stories15M q8 T1 | 30 | B19-checked | C | tok/s | 834.745 | 1638.88 | 0.5093 | 0.5027–0.5169 | DIFFER | `llm/results/threads/kernels.stories15M.q8.t1.json` |
| stories15M q8 T4 | 30 | C-lanes | C | tok/s | 5569.68 | 5752.7 | 0.9682 | 0.9608–0.9913 | DIFFER | `llm/results/threads/kernels.stories15M.q8.t4.json` |
| stories15M q8 T4 | 30 | C-maddubs | C | tok/s | 6377.7 | 5752.7 | 1.1086 | 1.0948–1.1327 | same | `llm/results/threads/kernels.stories15M.q8.t4.json` |
| stories15M q8 T4 | 30 | C-omp | C | tok/s | 5169.99 | 5752.7 | 0.8987 | 0.8888–0.9193 | same | `llm/results/threads/kernels.stories15M.q8.t4.json` |
| stories15M q8 T4 | 30 | Rust | C | tok/s | 4738.23 | 5752.7 | 0.8237 | 0.8119–0.8400 | same | `llm/results/threads/kernels.stories15M.q8.t4.json` |
| stories15M q8 T4 | 30 | B19 | C | tok/s | 5067.64 | 5752.7 | 0.8809 | 0.8682–0.9001 | same | `llm/results/threads/kernels.stories15M.q8.t4.json` |
| stories15M q8 T4 | 30 | B19-block | C | tok/s | 3662.91 | 5752.7 | 0.6367 | 0.6297–0.6528 | DIFFER | `llm/results/threads/kernels.stories15M.q8.t4.json` |
| stories15M q8 T4 | 30 | B19-scalar | C | tok/s | 4195.13 | 5752.7 | 0.7292 | 0.7113–0.7470 | DIFFER | `llm/results/threads/kernels.stories15M.q8.t4.json` |
| stories15M q8 T4 | 30 | B19-checked | C | tok/s | 2902.65 | 5752.7 | 0.5046 | 0.4903–0.5166 | DIFFER | `llm/results/threads/kernels.stories15M.q8.t4.json` |
| stories42M q8 T1 | 30 | C-lanes | C | tok/s | 400.549 | 414.02 | 0.9675 | 0.9486–1.0037 | DIFFER | `llm/results/threads/kernels.stories42M.q8.t1.json` |
| stories42M q8 T1 | 30 | C-maddubs | C | tok/s | 428.826 | 414.02 | 1.0358 | 0.9988–1.0649 | same | `llm/results/threads/kernels.stories42M.q8.t1.json` |
| stories42M q8 T1 | 30 | C-omp | C | tok/s | 410.538 | 414.02 | 0.9916 | 0.9613–1.0238 | same | `llm/results/threads/kernels.stories42M.q8.t1.json` |
| stories42M q8 T1 | 30 | Rust | C | tok/s | 378.221 | 414.02 | 0.9135 | 0.8850–0.9397 | same | `llm/results/threads/kernels.stories42M.q8.t1.json` |
| stories42M q8 T1 | 30 | B19 | C | tok/s | 393.419 | 414.02 | 0.9502 | 0.9190–0.9856 | same | `llm/results/threads/kernels.stories42M.q8.t1.json` |
| stories42M q8 T1 | 30 | B19-block | C | tok/s | 321.974 | 414.02 | 0.7777 | 0.7556–0.8189 | DIFFER | `llm/results/threads/kernels.stories42M.q8.t1.json` |
| stories42M q8 T1 | 30 | B19-scalar | C | tok/s | 349.851 | 414.02 | 0.8450 | 0.8241–0.8786 | DIFFER | `llm/results/threads/kernels.stories42M.q8.t1.json` |
| stories42M q8 T1 | 30 | B19-checked | C | tok/s | 269.474 | 414.02 | 0.6509 | 0.6377–0.6740 | DIFFER | `llm/results/threads/kernels.stories42M.q8.t1.json` |
| stories42M q8 T4 | 30 | C-lanes | C | tok/s | 1092.65 | 1105.1 | 0.9887 | 0.9607–1.0153 | DIFFER | `llm/results/threads/kernels.stories42M.q8.t4.json` |
| stories42M q8 T4 | 30 | C-maddubs | C | tok/s | 1105.79 | 1105.1 | 1.0006 | 0.9863–1.0347 | same | `llm/results/threads/kernels.stories42M.q8.t4.json` |
| stories42M q8 T4 | 30 | C-omp | C | tok/s | 1071.19 | 1105.1 | 0.9693 | 0.9432–0.9981 | same | `llm/results/threads/kernels.stories42M.q8.t4.json` |
| stories42M q8 T4 | 30 | Rust | C | tok/s | 1065.18 | 1105.1 | 0.9639 | 0.9388–0.9941 | same | `llm/results/threads/kernels.stories42M.q8.t4.json` |
| stories42M q8 T4 | 30 | B19 | C | tok/s | 1067.44 | 1105.1 | 0.9659 | 0.9366–0.9881 | same | `llm/results/threads/kernels.stories42M.q8.t4.json` |
| stories42M q8 T4 | 30 | B19-block | C | tok/s | 1024.45 | 1105.1 | 0.9270 | 0.8858–0.9462 | DIFFER | `llm/results/threads/kernels.stories42M.q8.t4.json` |
| stories42M q8 T4 | 30 | B19-scalar | C | tok/s | 998.139 | 1105.1 | 0.9032 | 0.8747–0.9533 | DIFFER | `llm/results/threads/kernels.stories42M.q8.t4.json` |
| stories42M q8 T4 | 30 | B19-checked | C | tok/s | 949.078 | 1105.1 | 0.8588 | 0.8455–0.8765 | DIFFER | `llm/results/threads/kernels.stories42M.q8.t4.json` |
| synthetic_l3 q8 T1 | 30 | C-lanes | C | tok/s | 5796.55 | 6086 | 0.9524 | 0.9469–0.9570 | same | `llm/results/threads/kernels.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | C-maddubs | C | tok/s | 6632.95 | 6086 | 1.0899 | 1.0832–1.0966 | same | `llm/results/threads/kernels.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | C-omp | C | tok/s | 6104.72 | 6086 | 1.0031 | 0.9905–1.0078 | same | `llm/results/threads/kernels.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | Rust | C | tok/s | 5079.94 | 6086 | 0.8347 | 0.8294–0.8415 | same | `llm/results/threads/kernels.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | B19 | C | tok/s | 5332.69 | 6086 | 0.8762 | 0.8727–0.8827 | same | `llm/results/threads/kernels.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | B19-block | C | tok/s | 3867.57 | 6086 | 0.6355 | 0.6339–0.6389 | same | `llm/results/threads/kernels.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | B19-scalar | C | tok/s | 4435.14 | 6086 | 0.7287 | 0.7262–0.7323 | same | `llm/results/threads/kernels.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T1 | 30 | B19-checked | C | tok/s | 3099.13 | 6086 | 0.5092 | 0.5076–0.5118 | same | `llm/results/threads/kernels.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T4 | 30 | C-lanes | C | tok/s | 17086.3 | 17858.9 | 0.9567 | 0.9153–0.9755 | same | `llm/results/threads/kernels.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T4 | 30 | C-maddubs | C | tok/s | 19082.4 | 17858.9 | 1.0685 | 1.0039–1.0996 | same | `llm/results/threads/kernels.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T4 | 30 | C-omp | C | tok/s | 15508.5 | 17858.9 | 0.8684 | 0.8188–0.8845 | same | `llm/results/threads/kernels.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T4 | 30 | Rust | C | tok/s | 14991.6 | 17858.9 | 0.8394 | 0.7878–0.8578 | same | `llm/results/threads/kernels.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T4 | 30 | B19 | C | tok/s | 15580.6 | 17858.9 | 0.8724 | 0.8577–0.8879 | same | `llm/results/threads/kernels.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T4 | 30 | B19-block | C | tok/s | 11906.5 | 17858.9 | 0.6667 | 0.6584–0.6785 | same | `llm/results/threads/kernels.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T4 | 30 | B19-scalar | C | tok/s | 13313.6 | 17858.9 | 0.7455 | 0.7103–0.7601 | same | `llm/results/threads/kernels.synthetic_l3.q8.t4.json` |
| synthetic_l3 q8 T4 | 30 | B19-checked | C | tok/s | 9672.52 | 17858.9 | 0.5416 | 0.5400–0.5518 | same | `llm/results/threads/kernels.synthetic_l3.q8.t4.json` |

## B19 against the alternative C integer kernel

Both use the C reference tokens.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stories15M q8 T1 | 30 | B19 | C-maddubs | tok/s | 1475.29 | 1780.49 | 0.8286 | 0.8118–0.8547 | `llm/results/threads/kernels.stories15M.q8.t1.json` |
| stories15M q8 T4 | 30 | B19 | C-maddubs | tok/s | 5067.64 | 6377.7 | 0.7946 | 0.7788–0.8032 | `llm/results/threads/kernels.stories15M.q8.t4.json` |
| stories42M q8 T1 | 30 | B19 | C-maddubs | tok/s | 393.419 | 428.826 | 0.9174 | 0.8909–0.9556 | `llm/results/threads/kernels.stories42M.q8.t1.json` |
| stories42M q8 T4 | 30 | B19 | C-maddubs | tok/s | 1067.44 | 1105.79 | 0.9653 | 0.9238–0.9785 | `llm/results/threads/kernels.stories42M.q8.t4.json` |
| synthetic_l3 q8 T1 | 30 | B19 | C-maddubs | tok/s | 5332.69 | 6632.95 | 0.8040 | 0.7987–0.8109 | `llm/results/threads/kernels.synthetic_l3.q8.t1.json` |
| synthetic_l3 q8 T4 | 30 | B19 | C-maddubs | tok/s | 15580.6 | 19082.4 | 0.8165 | 0.7971–0.8724 | `llm/results/threads/kernels.synthetic_l3.q8.t4.json` |

## 4. Memory measurements

Only minor faults survive by round. Here the ratio is engine faults / C faults. These counts do not measure resident bytes. bench.py kept only a maximum RSS over five runs, so median peak RSS and its interval are unavailable. memory uses defaults and memkeep sets MALLOC_MMAP_THRESHOLD_ to 131072.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stories15M q8 T1 | 5 | Rust | C | faults | 5300 | 5253 | 1.0089 | 1.0082–1.0095 | `llm/results/threads/memory.stories15M.q8.t1.json` |
| stories15M q8 T1 | 5 | B19 | C | faults | 5309 | 5253 | 1.0107 | 1.0105–1.0112 | `llm/results/threads/memory.stories15M.q8.t1.json` |
| stories15M q8 T1 | 5 | B22 | C | faults | 5291 | 5253 | 1.0072 | 1.0069–1.0080 | `llm/results/threads/memory.stories15M.q8.t1.json` |
| stories15M f32 T1 | 5 | Rust | C | faults | 15963 | 15915 | 1.0030 | 1.0030–1.0031 | `llm/results/threads/memory.stories15M.t1.json` |
| stories15M f32 T1 | 5 | B19 | C | faults | 18314 | 15915 | 1.1507 | 1.1507–1.1509 | `llm/results/threads/memory.stories15M.t1.json` |
| stories15M f32 T1 | 5 | B22 | C | faults | 18296 | 15915 | 1.1496 | 1.1495–1.1498 | `llm/results/threads/memory.stories15M.t1.json` |
| stories42M q8 T1 | 5 | Rust | C | faults | 12747 | 12698 | 1.0039 | 1.0037–1.0039 | `llm/results/threads/memory.stories42M.q8.t1.json` |
| stories42M q8 T1 | 5 | B19 | C | faults | 12768 | 12698 | 1.0055 | 1.0054–1.0057 | `llm/results/threads/memory.stories42M.q8.t1.json` |
| stories42M q8 T1 | 5 | B22 | C | faults | 12754 | 12698 | 1.0044 | 1.0043–1.0045 | `llm/results/threads/memory.stories42M.q8.t1.json` |
| stories42M f32 T1 | 5 | Rust | C | faults | 41997 | 41949 | 1.0011 | 1.0011–1.0012 | `llm/results/threads/memory.stories42M.t1.json` |
| stories42M f32 T1 | 5 | B19 | C | faults | 46102 | 41949 | 1.0990 | 1.0990–1.0990 | `llm/results/threads/memory.stories42M.t1.json` |
| stories42M f32 T1 | 5 | B22 | C | faults | 46085 | 41949 | 1.0986 | 1.0985–1.0986 | `llm/results/threads/memory.stories42M.t1.json` |
| stories15M q8 T1 | 5 | Rust | C | faults | 5300 | 5252 | 1.0091 | 1.0089–1.0095 | `llm/results/threads/memkeep.stories15M.q8.t1.json` |
| stories15M q8 T1 | 5 | B19 | C | faults | 5334 | 5252 | 1.0156 | 1.0150–1.0160 | `llm/results/threads/memkeep.stories15M.q8.t1.json` |
| stories15M q8 T1 | 5 | B22 | C | faults | 5332 | 5252 | 1.0152 | 1.0149–1.0154 | `llm/results/threads/memkeep.stories15M.q8.t1.json` |
| stories15M f32 T1 | 5 | Rust | C | faults | 15964 | 15914 | 1.0031 | 1.0031–1.0033 | `llm/results/threads/memkeep.stories15M.t1.json` |
| stories15M f32 T1 | 5 | B19 | C | faults | 15986 | 15914 | 1.0045 | 1.0045–1.0047 | `llm/results/threads/memkeep.stories15M.t1.json` |
| stories15M f32 T1 | 5 | B22 | C | faults | 15986 | 15914 | 1.0045 | 1.0045–1.0047 | `llm/results/threads/memkeep.stories15M.t1.json` |
| stories42M q8 T1 | 5 | Rust | C | faults | 12748 | 12698 | 1.0039 | 1.0037–1.0040 | `llm/results/threads/memkeep.stories42M.q8.t1.json` |
| stories42M q8 T1 | 5 | B19 | C | faults | 12795 | 12698 | 1.0076 | 1.0074–1.0078 | `llm/results/threads/memkeep.stories42M.q8.t1.json` |
| stories42M q8 T1 | 5 | B22 | C | faults | 12793 | 12698 | 1.0075 | 1.0073–1.0076 | `llm/results/threads/memkeep.stories42M.q8.t1.json` |
| stories42M f32 T1 | 5 | Rust | C | faults | 41999 | 41950 | 1.0012 | 1.0011–1.0013 | `llm/results/threads/memkeep.stories42M.t1.json` |
| stories42M f32 T1 | 5 | B19 | C | faults | 42035 | 41950 | 1.0020 | 1.0020–1.0021 | `llm/results/threads/memkeep.stories42M.t1.json` |
| stories42M f32 T1 | 5 | B22 | C | faults | 42035 | 41950 | 1.0020 | 1.0020–1.0021 | `llm/results/threads/memkeep.stories42M.t1.json` |

## Build speed and final executable sizes

Clean builds use an empty project cache. Warm Blood builds reuse the preceding build’s home cache. Sizes in bytes are the final build only. The interval is for build speed.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Bytes | Stripped | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build | 10 | c | c | s | 0.585447 | 0.585447 | 1.0000 | 1.0000–1.0000 | 43032 | 39280 | `llm/results/threads/build.json` |
| build | 10 | rust | c | s | 2.01468 | 0.585447 | 0.2906 | 0.2712–0.3032 | 578280 | 456776 | `llm/results/threads/build.json` |
| build | 10 | blood-0.0.19 | c | s | 2.53782 | 0.585447 | 0.2307 | 0.2167–0.2473 | 466192 | 466184 | `llm/results/threads/build.json` |
| build | 10 | blood-0.0.19-warm | c | s | 0.747927 | 0.585447 | 0.7828 | 0.7341–0.8205 | 466192 | 466184 | `llm/results/threads/build.json` |
| build | 10 | blood-0.0.22 | c | s | 2.54904 | 0.585447 | 0.2297 | 0.2171–0.2419 | 503488 | 503480 | `llm/results/threads/build.json` |
| build | 10 | blood-0.0.22-warm | c | s | 0.774594 | 0.585447 | 0.7558 | 0.7211–0.7903 | 503488 | 503480 | `llm/results/threads/build.json` |

## Builds against Rust

The last two columns are Blood bytes / Rust bytes.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Size ratio | Stripped ratio | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| build | 10 | blood-0.0.19 | rust | s | 2.53782 | 2.01468 | 0.7939 | 0.7533–0.8545 | 0.8062 | 1.0206 | `llm/results/threads/build.json` |
| build | 10 | blood-0.0.19-warm | rust | s | 0.747927 | 2.01468 | 2.6937 | 2.5433–2.8201 | 0.8062 | 1.0206 | `llm/results/threads/build.json` |
| build | 10 | blood-0.0.22 | rust | s | 2.54904 | 2.01468 | 0.7904 | 0.7500–0.8336 | 0.8707 | 1.1022 | `llm/results/threads/build.json` |
| build | 10 | blood-0.0.22-warm | rust | s | 0.774594 | 2.01468 | 2.6010 | 2.5410–2.8740 | 0.8707 | 1.1022 | `llm/results/threads/build.json` |

## 5. Vendor workloads

Published ratios are receipt values copied into each results file. Compare the corresponding release or thin LTO build. Clang 18 substitutes for 23. The two arena rows are separate from the five CLBG kernels. Equal stdout can mean matching dimensions alone for image encoders.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Published | Local | 95% interval | Stdout hash | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nbody N=5000000 | 30 | blood-0.0.19-thin | clang-18 | ms | 150.715 | 133.597 | 0.9340 | 0.8864 | 0.8821–0.8887 | same | `suites/results/clbg.json` |
| nbody N=5000000 | 30 | blood-0.0.22-thin | clang-18 | ms | 150.702 | 133.597 | 0.9340 | 0.8865 | 0.8827–0.8887 | same | `suites/results/clbg.json` |
| spectral-norm N=2500 | 30 | blood-0.0.19-thin | clang-18 | ms | 236.877 | 232.283 | 0.8350 | 0.9806 | 0.9775–0.9904 | same | `suites/results/clbg.json` |
| spectral-norm N=2500 | 30 | blood-0.0.22-thin | clang-18 | ms | 237.629 | 232.283 | 0.8350 | 0.9775 | 0.9676–0.9851 | same | `suites/results/clbg.json` |
| fannkuch-redux N=10 | 30 | blood-0.0.19-thin | clang-18 | ms | 131.757 | 168.201 | 1.0610 | 1.2766 | 1.2711–1.2807 | same | `suites/results/clbg.json` |
| fannkuch-redux N=10 | 30 | blood-0.0.22-thin | clang-18 | ms | 133.983 | 168.201 | 1.0610 | 1.2554 | 1.2523–1.2591 | same | `suites/results/clbg.json` |
| mandelbrot N=4000 | 30 | blood-0.0.19 | clang-18-nofma | ms | 716.24 | 718.772 | 1.0223 | 1.0035 | 0.9597–1.0172 | same | `suites/results/clbg.json` |
| mandelbrot N=4000 | 30 | blood-0.0.22 | clang-18-nofma | ms | 718.767 | 718.772 | 1.0223 | 1.0000 | 0.9858–1.0140 | same | `suites/results/clbg.json` |
| binary-trees N=16 | 30 | blood-0.0.19-thin | clang-18 | ms | 202.671 | 185.716 | 1.0917 | 0.9163 | 0.9068–0.9259 | same | `suites/results/clbg.json` |
| binary-trees N=16 | 30 | blood-0.0.22-thin | clang-18 | ms | 204.837 | 185.716 | 1.0917 | 0.9067 | 0.9015–0.9140 | same | `suites/results/clbg.json` |
| binary-trees-arena N=16 (idiomatic-safe flat arena; not in README headline) | 30 | blood-0.0.19 | clang-18-arena | ms | 49.2628 | 41.5902 | 0.7919 | 0.8443 | 0.8382–0.8504 | same | `suites/results/clbg.json` |
| binary-trees-arena N=16 (idiomatic-safe flat arena; not in README headline) | 30 | blood-0.0.22 | clang-18-arena | ms | 49.0501 | 41.5902 | 0.7919 | 0.8479 | 0.8419–0.8531 | same | `suites/results/clbg.json` |
| binary-trees-arena N=18 (idiomatic-safe flat arena; not in README headline) | 30 | blood-0.0.19 | clang-18-arena | ms | 204.781 | 170.202 | 0.9114 | 0.8311 | 0.8273–0.8370 | same | `suites/results/clbg.json` |
| binary-trees-arena N=18 (idiomatic-safe flat arena; not in README headline) | 30 | blood-0.0.22 | clang-18-arena | ms | 204.459 | 170.202 | 0.9114 | 0.8325 | 0.8279–0.8399 | same | `suites/results/clbg.json` |
| block_decompress (Silesia-12 raw block decode x10) | 30 | blood-0.0.19 | liblz4-1.10.0-clang-18 | ms | 782.073 | 793.609 | 0.9377 | 1.0147 | 1.0068–1.0240 | same | `suites/results/lz4.json` |
| block_decompress (Silesia-12 raw block decode x10) | 30 | blood-0.0.22 | liblz4-1.10.0-clang-18 | ms | 785.264 | 793.609 | 0.9377 | 1.0106 | 1.0062–1.0206 | same | `suites/results/lz4.json` |
| block_compress (block encode x3) | 30 | blood-0.0.19 | liblz4-1.10.0-clang-18 | ms | 858.531 | 890.352 | 1.0117 | 1.0371 | 1.0344–1.0395 | same | `suites/results/lz4.json` |
| block_compress (block encode x3) | 30 | blood-0.0.22 | liblz4-1.10.0-clang-18 | ms | 851.191 | 890.352 | 1.0117 | 1.0460 | 1.0397–1.0482 | same | `suites/results/lz4.json` |
| frame_decompress (frame decode x5) | 30 | blood-0.0.19 | liblz4-1.10.0-clang-18 | ms | 678.85 | 707.45 | 0.9569 | 1.0421 | 1.0005–1.0601 | same | `suites/results/lz4.json` |
| frame_decompress (frame decode x5) | 30 | blood-0.0.22 | liblz4-1.10.0-clang-18 | ms | 685.749 | 707.45 | 0.9569 | 1.0316 | 1.0059–1.0558 | same | `suites/results/lz4.json` |
| frame_compress (frame encode x2) | 30 | blood-0.0.19 | liblz4-1.10.0-clang-18 | ms | 680.746 | 679.312 | 0.9481 | 0.9979 | 0.9748–1.0199 | same | `suites/results/lz4.json` |
| frame_compress (frame encode x2) | 30 | blood-0.0.22 | liblz4-1.10.0-clang-18 | ms | 675.118 | 679.312 | 0.9481 | 1.0062 | 1.0037–1.0102 | same | `suites/results/lz4.json` |
| Silesia-12 zlib decompress (dump = libdeflate L6 output) x3 | 30 | blood-0.0.19 | libdeflate-1.27-clang-18 | ms | 733.695 | 855.755 | 1.2732 | 1.1664 | 1.1132–1.2496 | same | `suites/results/zlib.json` |
| Silesia-12 zlib decompress (dump = libdeflate L6 output) x3 | 30 | blood-0.0.22 | libdeflate-1.27-clang-18 | ms | 756.662 | 855.755 | 1.2732 | 1.1310 | 1.0953–1.1802 | same | `suites/results/zlib.json` |
| Silesia-12 zlib compress level 1 | 30 | blood-0.0.19 | libdeflate-1.27-clang-18 | ms | 563.156 | 819.041 | 1.7601 | 1.4544 | 1.4446–1.4665 | same | `suites/results/zlib.json` |
| Silesia-12 zlib compress level 1 | 30 | blood-0.0.22 | libdeflate-1.27-clang-18 | ms | 562.264 | 819.041 | 1.7601 | 1.4567 | 1.4445–1.4684 | same | `suites/results/zlib.json` |
| Silesia-12 zlib compress level 6 | 30 | blood-0.0.19 | libdeflate-1.27-clang-18 | ms | 1362.71 | 1598.95 | 1.3781 | 1.1734 | 1.1616–1.1858 | same | `suites/results/zlib.json` |
| Silesia-12 zlib compress level 6 | 30 | blood-0.0.22 | libdeflate-1.27-clang-18 | ms | 1362.16 | 1598.95 | 1.3781 | 1.1738 | 1.1453–1.1793 | same | `suites/results/zlib.json` |
| Silesia-12 zlib compress level 9 | 30 | blood-0.0.19 | libdeflate-1.27-clang-18 | ms | 2775.79 | 3249.38 | 1.3455 | 1.1706 | 1.1503–1.2275 | same | `suites/results/zlib.json` |
| Silesia-12 zlib compress level 9 | 30 | blood-0.0.22 | libdeflate-1.27-clang-18 | ms | 2770.63 | 3249.38 | 1.3455 | 1.1728 | 1.1581–1.2340 | same | `suites/results/zlib.json` |
| DOM twitter.json x80 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.19-thin | yyjson-0.13.0-notrim | ms | 32.3738 | 36.1203 | 1.0322 | 1.1157 | 1.1114–1.1206 | same | `suites/results/json.json` |
| DOM twitter.json x80 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | yyjson-0.13.0-notrim | ms | 32.2223 | 36.1203 | 1.0322 | 1.1210 | 1.1149–1.1242 | same | `suites/results/json.json` |
| DOM citm_catalog.json x30 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.19-thin | yyjson-0.13.0-notrim | ms | 18.5761 | 20.9627 | 1.1826 | 1.1285 | 1.1227–1.1337 | same | `suites/results/json.json` |
| DOM citm_catalog.json x30 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | yyjson-0.13.0-notrim | ms | 18.7409 | 20.9627 | 1.1826 | 1.1186 | 1.1092–1.1230 | same | `suites/results/json.json` |
| DOM canada.json x20 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.19-thin | yyjson-0.13.0-notrim | ms | 44.7725 | 44.9746 | 1.1343 | 1.0045 | 0.9978–1.0084 | same | `suites/results/json.json` |
| DOM canada.json x20 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | yyjson-0.13.0-notrim | ms | 45.0417 | 44.9746 | 1.1343 | 0.9985 | 0.9896–1.0038 | same | `suites/results/json.json` |
| DOM gsoc-2018.json x20 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.19-thin | yyjson-0.13.0-notrim | ms | 61.3352 | 67.9859 | 1.2679 | 1.1084 | 1.1037–1.1145 | same | `suites/results/json.json` |
| DOM gsoc-2018.json x20 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | yyjson-0.13.0-notrim | ms | 61.3119 | 67.9859 | 1.2679 | 1.1089 | 1.1026–1.1130 | same | `suites/results/json.json` |
| stream twitter.json x80 (std.json.Pull vs simdjson On-Demand reuse) | 30 | blood-0.0.19-thin | simdjson-5.4.1-ondemand-reuse | ms | 33.2006 | 39.5756 | 1.0711 | 1.1920 | 1.1856–1.1960 | same | `suites/results/json.json` |
| stream twitter.json x80 (std.json.Pull vs simdjson On-Demand reuse) | 30 | blood-0.0.22-thin | simdjson-5.4.1-ondemand-reuse | ms | 32.7913 | 39.5756 | 1.0711 | 1.2069 | 1.2008–1.2105 | same | `suites/results/json.json` |
| stream citm_catalog.json x30 (std.json.Pull vs simdjson On-Demand reuse) | 30 | blood-0.0.19-thin | simdjson-5.4.1-ondemand-reuse | ms | 20.6086 | 25.2758 | 1.2062 | 1.2265 | 1.2224–1.2324 | same | `suites/results/json.json` |
| stream citm_catalog.json x30 (std.json.Pull vs simdjson On-Demand reuse) | 30 | blood-0.0.22-thin | simdjson-5.4.1-ondemand-reuse | ms | 20.5144 | 25.2758 | 1.2062 | 1.2321 | 1.2262–1.2398 | same | `suites/results/json.json` |
| stream canada.json x20 (std.json.Pull vs simdjson On-Demand reuse) | 30 | blood-0.0.19-thin | simdjson-5.4.1-ondemand-reuse | ms | 32.2056 | 44.1309 | 1.2768 | 1.3703 | 1.3604–1.3840 | same | `suites/results/json.json` |
| stream canada.json x20 (std.json.Pull vs simdjson On-Demand reuse) | 30 | blood-0.0.22-thin | simdjson-5.4.1-ondemand-reuse | ms | 32.1065 | 44.1309 | 1.2768 | 1.3745 | 1.3656–1.3863 | same | `suites/results/json.json` |
| stream gsoc-2018.json x20 (std.json.Pull vs simdjson On-Demand reuse) | 30 | blood-0.0.19-thin | simdjson-5.4.1-ondemand-reuse | ms | 56.5086 | 64.9029 | 1.4306 | 1.1485 | 1.1448–1.1578 | same | `suites/results/json.json` |
| stream gsoc-2018.json x20 (std.json.Pull vs simdjson On-Demand reuse) | 30 | blood-0.0.22-thin | simdjson-5.4.1-ondemand-reuse | ms | 55.848 | 64.9029 | 1.4306 | 1.1621 | 1.1595–1.1693 | same | `suites/results/json.json` |
| typed twitter.json x80 (@derive(std.Json) vs yyjson extract pool) | 30 | blood-0.0.19-thin | yyjson-0.13.0-extract-pool | ms | 28.2555 | 21.4971 | 0.7207 | 0.7608 | 0.7575–0.7655 | same | `suites/results/json.json` |
| typed twitter.json x80 (@derive(std.Json) vs yyjson extract pool) | 30 | blood-0.0.22-thin | yyjson-0.13.0-extract-pool | ms | 26.8181 | 21.4971 | 0.7207 | 0.8016 | 0.7977–0.8056 | same | `suites/results/json.json` |
| typed citm_catalog.json x30 (@derive(std.Json) vs yyjson extract pool) | 30 | blood-0.0.19-thin | yyjson-0.13.0-extract-pool | ms | 16.4587 | 17.9199 | 1.2802 | 1.0888 | 1.0625–1.1015 | same | `suites/results/json.json` |
| typed citm_catalog.json x30 (@derive(std.Json) vs yyjson extract pool) | 30 | blood-0.0.22-thin | yyjson-0.13.0-extract-pool | ms | 15.8796 | 17.9199 | 1.2802 | 1.1285 | 1.1024–1.1386 | same | `suites/results/json.json` |
| typed canada.json x20 (@derive(std.Json) vs yyjson extract pool) | 30 | blood-0.0.19-thin | yyjson-0.13.0-extract-pool | ms | 28.14 | 35.9111 | 1.3484 | 1.2762 | 1.2628–1.2874 | same | `suites/results/json.json` |
| typed canada.json x20 (@derive(std.Json) vs yyjson extract pool) | 30 | blood-0.0.22-thin | yyjson-0.13.0-extract-pool | ms | 29.7246 | 35.9111 | 1.3484 | 1.2081 | 1.1866–1.2410 | same | `suites/results/json.json` |
| PNG decode photo 4K x5 | 30 | blood-0.0.19 | libpng-1.6.43-ubuntu-deb | ms | 188.687 | 591.297 | 3.2419 | 3.1337 | 3.1004–3.1520 | same | `suites/results/image.json` |
| PNG decode photo 4K x5 | 30 | blood-0.0.22 | libpng-1.6.43-ubuntu-deb | ms | 187.911 | 591.297 | 3.2419 | 3.1467 | 3.1232–3.1638 | same | `suites/results/image.json` |
| PNG decode UI 4K x5 | 30 | blood-0.0.19 | libpng-1.6.43-ubuntu-deb | ms | 94.8816 | 372.397 | 4.3530 | 3.9249 | 3.8937–3.9610 | same | `suites/results/image.json` |
| PNG decode UI 4K x5 | 30 | blood-0.0.22 | libpng-1.6.43-ubuntu-deb | ms | 96.0723 | 372.397 | 4.3530 | 3.8762 | 3.8310–3.9108 | same | `suites/results/image.json` |
| JPEG 4:2:0 decode photo 4K x10 | 30 | blood-0.0.19 | libjpeg-turbo-2.1.5-ubuntu-deb | ms | 172.913 | 213.377 | 1.2274 | 1.2340 | 1.2253–1.2396 | same | `suites/results/image.json` |
| JPEG 4:2:0 decode photo 4K x10 | 30 | blood-0.0.22 | libjpeg-turbo-2.1.5-ubuntu-deb | ms | 177.803 | 213.377 | 1.2274 | 1.2001 | 1.1824–1.2051 | same | `suites/results/image.json` |
| WebP VP8 decode photo 4K x5 | 30 | blood-0.0.19 | libwebp-1.3.2-ubuntu-deb | ms | 267.571 | 285.165 | 1.0018 | 1.0658 | 1.0608–1.0687 | same | `suites/results/image.json` |
| WebP VP8 decode photo 4K x5 | 30 | blood-0.0.22 | libwebp-1.3.2-ubuntu-deb | ms | 281.877 | 285.165 | 1.0018 | 1.0117 | 1.0081–1.0137 | same | `suites/results/image.json` |
| WebP VP8L decode UI 4K x10 | 30 | blood-0.0.19 | libwebp-1.3.2-ubuntu-deb | ms | 142.201 | 159.92 | 1.3365 | 1.1246 | 1.1126–1.1379 | same | `suites/results/image.json` |
| WebP VP8L decode UI 4K x10 | 30 | blood-0.0.22 | libwebp-1.3.2-ubuntu-deb | ms | 141.648 | 159.92 | 1.3365 | 1.1290 | 1.1087–1.1438 | same | `suites/results/image.json` |
| PNG encode photo 4K x1 (default presets; output sizes differ) | 30 | blood-0.0.19 | libpng-1.6.43-ubuntu-deb | ms | 223.609 | 1753.95 | 12.6636 | 7.8439 | 7.7781–7.8683 | same | `suites/results/image.json` |
| PNG encode photo 4K x1 (default presets; output sizes differ) | 30 | blood-0.0.22 | libpng-1.6.43-ubuntu-deb | ms | 222.839 | 1753.95 | 12.6636 | 7.8710 | 7.8436–7.8922 | same | `suites/results/image.json` |
| JPEG 4:2:0 q85 encode photo 4K x10 | 30 | blood-0.0.19 | libjpeg-turbo-2.1.5-ubuntu-deb | ms | 169.424 | 196.657 | 1.3374 | 1.1607 | 1.1552–1.1667 | same | `suites/results/image.json` |
| JPEG 4:2:0 q85 encode photo 4K x10 | 30 | blood-0.0.22 | libjpeg-turbo-2.1.5-ubuntu-deb | ms | 170.907 | 196.657 | 1.3374 | 1.1507 | 1.1471–1.1584 | same | `suites/results/image.json` |
| WebP VP8L encode UI 4K x5 (Blood fast lossless vs libwebp default; output sizes differ) | 30 | blood-0.0.19 | libwebp-1.3.2-ubuntu-deb | ms | 83.2917 | 815.355 | 14.2682 | 9.7892 | 9.6705–9.9049 | same | `suites/results/image.json` |
| WebP VP8L encode UI 4K x5 (Blood fast lossless vs libwebp default; output sizes differ) | 30 | blood-0.0.22 | libwebp-1.3.2-ubuntu-deb | ms | 83.3629 | 815.355 | 14.2682 | 9.7808 | 9.6962–9.8589 | same | `suites/results/image.json` |
| literal_sherlock 'Sherlock' on en-sampled.txt x1000 | 30 | blood-0.0.19-thin | rust-regex-1.13.2-rel | ms | 18.7762 | 27.3615 | 2.0546 | 1.4572 | 1.4446–1.4725 | same | `suites/results/regex.json` |
| literal_sherlock 'Sherlock' on en-sampled.txt x1000 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-rel | ms | 19.8384 | 27.3615 | 2.0546 | 1.3792 | 1.3634–1.3917 | same | `suites/results/regex.json` |
| alt7_names 'Sherlock\|Holmes\|Watson\|Irene\|Adler\|Inspector\|Lestrade' on en-sampled.txt x300 | 30 | blood-0.0.19-thin | rust-regex-1.13.2-rel | ms | 25.2899 | 30.0987 | 1.3321 | 1.1901 | 1.1844–1.1964 | same | `suites/results/regex.json` |
| alt7_names 'Sherlock\|Holmes\|Watson\|Irene\|Adler\|Inspector\|Lestrade' on en-sampled.txt x300 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-rel | ms | 25.3363 | 30.0987 | 1.3321 | 1.1880 | 1.1842–1.1949 | same | `suites/results/regex.json` |
| ci_sherlock '(?i)sherlock' on en-sampled.txt x200 | 30 | blood-0.0.19-thin | rust-regex-1.13.2-rel | ms | 10.8136 | 21.9094 | 2.1777 | 2.0261 | 2.0105–2.0450 | same | `suites/results/regex.json` |
| ci_sherlock '(?i)sherlock' on en-sampled.txt x200 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-rel | ms | 11.5667 | 21.9094 | 2.1777 | 1.8942 | 1.8850–1.9101 | same | `suites/results/regex.json` |
| word_ing '\\w+ing\\b' on en-sampled.txt x40 | 30 | blood-0.0.19-thin | rust-regex-1.13.2-rel | ms | 14.628 | 180.995 | 11.2262 | 12.3732 | 12.2938–12.4516 | same | `suites/results/regex.json` |
| word_ing '\\w+ing\\b' on en-sampled.txt x40 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-rel | ms | 16.1635 | 180.995 | 11.2262 | 11.1978 | 11.0495–11.2790 | same | `suites/results/regex.json` |
| email_src '[\\w.+-]+@[\\w-]+\\.[\\w.-]+' on rust-src-tools.txt x10 | 30 | blood-0.0.19-thin | rust-regex-1.13.2-rel | ms | 6.15382 | 9.05404 | 1.2078 | 1.4713 | 1.4342–1.5012 | same | `suites/results/regex.json` |
| email_src '[\\w.+-]+@[\\w-]+\\.[\\w.-]+' on rust-src-tools.txt x10 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-rel | ms | 6.13257 | 9.05404 | 1.2078 | 1.4764 | 1.4532–1.5035 | same | `suites/results/regex.json` |
| date_iso '[0-9]{4}-[0-9]{2}-[0-9]{2}' on rust-src-tools.txt x25 | 30 | blood-0.0.19-thin | rust-regex-1.13.2-rel | ms | 8.11058 | 42.9109 | 5.4540 | 5.2907 | 5.2329–5.3814 | same | `suites/results/regex.json` |
| date_iso '[0-9]{4}-[0-9]{2}-[0-9]{2}' on rust-src-tools.txt x25 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-rel | ms | 8.12131 | 42.9109 | 5.4540 | 5.2837 | 5.1663–5.3377 | same | `suites/results/regex.json` |
| bounded_dot 'Sherlock.{0,20}Holmes' on en-sampled.txt x250 | 30 | blood-0.0.19-thin | rust-regex-1.13.2-rel | ms | 8.25013 | 18.6383 | 2.3538 | 2.2592 | 2.2539–2.2692 | same | `suites/results/regex.json` |
| bounded_dot 'Sherlock.{0,20}Holmes' on en-sampled.txt x250 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-rel | ms | 8.85775 | 18.6383 | 2.3538 | 2.1042 | 2.0952–2.1148 | same | `suites/results/regex.json` |
| quoted_str '"[^"]{0,30}"' on rust-src-tools.txt x15 | 30 | blood-0.0.19-thin | rust-regex-1.13.2-rel | ms | 19.6868 | 33.4657 | 1.4812 | 1.6999 | 1.6656–1.7198 | same | `suites/results/regex.json` |
| quoted_str '"[^"]{0,30}"' on rust-src-tools.txt x15 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-rel | ms | 19.968 | 33.4657 | 1.4812 | 1.6760 | 1.6624–1.6918 | same | `suites/results/regex.json` |

## Vendor geometric means

Equal weights within each suite, excluding the two CLBG arena rows. The published column combines the same receipt rows. Image presets differ in compression.

| Case | N | Engine | Reference | Published | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clbg | 5 | blood-0.0.19 | receipt rivals | 0.9842 | 1.0041 | 0.9953–1.0081 | `suites/results/clbg.json` |
| clbg | 5 | blood-0.0.22 | receipt rivals | 0.9842 | 0.9972 | 0.9935–1.0008 | `suites/results/clbg.json` |
| image | 8 | blood-0.0.19 | receipt rivals | 2.9415 | 2.5190 | 2.5118–2.5261 | `suites/results/image.json` |
| image | 8 | blood-0.0.22 | receipt rivals | 2.9415 | 2.4907 | 2.4821–2.4976 | `suites/results/image.json` |
| json | 11 | blood-0.0.19 | receipt rivals | 1.1608 | 1.1180 | 1.1150–1.1204 | `suites/results/json.json` |
| json | 11 | blood-0.0.22 | receipt rivals | 1.1608 | 1.1236 | 1.1201–1.1267 | `suites/results/json.json` |
| lz4 | 4 | blood-0.0.19 | receipt rivals | 0.9632 | 1.0228 | 1.0113–1.0293 | `suites/results/lz4.json` |
| lz4 | 4 | blood-0.0.22 | receipt rivals | 0.9632 | 1.0235 | 1.0169–1.0302 | `suites/results/lz4.json` |
| regex | 8 | blood-0.0.19 | receipt rivals | 2.5022 | 2.4504 | 2.4390–2.4609 | `suites/results/regex.json` |
| regex | 8 | blood-0.0.22 | receipt rivals | 2.5022 | 2.3581 | 2.3481–2.3662 | `suites/results/regex.json` |
| zlib | 4 | blood-0.0.19 | receipt rivals | 1.4277 | 1.2355 | 1.2224–1.2568 | `suites/results/zlib.json` |
| zlib | 4 | blood-0.0.22 | receipt rivals | 1.4277 | 1.2272 | 1.2168–1.2521 | `suites/results/zlib.json` |

## Additional vendor rivals

Blood 0.0.22 with the same variant as above. These rivals change the comparison.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Stdout hash | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nbody N=5000000 | 30 | blood-0.0.22-thin | gcc-13 | ms | 150.702 | 250.302 | 1.6609 | 1.6555–1.6638 | same | `suites/results/clbg.json` |
| nbody N=5000000 | 30 | blood-0.0.22-thin | clang-18-nofma | ms | 150.702 | 273.973 | 1.8180 | 1.8118–1.8242 | same | `suites/results/clbg.json` |
| spectral-norm N=2500 | 30 | blood-0.0.22-thin | gcc-13 | ms | 237.629 | 230.445 | 0.9698 | 0.9587–0.9791 | same | `suites/results/clbg.json` |
| spectral-norm N=2500 | 30 | blood-0.0.22-thin | clang-18-nofma | ms | 237.629 | 235.112 | 0.9894 | 0.9804–0.9956 | same | `suites/results/clbg.json` |
| fannkuch-redux N=10 | 30 | blood-0.0.22-thin | gcc-13 | ms | 133.983 | 175.509 | 1.3099 | 1.3044–1.3156 | same | `suites/results/clbg.json` |
| mandelbrot N=4000 | 30 | blood-0.0.22 | gcc-13-nofma | ms | 718.767 | 706.673 | 0.9832 | 0.9695–1.0074 | same | `suites/results/clbg.json` |
| binary-trees N=16 | 30 | blood-0.0.22-thin | gcc-13 | ms | 204.837 | 175.746 | 0.8580 | 0.8542–0.8622 | same | `suites/results/clbg.json` |
| binary-trees-arena N=16 (idiomatic-safe flat arena; not in README headline) | 30 | blood-0.0.22 | clang-18-malloc | ms | 49.0501 | 187.799 | 3.8287 | 3.8040–3.8582 | same | `suites/results/clbg.json` |
| binary-trees-arena N=18 (idiomatic-safe flat arena; not in README headline) | 30 | blood-0.0.22 | clang-18-malloc | ms | 204.459 | 831.539 | 4.0670 | 4.0124–4.1129 | same | `suites/results/clbg.json` |
| DOM twitter.json x80 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | yyjson-0.13.0-pool | ms | 32.2223 | 35.902 | 1.1142 | 1.1044–1.1187 | same | `suites/results/json.json` |
| DOM twitter.json x80 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | simdjson-5.4.1-dom-reuse | ms | 32.2223 | 35.9769 | 1.1165 | 1.1109–1.1224 | same | `suites/results/json.json` |
| DOM citm_catalog.json x30 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | yyjson-0.13.0-pool | ms | 18.7409 | 20.7731 | 1.1084 | 1.0998–1.1132 | same | `suites/results/json.json` |
| DOM citm_catalog.json x30 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | simdjson-5.4.1-dom-reuse | ms | 18.7409 | 21.966 | 1.1721 | 1.1633–1.1785 | same | `suites/results/json.json` |
| DOM canada.json x20 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | yyjson-0.13.0-pool | ms | 45.0417 | 45.0433 | 1.0000 | 0.9901–1.0057 | same | `suites/results/json.json` |
| DOM canada.json x20 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | simdjson-5.4.1-dom-reuse | ms | 45.0417 | 51.2572 | 1.1380 | 1.1278–1.1476 | same | `suites/results/json.json` |
| DOM gsoc-2018.json x20 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | yyjson-0.13.0-pool | ms | 61.3119 | 67.8558 | 1.1067 | 1.0998–1.1099 | same | `suites/results/json.json` |
| DOM gsoc-2018.json x20 (std.json.Doc vs yyjson-notrim) | 30 | blood-0.0.22-thin | simdjson-5.4.1-dom-reuse | ms | 61.3119 | 63.5975 | 1.0373 | 1.0296–1.0406 | same | `suites/results/json.json` |
| literal_sherlock 'Sherlock' on en-sampled.txt x1000 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-thin | ms | 19.8384 | 30.0412 | 1.5143 | 1.5002–1.5278 | same | `suites/results/regex.json` |
| literal_sherlock 'Sherlock' on en-sampled.txt x1000 | 30 | blood-0.0.22-thin | pcre2-10.50-jit | ms | 19.8384 | 42.8426 | 2.1596 | 2.1436–2.1741 | same | `suites/results/regex.json` |
| alt7_names 'Sherlock\|Holmes\|Watson\|Irene\|Adler\|Inspector\|Lestrade' on en-sampled.txt x300 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-thin | ms | 25.3363 | 30.1826 | 1.1913 | 1.1837–1.1984 | same | `suites/results/regex.json` |
| alt7_names 'Sherlock\|Holmes\|Watson\|Irene\|Adler\|Inspector\|Lestrade' on en-sampled.txt x300 | 30 | blood-0.0.22-thin | pcre2-10.50-jit | ms | 25.3363 | 191.198 | 7.5464 | 7.5296–7.5789 | same | `suites/results/regex.json` |
| ci_sherlock '(?i)sherlock' on en-sampled.txt x200 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-thin | ms | 11.5667 | 22.0113 | 1.9030 | 1.8860–1.9167 | same | `suites/results/regex.json` |
| ci_sherlock '(?i)sherlock' on en-sampled.txt x200 | 30 | blood-0.0.22-thin | pcre2-10.50-jit | ms | 11.5667 | 115.555 | 9.9903 | 9.9367–10.0539 | same | `suites/results/regex.json` |
| word_ing '\\w+ing\\b' on en-sampled.txt x40 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-thin | ms | 16.1635 | 179.106 | 11.0809 | 10.9572–11.1320 | same | `suites/results/regex.json` |
| word_ing '\\w+ing\\b' on en-sampled.txt x40 | 30 | blood-0.0.22-thin | pcre2-10.50-jit | ms | 16.1635 | 146.296 | 9.0510 | 8.9465–9.0828 | same | `suites/results/regex.json` |
| email_src '[\\w.+-]+@[\\w-]+\\.[\\w.-]+' on rust-src-tools.txt x10 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-thin | ms | 6.13257 | 9.43922 | 1.5392 | 1.4852–1.6024 | same | `suites/results/regex.json` |
| email_src '[\\w.+-]+@[\\w-]+\\.[\\w.-]+' on rust-src-tools.txt x10 | 30 | blood-0.0.22-thin | pcre2-10.50-jit | ms | 6.13257 | 176.303 | 28.7487 | 27.3149–29.3154 | same | `suites/results/regex.json` |
| date_iso '[0-9]{4}-[0-9]{2}-[0-9]{2}' on rust-src-tools.txt x25 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-thin | ms | 8.12131 | 43.0536 | 5.3013 | 5.1664–5.3724 | same | `suites/results/regex.json` |
| date_iso '[0-9]{4}-[0-9]{2}-[0-9]{2}' on rust-src-tools.txt x25 | 30 | blood-0.0.22-thin | pcre2-10.50-jit | ms | 8.12131 | 15.813 | 1.9471 | 1.8963–1.9883 | same | `suites/results/regex.json` |
| bounded_dot 'Sherlock.{0,20}Holmes' on en-sampled.txt x250 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-thin | ms | 8.85775 | 18.9846 | 2.1433 | 2.1292–2.1542 | same | `suites/results/regex.json` |
| bounded_dot 'Sherlock.{0,20}Holmes' on en-sampled.txt x250 | 30 | blood-0.0.22-thin | pcre2-10.50-jit | ms | 8.85775 | 13.2245 | 1.4930 | 1.4838–1.5003 | same | `suites/results/regex.json` |
| quoted_str '"[^"]{0,30}"' on rust-src-tools.txt x15 | 30 | blood-0.0.22-thin | rust-regex-1.13.2-thin | ms | 19.968 | 33.842 | 1.6948 | 1.6817–1.7122 | same | `suites/results/regex.json` |
| quoted_str '"[^"]{0,30}"' on rust-src-tools.txt x15 | 30 | blood-0.0.22-thin | pcre2-10.50-jit | ms | 19.968 | 20.6952 | 1.0364 | 1.0269–1.0534 | same | `suites/results/regex.json` |

## 6. Command-line comparisons

Blood 0.0.22 against the named receipt rival, 48 pinned and six unpinned cases. The hash column compares local stdout hashes after any harness normalization. It does not establish a match to the published corpus.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Published | Local | 95% interval | Stdout hash | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bgrep/log_count | 30 | blood-0.0.22 | rg-14.1.0 | ms | 4.94959 | 6.12064 | 1.2620 | 1.2366 | 1.1839–1.2748 | same | `suites/results/cli.json` |
| bgrep/tree_count | 30 | blood-0.0.22 | rg-14.1.0 | ms | 48.9534 | 82.6172 | 1.6590 | 1.6877 | 1.6500–1.7254 | same | `suites/results/cli.json` |
| bjq/json_array_select | 30 | blood-0.0.22 | jq | ms | 20.5699 | 298.909 | 16.4460 | 14.5314 | 14.1736–14.9214 | same | `suites/results/cli.json` |
| bjq/ndjson_levels | 30 | blood-0.0.22 | jq | ms | 21.5664 | 191.006 | 8.7940 | 8.8567 | 8.6186–9.0184 | same | `suites/results/cli.json` |
| bjq/ndjson_select | 30 | blood-0.0.22 | jq | ms | 25.1155 | 230.688 | 10.8680 | 9.1851 | 9.0205–9.5021 | same | `suites/results/cli.json` |
| bawk/csv_errors | 30 | blood-0.0.22 | mawk | ms | 32.9721 | 70.1654 | 2.0300 | 2.1280 | 2.0884–2.1537 | same | `suites/results/cli.json` |
| bawk/tsv_sum | 30 | blood-0.0.22 | mawk | ms | 20.9996 | 60.7282 | 2.9770 | 2.8919 | 2.7779–2.9884 | same | `suites/results/cli.json` |
| bdiff/unified50k | 30 | blood-0.0.22 | diff | ms | 4.14802 | 10.92 | 3.0520 | 2.6326 | 2.4439–2.7724 | same | `suites/results/cli.json` |
| bwc/log_chars | 30 | blood-0.0.22 | wc | ms | 1.35279 | 1.24084 | 0.8220 | 0.9172 | 0.8836–0.9515 | same | `suites/results/cli.json` |
| bwc/log_lines | 30 | blood-0.0.22 | wc | ms | 5.10999 | 6.61593 | 1.1090 | 1.2947 | 1.2562–1.3373 | same | `suites/results/cli.json` |
| bwc/tsv_words | 30 | blood-0.0.22 | wc | ms | 3.10958 | 162.83 | 47.9520 | 52.3640 | 50.1207–55.4423 | same | `suites/results/cli.json` |
| bsed/log_delete | 30 | blood-0.0.22 | sed | ms | 84.8408 | 110.117 | 6.1300 | 1.2979 | 1.2533–1.4689 | same | `suites/results/cli.json` |
| bsed/log_ere_multi | 30 | blood-0.0.22 | sed | ms | 120.756 | 542.009 | 4.9180 | 4.4885 | 4.4056–4.5540 | same | `suites/results/cli.json` |
| bsed/log_filter | 30 | blood-0.0.22 | sed | ms | 9.98679 | 52.7897 | 3.9510 | 5.2859 | 5.0190–5.3943 | same | `suites/results/cli.json` |
| bsed/log_sub | 30 | blood-0.0.22 | sed | ms | 78.4028 | 130.05 | 6.8770 | 1.6587 | 1.6286–1.7008 | same | `suites/results/cli.json` |
| bsort/lex_1t | 30 | blood-0.0.22 | sort | ms | 118.938 | 171.844 | 2.4190 | 1.4448 | 1.4041–1.4745 | same | `suites/results/cli.json` |
| bsort/numeric_1t | 30 | blood-0.0.22 | sort | ms | 21.1794 | 187.939 | 11.0450 | 8.8737 | 8.3832–9.2444 | same | `suites/results/cli.json` |
| bsort/reverse_1t | 30 | blood-0.0.22 | sort | ms | 21.8707 | 125.955 | 7.7090 | 5.7591 | 5.6428–5.9060 | same | `suites/results/cli.json` |
| bsort/unique_1t | 30 | blood-0.0.22 | sort | ms | 19.944 | 116.049 | 6.5870 | 5.8188 | 5.7422–5.9163 | same | `suites/results/cli.json` |
| bdu/tree_b_1t | 30 | blood-0.0.22 | du | ms | 18.3232 | 21.006 | 1.0170 | 1.1464 | 1.1152–1.1738 | same | `suites/results/cli.json` |
| bdu/tree_sb_1t | 30 | blood-0.0.22 | du | ms | 17.5012 | 18.1302 | 0.9520 | 1.0359 | 1.0234–1.0582 | same | `suites/results/cli.json` |
| bdu/tree_sk_1t | 30 | blood-0.0.22 | du | ms | 18.3502 | 18.9114 | 1.1310 | 1.0306 | 1.0170–1.0468 | same | `suites/results/cli.json` |
| bhash/sha256_batch | 30 | blood-0.0.22 | sha256sum | ms | 54.8557 | 60.9972 | 1.0940 | 1.1120 | 1.1083–1.1185 | same | `suites/results/cli.json` |
| bhash/sha256_log50m | 30 | blood-0.0.22 | sha256sum | ms | 24.4393 | 27.6858 | 1.0940 | 1.1328 | 1.1212–1.1400 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_pub_fn_1t_pipe | 30 | blood-0.0.22 | rg-14.1.0 | ms | 29.3368 | 49.4307 | 2.0930 | 1.6849 | 1.6469–1.7054 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_lineage_1t_pipe | 30 | blood-0.0.22 | rg-14.1.0 | ms | 23.9051 | 33.1727 | 1.5180 | 1.3877 | 1.3686–1.4054 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_rare_1t_pipe | 30 | blood-0.0.22 | rg-14.1.0 | ms | 22.6468 | 30.8653 | 1.4410 | 1.3629 | 1.3355–1.3784 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_tree_count_1t | 30 | blood-0.0.22 | rg-14.1.0 | ms | 54.3503 | 89.3014 | 1.5120 | 1.6431 | 1.6167–1.6675 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_count_1t_pipe | 30 | blood-0.0.22 | rg-14.1.0 | ms | 6.26167 | 7.67662 | 1.2070 | 1.2260 | 1.2148–1.2368 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_pub_fn_1t | 30 | blood-0.0.22 | rg-14.1.0 | ms | 32.7007 | 54.2587 | 1.7140 | 1.6593 | 1.6242–1.6869 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_lineage_1t | 30 | blood-0.0.22 | rg-14.1.0 | ms | 25.8766 | 35.7781 | 1.3680 | 1.3826 | 1.3642–1.4039 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_rare_1t | 30 | blood-0.0.22 | rg-14.1.0 | ms | 22.8281 | 30.9943 | 1.2970 | 1.3577 | 1.3075–1.3850 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_count_1t | 30 | blood-0.0.22 | rg-14.1.0 | ms | 5.28007 | 6.44534 | 1.1530 | 1.2207 | 1.1938–1.2361 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_regex_1t_count | 30 | blood-0.0.22 | rg-14.1.0 | ms | 10.8328 | 34.3251 | 2.7330 | 3.1686 | 3.1477–3.1885 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_regex_1t_pipe | 30 | blood-0.0.22 | rg-14.1.0 | ms | 17.5795 | 40.9684 | 2.3720 | 2.3305 | 2.2798–2.4076 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_regex_error_ms_1t | 30 | blood-0.0.22 | rg-14.1.0 | ms | 8.48476 | 9.40872 | 1.1420 | 1.1089 | 1.0895–1.1194 | same | `suites/results/cli.json` |
| bgrep_log_count | 30 | blood-0.0.22 | rg-16.0.0 | ms | 5.77123 | 7.04354 | 1.1620 | 1.2205 | 1.2045–1.2412 | same | `suites/results/cli.json` |
| bjq_array_select | 30 | blood-0.0.22 | jq | ms | 20.1374 | 287.555 | 15.3580 | 14.2796 | 13.9192–14.7550 | same | `suites/results/cli.json` |
| bsort_numeric | 30 | blood-0.0.22 | sort-S50 | ms | 19.1769 | 180.671 | 9.9690 | 9.4213 | 9.1637–9.5665 | same | `suites/results/cli.json` |
| bawk_tsv_sum | 30 | blood-0.0.22 | mawk | ms | 19.8028 | 56.9478 | 3.0830 | 2.8757 | 2.8605–2.8973 | same | `suites/results/cli.json` |
| bsed_log_sub_error | 30 | blood-0.0.22 | sed | ms | 76.4554 | 128.233 | 1.6500 | 1.6772 | 1.6100–1.7098 | same | `suites/results/cli.json` |
| bsed_log_sub_error_stdin | 30 | blood-0.0.22 | sed | ms | 74.8627 | 129.005 | 1.5040 | 1.7232 | 1.6873–1.7340 | same | `suites/results/cli.json` |
| bsed_log_sub_info | 30 | blood-0.0.22 | sed | ms | 79.3417 | 235.014 | 2.0130 | 2.9620 | 2.9402–2.9815 | same | `suites/results/cli.json` |
| bsed_log_sub_info_stdin | 30 | blood-0.0.22 | sed | ms | 80.8978 | 234.882 | 2.8040 | 2.9034 | 2.8728–2.9551 | same | `suites/results/cli.json` |
| bdiff_unified50k | 30 | blood-0.0.22 | diff | ms | 3.54406 | 9.50352 | 2.1370 | 2.6815 | 2.6505–2.7604 | same | `suites/results/cli.json` |
| bdiff_unified50k_git | 30 | blood-0.0.22 | git-diff-myers | ms | 3.64965 | 17.7802 | 4.5070 | 4.8718 | 4.8021–5.0079 | same | `suites/results/cli.json` |
| bdiff_unified250k | 30 | blood-0.0.22 | diff | ms | 7.42364 | 46.1497 | 5.4600 | 6.2166 | 6.1091–6.6847 | same | `suites/results/cli.json` |
| bdiff_unified250k_git | 30 | blood-0.0.22 | git-diff-myers | ms | 7.16136 | 94.032 | 10.6460 | 13.1305 | 12.6534–13.7450 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_pub_fn_mt | 30 | blood-0.0.22 | rg-14.1.0 | ms | 14.4427 | 24.5703 | 1.0700 | 1.7012 | 1.6334–1.7365 | same | `suites/results/cli-mt.json` |
| bgrep-supp/compiler_lineage_mt | 30 | blood-0.0.22 | rg-14.1.0 | ms | 13.4003 | 10.3947 | 1.1090 | 0.7757 | 0.7352–0.8131 | same | `suites/results/cli-mt.json` |
| bgrep-supp/compiler_rare_mt | 30 | blood-0.0.22 | rg-14.1.0 | ms | 12.4826 | 9.01314 | 1.0580 | 0.7221 | 0.6869–0.7571 | same | `suites/results/cli-mt.json` |
| bgrep-supp/corpus_tree_count_mt_nosort | 30 | blood-0.0.22 | rg-14.1.0 | ms | 10.9273 | 16.1004 | 1.4910 | 1.4734 | 1.4383–1.5017 | same | `suites/results/cli-mt.json` |
| bgrep-supp/corpus_tree_count_sorted_mt | 30 | blood-0.0.22 | rg-14.1.0 | ms | 10.6486 | 79.4595 | 4.8640 | 7.4619 | 7.3971–7.5993 | same | `suites/results/cli-mt.json` |
| bgrep-supp/corpus_log_count_mt | 30 | blood-0.0.22 | rg-14.1.0 | ms | 4.42769 | 5.40575 | 2.0640 | 1.2209 | 1.1950–1.2480 | same | `suites/results/cli-mt.json` |

## Command-line geometric means

Group by executable, including supplemental, multithreaded and film rows. Each receipt row counts once, even when a tool or input recurs.

| Case | N | Engine | Reference | Published | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bawk | 3 | blood-0.0.22 | receipt rivals | 2.6510 | 2.6060 | 2.5671–2.6374 | `suites/results/cli.json` |
| bdiff | 5 | blood-0.0.22 | receipt rivals | 4.4313 | 4.8939 | 4.8213–5.0084 | `suites/results/cli.json` |
| bdu | 3 | blood-0.0.22 | receipt rivals | 1.0307 | 1.0697 | 1.0582–1.0827 | `suites/results/cli.json` |
| bgrep | 21 | blood-0.0.22 | receipt rivals | 1.5499 | 1.5192 | 1.5101–1.5260 | `suites/results/cli-mt.json`, `suites/results/cli.json` |
| bhash | 2 | blood-0.0.22 | receipt rivals | 1.0940 | 1.1223 | 1.1160–1.1268 | `suites/results/cli.json` |
| bjq | 4 | blood-0.0.22 | receipt rivals | 12.4647 | 11.3984 | 11.2670–11.5629 | `suites/results/cli.json` |
| bsed | 8 | blood-0.0.22 | receipt rivals | 3.2171 | 2.4432 | 2.4166–2.4811 | `suites/results/cli.json` |
| bsort | 5 | blood-0.0.22 | receipt rivals | 6.7024 | 5.2655 | 5.1898–5.3217 | `suites/results/cli.json` |
| bwc | 3 | blood-0.0.22 | receipt rivals | 3.5227 | 3.9618 | 3.8626–4.0706 | `suites/results/cli.json` |

## Other ripgrep builds and options

These rows are excluded from the tool means.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Stdout hash | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bgrep/log_count | 30 | blood-0.0.22 | rg-16.0.0 | ms | 4.94959 | 5.99066 | 1.2103 | 1.1634–1.2457 | same | `suites/results/cli.json` |
| bgrep/log_count | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 4.94959 | 5.65526 | 1.1426 | 1.0835–1.1831 | same | `suites/results/cli.json` |
| bgrep/tree_count | 30 | blood-0.0.22 | rg-16.0.0 | ms | 48.9534 | 79.3159 | 1.6202 | 1.5808–1.6547 | same | `suites/results/cli.json` |
| bgrep/tree_count | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 48.9534 | 78.1365 | 1.5961 | 1.5545–1.6399 | same | `suites/results/cli.json` |
| bgrep/tree_count | 30 | blood-0.0.22 | rg-14.1.0-nosort | ms | 48.9534 | 77.3912 | 1.5809 | 1.5442–1.6270 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_pub_fn_1t_pipe | 30 | blood-0.0.22 | rg-16.0.0 | ms | 29.3368 | 40.9006 | 1.3942 | 1.3464–1.4206 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_pub_fn_1t_pipe | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 29.3368 | 39.6459 | 1.3514 | 1.3120–1.3745 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_lineage_1t_pipe | 30 | blood-0.0.22 | rg-16.0.0 | ms | 23.9051 | 30.6762 | 1.2832 | 1.2620–1.3076 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_lineage_1t_pipe | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 23.9051 | 29.7007 | 1.2424 | 1.2196–1.2611 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_rare_1t_pipe | 30 | blood-0.0.22 | rg-16.0.0 | ms | 22.6468 | 30.1055 | 1.3294 | 1.3025–1.3557 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_rare_1t_pipe | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 22.6468 | 28.8194 | 1.2726 | 1.2461–1.3117 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_tree_count_1t | 30 | blood-0.0.22 | rg-16.0.0 | ms | 54.3503 | 85.8566 | 1.5797 | 1.5518–1.5983 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_tree_count_1t | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 54.3503 | 83.6084 | 1.5383 | 1.5106–1.5643 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_count_1t_pipe | 30 | blood-0.0.22 | rg-16.0.0 | ms | 6.26167 | 7.62201 | 1.2172 | 1.1992–1.2351 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_count_1t_pipe | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 6.26167 | 7.25837 | 1.1592 | 1.1414–1.1735 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_pub_fn_1t | 30 | blood-0.0.22 | rg-16.0.0 | ms | 32.7007 | 44.5284 | 1.3617 | 1.3333–1.3979 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_pub_fn_1t | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 32.7007 | 43.5302 | 1.3312 | 1.3057–1.3609 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_lineage_1t | 30 | blood-0.0.22 | rg-16.0.0 | ms | 25.8766 | 33.6053 | 1.2987 | 1.2855–1.3318 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_lineage_1t | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 25.8766 | 32.4898 | 1.2556 | 1.2430–1.2720 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_rare_1t | 30 | blood-0.0.22 | rg-16.0.0 | ms | 22.8281 | 30.3369 | 1.3289 | 1.2720–1.3482 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_rare_1t | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 22.8281 | 29.4233 | 1.2889 | 1.2391–1.3151 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_count_1t | 30 | blood-0.0.22 | rg-16.0.0 | ms | 5.28007 | 6.49779 | 1.2306 | 1.2020–1.2505 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_count_1t | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 5.28007 | 6.15489 | 1.1657 | 1.1387–1.1798 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_regex_1t_count | 30 | blood-0.0.22 | rg-16.0.0 | ms | 10.8328 | 34.4496 | 3.1801 | 3.1584–3.1962 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_regex_1t_count | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 10.8328 | 33.91 | 3.1303 | 3.0979–3.1492 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_regex_1t_pipe | 30 | blood-0.0.22 | rg-16.0.0 | ms | 17.5795 | 41.36 | 2.3527 | 2.3108–2.4780 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_regex_1t_pipe | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 17.5795 | 41.6093 | 2.3669 | 2.3128–2.4360 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_regex_error_ms_1t | 30 | blood-0.0.22 | rg-16.0.0 | ms | 8.48476 | 9.43862 | 1.1124 | 1.1020–1.1248 | same | `suites/results/cli.json` |
| bgrep-supp/corpus_log_regex_error_ms_1t | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 8.48476 | 9.01669 | 1.0627 | 1.0495–1.0761 | same | `suites/results/cli.json` |
| bgrep_log_count | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 5.77123 | 6.67532 | 1.1567 | 1.1461–1.1756 | same | `suites/results/cli.json` |
| bgrep-supp/compiler_pub_fn_mt | 30 | blood-0.0.22 | rg-16.0.0 | ms | 14.4427 | 26.4123 | 1.8288 | 1.7567–1.8736 | same | `suites/results/cli-mt.json` |
| bgrep-supp/compiler_pub_fn_mt | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 14.4427 | 25.7348 | 1.7819 | 1.7183–1.8311 | same | `suites/results/cli-mt.json` |
| bgrep-supp/compiler_lineage_mt | 30 | blood-0.0.22 | rg-16.0.0 | ms | 13.4003 | 10.4041 | 0.7764 | 0.7387–0.8141 | same | `suites/results/cli-mt.json` |
| bgrep-supp/compiler_lineage_mt | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 13.4003 | 10.0724 | 0.7517 | 0.7100–0.7964 | same | `suites/results/cli-mt.json` |
| bgrep-supp/compiler_rare_mt | 30 | blood-0.0.22 | rg-16.0.0 | ms | 12.4826 | 8.96448 | 0.7182 | 0.6855–0.7459 | same | `suites/results/cli-mt.json` |
| bgrep-supp/compiler_rare_mt | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 12.4826 | 8.87991 | 0.7114 | 0.7016–0.7360 | same | `suites/results/cli-mt.json` |
| bgrep-supp/corpus_tree_count_mt_nosort | 30 | blood-0.0.22 | rg-16.0.0 | ms | 10.9273 | 15.669 | 1.4339 | 1.4137–1.4654 | same | `suites/results/cli-mt.json` |
| bgrep-supp/corpus_tree_count_mt_nosort | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 10.9273 | 15.8645 | 1.4518 | 1.4109–1.4738 | same | `suites/results/cli-mt.json` |
| bgrep-supp/corpus_tree_count_sorted_mt | 30 | blood-0.0.22 | rg-16.0.0 | ms | 10.6486 | 77.7249 | 7.2990 | 7.2090–7.4430 | same | `suites/results/cli-mt.json` |
| bgrep-supp/corpus_tree_count_sorted_mt | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 10.6486 | 77.1216 | 7.2424 | 7.1256–7.3741 | same | `suites/results/cli-mt.json` |
| bgrep-supp/corpus_tree_count_sorted_mt | 30 | blood-0.0.22 | rg-14.1.0-nosort | ms | 10.6486 | 14.1405 | 1.3279 | 1.3126–1.3568 | same | `suites/results/cli-mt.json` |
| bgrep-supp/corpus_log_count_mt | 30 | blood-0.0.22 | rg-16.0.0 | ms | 4.42769 | 5.2397 | 1.1834 | 1.1551–1.2241 | same | `suites/results/cli-mt.json` |
| bgrep-supp/corpus_log_count_mt | 30 | blood-0.0.22 | rg-16.0.0-lto-native | ms | 4.42769 | 4.99606 | 1.1284 | 1.0943–1.1520 | same | `suites/results/cli-mt.json` |

## 7. Pixel restoration

Internal sort time. Slow means at least 4.0 ms on this desktop, a descriptive cutoff chosen after seeing the distributions. Shares count individual engine runs. No runs were removed. The look and cross files use the fourth column and match Rust by placement or by build origin and input method. The source pooled three seeds and included Rattle, absent here.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Slow engine | Slow ref. | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pixel-restore/seed-42 | 30 | rust-1.100.1-musl | rust-1.100.1-gnu | ms | 3.68281 | 3.65164 | 0.9915 | 0.9469–1.0309 | 6/30 (20.0%) | 5/30 (16.7%) | `suites/results/pixels.json` |
| pixel-restore/seed-42 | 30 | blood-0.0.19 | rust-1.100.1-gnu | ms | 4.48366 | 3.65164 | 0.8144 | 0.7925–0.8654 | 21/30 (70.0%) | 5/30 (16.7%) | `suites/results/pixels.json` |
| pixel-restore/seed-42 | 30 | blood-0.0.22 | rust-1.100.1-gnu | ms | 4.50357 | 3.65164 | 0.8108 | 0.7917–0.8792 | 23/30 (76.7%) | 5/30 (16.7%) | `suites/results/pixels.json` |
| pixel-restore/seed-314 | 30 | rust-1.100.1-musl | rust-1.100.1-gnu | ms | 3.31061 | 3.33626 | 1.0077 | 0.9757–1.0365 | 3/30 (10.0%) | 2/30 (6.7%) | `suites/results/pixels.json` |
| pixel-restore/seed-314 | 30 | blood-0.0.19 | rust-1.100.1-gnu | ms | 4.14458 | 3.33626 | 0.8050 | 0.7863–0.8296 | 23/30 (76.7%) | 2/30 (6.7%) | `suites/results/pixels.json` |
| pixel-restore/seed-314 | 30 | blood-0.0.22 | rust-1.100.1-gnu | ms | 4.19417 | 3.33626 | 0.7955 | 0.7795–0.8265 | 21/30 (70.0%) | 2/30 (6.7%) | `suites/results/pixels.json` |
| pixel-restore/seed-2026 | 30 | rust-1.100.1-musl | rust-1.100.1-gnu | ms | 3.54755 | 3.57843 | 1.0087 | 0.9861–1.0276 | 3/30 (10.0%) | 2/30 (6.7%) | `suites/results/pixels.json` |
| pixel-restore/seed-2026 | 30 | blood-0.0.19 | rust-1.100.1-gnu | ms | 4.46815 | 3.57843 | 0.8009 | 0.7816–0.8320 | 24/30 (80.0%) | 2/30 (6.7%) | `suites/results/pixels.json` |
| pixel-restore/seed-2026 | 30 | blood-0.0.22 | rust-1.100.1-gnu | ms | 4.43002 | 3.57843 | 0.8078 | 0.7871–0.8911 | 20/30 (66.7%) | 2/30 (6.7%) | `suites/results/pixels.json` |
| pixel-restore/seed-42 | 30 | rust-1.100.1-musl | rust-1.100.1-gnu | ms | 3.52345 | 3.54273 | 1.0055 | 0.9112–1.0407 | 8/30 (26.7%) | 6/30 (20.0%) | `suites/results/pixels-again.json` |
| pixel-restore/seed-42 | 30 | blood-0.0.19 | rust-1.100.1-gnu | ms | 3.42458 | 3.54273 | 1.0345 | 0.9788–1.0940 | 5/30 (16.7%) | 6/30 (20.0%) | `suites/results/pixels-again.json` |
| pixel-restore/seed-42 | 30 | blood-0.0.22 | rust-1.100.1-gnu | ms | 3.31834 | 3.54273 | 1.0676 | 1.0132–1.1114 | 5/30 (16.7%) | 6/30 (20.0%) | `suites/results/pixels-again.json` |
| pixel-restore/seed-314 | 30 | rust-1.100.1-musl | rust-1.100.1-gnu | ms | 3.57501 | 3.53948 | 0.9901 | 0.9542–1.0371 | 2/30 (6.7%) | 8/30 (26.7%) | `suites/results/pixels-again.json` |
| pixel-restore/seed-314 | 30 | blood-0.0.19 | rust-1.100.1-gnu | ms | 4.0833 | 3.53948 | 0.8668 | 0.8241–0.9507 | 16/30 (53.3%) | 8/30 (26.7%) | `suites/results/pixels-again.json` |
| pixel-restore/seed-314 | 30 | blood-0.0.22 | rust-1.100.1-gnu | ms | 3.37518 | 3.53948 | 1.0487 | 0.9816–1.1020 | 7/30 (23.3%) | 8/30 (26.7%) | `suites/results/pixels-again.json` |
| pixel-restore/seed-2026 | 30 | rust-1.100.1-musl | rust-1.100.1-gnu | ms | 3.37462 | 3.39721 | 1.0067 | 0.9695–1.0793 | 4/30 (13.3%) | 7/30 (23.3%) | `suites/results/pixels-again.json` |
| pixel-restore/seed-2026 | 30 | blood-0.0.19 | rust-1.100.1-gnu | ms | 4.09672 | 3.39721 | 0.8293 | 0.8015–1.0848 | 16/30 (53.3%) | 7/30 (23.3%) | `suites/results/pixels-again.json` |
| pixel-restore/seed-2026 | 30 | blood-0.0.22 | rust-1.100.1-gnu | ms | 3.24422 | 3.39721 | 1.0472 | 0.9756–1.1280 | 5/30 (16.7%) | 7/30 (23.3%) | `suites/results/pixels-again.json` |
| pixel-restore/seed-42 | 30 | rust-1.100.1-musl | rust-1.100.1-gnu | ms | 3.28154 | 3.23558 | 0.9860 | 0.9432–1.0040 | 2/30 (6.7%) | 0/30 (0.0%) | `suites/results/pixels-again-anycore.json` |
| pixel-restore/seed-42 | 30 | blood-0.0.19 | rust-1.100.1-gnu | ms | 3.17492 | 3.23558 | 1.0191 | 0.9598–1.0481 | 7/30 (23.3%) | 0/30 (0.0%) | `suites/results/pixels-again-anycore.json` |
| pixel-restore/seed-42 | 30 | blood-0.0.22 | rust-1.100.1-gnu | ms | 3.15616 | 3.23558 | 1.0252 | 1.0007–1.0456 | 3/30 (10.0%) | 0/30 (0.0%) | `suites/results/pixels-again-anycore.json` |
| seed-42 | 40 | blood-0.0.19 malloc | rust malloc | ms | 3.72768 | 4.00991 | 1.0757 | 1.0229–1.1087 | 11/40 (27.5%) | 20/40 (50.0%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | blood-0.0.19-wrap malloc | rust malloc | ms | 3.6559 | 4.00991 | 1.0968 | 1.0190–1.1255 | 10/40 (25.0%) | 20/40 (50.0%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | blood-0.0.22 malloc | rust malloc | ms | 3.92048 | 4.00991 | 1.0228 | 0.9568–1.0982 | 16/40 (40.0%) | 20/40 (50.0%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | blood-0.0.22-wrap malloc | rust malloc | ms | 3.66725 | 4.00991 | 1.0934 | 1.0528–1.1191 | 8/40 (20.0%) | 20/40 (50.0%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | rust-overflow malloc | rust malloc | ms | 4.16711 | 4.00991 | 0.9623 | 0.8780–1.0073 | 26/40 (65.0%) | 20/40 (50.0%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | rust-v3 malloc | rust malloc | ms | 3.93466 | 4.00991 | 1.0191 | 0.9395–1.0440 | 19/40 (47.5%) | 20/40 (50.0%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | blood-0.0.19 page+0 | rust page+0 | ms | 3.70546 | 3.94567 | 1.0648 | 0.9957–1.1206 | 14/40 (35.0%) | 17/40 (42.5%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | blood-0.0.19-wrap page+0 | rust page+0 | ms | 3.71304 | 3.94567 | 1.0627 | 1.0332–1.1211 | 9/40 (22.5%) | 17/40 (42.5%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | blood-0.0.22 page+0 | rust page+0 | ms | 3.70677 | 3.94567 | 1.0645 | 1.0180–1.1198 | 12/40 (30.0%) | 17/40 (42.5%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | blood-0.0.22-wrap page+0 | rust page+0 | ms | 3.67147 | 3.94567 | 1.0747 | 1.0418–1.1292 | 7/40 (17.5%) | 17/40 (42.5%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | rust-overflow page+0 | rust page+0 | ms | 4.14289 | 3.94567 | 0.9524 | 0.9149–0.9973 | 27/40 (67.5%) | 17/40 (42.5%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | rust-v3 page+0 | rust page+0 | ms | 4.15752 | 3.94567 | 0.9490 | 0.8997–1.0250 | 24/40 (60.0%) | 17/40 (42.5%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | blood-0.0.22 page+16 | rust page+16 | ms | 3.7591 | 3.96047 | 1.0536 | 1.0028–1.0869 | 13/40 (32.5%) | 19/40 (47.5%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | blood-0.0.22 spread | rust spread | ms | 3.97607 | 4.03887 | 1.0158 | 0.9541–1.1308 | 19/40 (47.5%) | 21/40 (52.5%) | `suites/results/pixels-look.json` |
| seed-42 | 40 | desktop blood-0.0.22, file | desktop rust, file | ms | 3.16479 | 3.37386 | 1.0661 | 1.0380–1.0891 | 4/40 (10.0%) | 5/40 (12.5%) | `suites/results/pixels-cross.json` |
| seed-42 | 40 | desktop blood-0.0.19, file | desktop rust, file | ms | 3.18413 | 3.37386 | 1.0596 | 1.0227–1.0919 | 7/40 (17.5%) | 5/40 (12.5%) | `suites/results/pixels-cross.json` |
| seed-42 | 40 | vps blood-0.0.22, file | vps rust, file | ms | 3.20398 | 3.36049 | 1.0489 | 1.0275–1.0652 | 3/40 (7.5%) | 1/40 (2.5%) | `suites/results/pixels-cross.json` |
| seed-42 | 40 | vps blood-0.0.19, file | vps rust, file | ms | 3.14626 | 3.36049 | 1.0681 | 1.0429–1.0975 | 1/40 (2.5%) | 1/40 (2.5%) | `suites/results/pixels-cross.json` |
| seed-42 | 40 | desktop blood-0.0.22, pipe | desktop rust, pipe | ms | 3.14501 | 3.37321 | 1.0726 | 1.0472–1.0857 | 1/40 (2.5%) | 2/40 (5.0%) | `suites/results/pixels-cross.json` |
| seed-42 | 40 | desktop blood-0.0.19, pipe | desktop rust, pipe | ms | 3.22068 | 3.37321 | 1.0474 | 0.9651–1.0740 | 10/40 (25.0%) | 2/40 (5.0%) | `suites/results/pixels-cross.json` |
| seed-42 | 40 | vps blood-0.0.22, pipe | vps rust, pipe | ms | 3.22364 | 3.35688 | 1.0413 | 1.0014–1.0644 | 3/40 (7.5%) | 3/40 (7.5%) | `suites/results/pixels-cross.json` |
| seed-42 | 40 | vps blood-0.0.19, pipe | vps rust, pipe | ms | 3.17617 | 3.35688 | 1.0569 | 1.0276–1.0744 | 1/40 (2.5%) | 3/40 (7.5%) | `suites/results/pixels-cross.json` |

## Langbench

Published times refer to Blood 0.0.21, Clang 21 or Rust 1.94.1. Only the measured subset is shown.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Published | Local | 95% interval | Stdout hash | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| raster2d/tiger | 30 | blood-0.0.19 | cpp-clang18 | ms | 27.7377 | 22.2471 | 0.7654 | 0.8021 | 0.7981–0.8073 | same | `suites/results/langbench.json` |
| raster2d/tiger | 30 | blood-0.0.19 | rust-1.100.1 | ms | 27.7377 | 23.9706 | 0.8520 | 0.8642 | 0.8592–0.8688 | same | `suites/results/langbench.json` |
| raster2d/tiger | 30 | blood-0.0.21 | cpp-clang18 | ms | 26.608 | 22.2471 | 0.7654 | 0.8361 | 0.8304–0.8412 | same | `suites/results/langbench.json` |
| raster2d/tiger | 30 | blood-0.0.21 | rust-1.100.1 | ms | 26.608 | 23.9706 | 0.8520 | 0.9009 | 0.8953–0.9035 | same | `suites/results/langbench.json` |
| raster2d/tiger | 30 | blood-0.0.22 | cpp-clang18 | ms | 26.6825 | 22.2471 | 0.7654 | 0.8338 | 0.8281–0.8390 | same | `suites/results/langbench.json` |
| raster2d/tiger | 30 | blood-0.0.22 | rust-1.100.1 | ms | 26.6825 | 23.9706 | 0.8520 | 0.8984 | 0.8919–0.9033 | same | `suites/results/langbench.json` |
| mini-wasm/coremark | 30 | blood-0.0.19 | cpp-clang18 | ms | 57.2949 | 40.7267 | 0.7434 | 0.7108 | 0.7082–0.7144 | same | `suites/results/langbench.json` |
| mini-wasm/coremark | 30 | blood-0.0.19 | rust-1.100.1 | ms | 57.2949 | 44.221 | 0.8669 | 0.7718 | 0.7684–0.7773 | same | `suites/results/langbench.json` |
| mini-wasm/coremark | 30 | blood-0.0.21 | cpp-clang18 | ms | 56.2483 | 40.7267 | 0.7434 | 0.7241 | 0.7184–0.7270 | same | `suites/results/langbench.json` |
| mini-wasm/coremark | 30 | blood-0.0.21 | rust-1.100.1 | ms | 56.2483 | 44.221 | 0.8669 | 0.7862 | 0.7810–0.7910 | same | `suites/results/langbench.json` |
| mini-wasm/coremark | 30 | blood-0.0.22 | cpp-clang18 | ms | 56.3732 | 40.7267 | 0.7434 | 0.7224 | 0.7194–0.7262 | same | `suites/results/langbench.json` |
| mini-wasm/coremark | 30 | blood-0.0.22 | rust-1.100.1 | ms | 56.3732 | 44.221 | 0.8669 | 0.7844 | 0.7805–0.7905 | same | `suites/results/langbench.json` |
| mini-sql/tpch | 30 | blood-0.0.19 | cpp-clang18 | ms | 91.1634 | 88.8283 | 0.8308 | 0.9744 | 0.9532–0.9891 | same | `suites/results/langbench.json` |
| mini-sql/tpch | 30 | blood-0.0.19 | rust-1.100.1 | ms | 91.1634 | 92.4764 | 0.9426 | 1.0144 | 0.9904–1.0422 | same | `suites/results/langbench.json` |
| mini-sql/tpch | 30 | blood-0.0.21 | cpp-clang18 | ms | 90.7051 | 88.8283 | 0.8308 | 0.9793 | 0.9539–0.9918 | same | `suites/results/langbench.json` |
| mini-sql/tpch | 30 | blood-0.0.21 | rust-1.100.1 | ms | 90.7051 | 92.4764 | 0.9426 | 1.0195 | 0.9913–1.0446 | same | `suites/results/langbench.json` |
| mini-sql/tpch | 30 | blood-0.0.22 | cpp-clang18 | ms | 92.2667 | 88.8283 | 0.8308 | 0.9627 | 0.9388–0.9772 | same | `suites/results/langbench.json` |
| mini-sql/tpch | 30 | blood-0.0.22 | rust-1.100.1 | ms | 92.2667 | 92.4764 | 0.9426 | 1.0023 | 0.9809–1.0235 | same | `suites/results/langbench.json` |
| mini-uv/crates-10k | 30 | blood-0.0.19 | cpp-clang18 | ms | 47.2366 | 58.4086 | 1.0931 | 1.2365 | 1.2290–1.2493 | same | `suites/results/langbench.json` |
| mini-uv/crates-10k | 30 | blood-0.0.19 | rust-1.100.1 | ms | 47.2366 | 56.3054 | 0.9890 | 1.1920 | 1.1838–1.2063 | same | `suites/results/langbench.json` |
| mini-uv/crates-10k | 30 | blood-0.0.21 | cpp-clang18 | ms | 45.8329 | 58.4086 | 1.0931 | 1.2744 | 1.2686–1.2826 | same | `suites/results/langbench.json` |
| mini-uv/crates-10k | 30 | blood-0.0.21 | rust-1.100.1 | ms | 45.8329 | 56.3054 | 0.9890 | 1.2285 | 1.2215–1.2392 | same | `suites/results/langbench.json` |
| mini-uv/crates-10k | 30 | blood-0.0.22 | cpp-clang18 | ms | 45.5398 | 58.4086 | 1.0931 | 1.2826 | 1.2760–1.2905 | same | `suites/results/langbench.json` |
| mini-uv/crates-10k | 30 | blood-0.0.22 | rust-1.100.1 | ms | 45.5398 | 56.3054 | 0.9890 | 1.2364 | 1.2284–1.2477 | same | `suites/results/langbench.json` |
| cdcl-sat/3col120_5_2 | 30 | blood-0.0.19 | cpp-clang18 | ms | 178.307 | 153.33 | 0.9536 | 0.8599 | 0.8558–0.8621 | same | `suites/results/langbench.json` |
| cdcl-sat/3col120_5_2 | 30 | blood-0.0.19 | rust-1.100.1 | ms | 178.307 | 156.657 | 1.0177 | 0.8786 | 0.8745–0.8827 | same | `suites/results/langbench.json` |
| cdcl-sat/3col120_5_2 | 30 | blood-0.0.21 | cpp-clang18 | ms | 165.519 | 153.33 | 0.9536 | 0.9264 | 0.9235–0.9278 | same | `suites/results/langbench.json` |
| cdcl-sat/3col120_5_2 | 30 | blood-0.0.21 | rust-1.100.1 | ms | 165.519 | 156.657 | 1.0177 | 0.9465 | 0.9438–0.9509 | same | `suites/results/langbench.json` |
| cdcl-sat/3col120_5_2 | 30 | blood-0.0.22 | cpp-clang18 | ms | 165.866 | 153.33 | 0.9536 | 0.9244 | 0.9217–0.9261 | same | `suites/results/langbench.json` |
| cdcl-sat/3col120_5_2 | 30 | blood-0.0.22 | rust-1.100.1 | ms | 165.866 | 156.657 | 1.0177 | 0.9445 | 0.9415–0.9490 | same | `suites/results/langbench.json` |
| cdcl-sat/3col160_5_6 | 30 | blood-0.0.19 | cpp-clang18 | ms | 94.4753 | 79.7784 | 0.9419 | 0.8444 | 0.8417–0.8476 | same | `suites/results/langbench.json` |
| cdcl-sat/3col160_5_6 | 30 | blood-0.0.19 | rust-1.100.1 | ms | 94.4753 | 81.0896 | 1.0133 | 0.8583 | 0.8548–0.8605 | same | `suites/results/langbench.json` |
| cdcl-sat/3col160_5_6 | 30 | blood-0.0.21 | cpp-clang18 | ms | 86.6611 | 79.7784 | 0.9419 | 0.9206 | 0.9173–0.9252 | same | `suites/results/langbench.json` |
| cdcl-sat/3col160_5_6 | 30 | blood-0.0.21 | rust-1.100.1 | ms | 86.6611 | 81.0896 | 1.0133 | 0.9357 | 0.9317–0.9400 | same | `suites/results/langbench.json` |
| cdcl-sat/3col160_5_6 | 30 | blood-0.0.22 | cpp-clang18 | ms | 87.0995 | 79.7784 | 0.9419 | 0.9159 | 0.9137–0.9211 | same | `suites/results/langbench.json` |
| cdcl-sat/3col160_5_6 | 30 | blood-0.0.22 | rust-1.100.1 | ms | 87.0995 | 81.0896 | 1.0133 | 0.9310 | 0.9282–0.9361 | same | `suites/results/langbench.json` |
| zlib/silesia | 30 | blood-0.0.19 | cpp-clang18 | ms | 1286.99 | 1226.83 | 0.9873 | 0.9533 | 0.9394–1.0012 | same | `suites/results/langbench.json` |
| zlib/silesia | 30 | blood-0.0.19 | rust-1.100.1 | ms | 1286.99 | 1269.55 | 0.9854 | 0.9864 | 0.9743–1.0309 | same | `suites/results/langbench.json` |
| zlib/silesia | 30 | blood-0.0.21 | cpp-clang18 | ms | 1289.12 | 1226.83 | 0.9873 | 0.9517 | 0.9327–0.9956 | same | `suites/results/langbench.json` |
| zlib/silesia | 30 | blood-0.0.21 | rust-1.100.1 | ms | 1289.12 | 1269.55 | 0.9854 | 0.9848 | 0.9654–1.0331 | same | `suites/results/langbench.json` |
| zlib/silesia | 30 | blood-0.0.22 | cpp-clang18 | ms | 1288.71 | 1226.83 | 0.9873 | 0.9520 | 0.9381–0.9859 | same | `suites/results/langbench.json` |
| zlib/silesia | 30 | blood-0.0.22 | rust-1.100.1 | ms | 1288.71 | 1269.55 | 0.9854 | 0.9851 | 0.9526–1.0303 | same | `suites/results/langbench.json` |
| zlib/synthetic | 30 | blood-0.0.19 | cpp-clang18 | ms | 24.6024 | 24.741 | 1.0259 | 1.0056 | 0.9928–1.0138 | same | `suites/results/langbench.json` |
| zlib/synthetic | 30 | blood-0.0.19 | rust-1.100.1 | ms | 24.6024 | 25.2439 | 1.0277 | 1.0261 | 1.0120–1.0346 | same | `suites/results/langbench.json` |
| zlib/synthetic | 30 | blood-0.0.21 | cpp-clang18 | ms | 24.5857 | 24.741 | 1.0259 | 1.0063 | 1.0023–1.0149 | same | `suites/results/langbench.json` |
| zlib/synthetic | 30 | blood-0.0.21 | rust-1.100.1 | ms | 24.5857 | 25.2439 | 1.0277 | 1.0268 | 1.0217–1.0365 | same | `suites/results/langbench.json` |
| zlib/synthetic | 30 | blood-0.0.22 | cpp-clang18 | ms | 24.5668 | 24.741 | 1.0259 | 1.0071 | 1.0024–1.0144 | same | `suites/results/langbench.json` |
| zlib/synthetic | 30 | blood-0.0.22 | rust-1.100.1 | ms | 24.5668 | 25.2439 | 1.0277 | 1.0276 | 1.0219–1.0355 | same | `suites/results/langbench.json` |

## Bloodlab

Milliseconds per replay. The published Blood build was 0.0.20, absent here.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Published | Local | 95% interval | Stdout hash | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| replay-verify 98 s game x1000 | 30 | blood-0.0.19 | rust-1.100.1-default | ms | 2.921 | 2.8965 | 1.1519 | 0.9916 | 0.9168–1.0321 | same | `suites/results/bloodlab.json` |
| replay-verify 98 s game x1000 | 30 | blood-0.0.19 | rust-1.100.1-overflow-checks | ms | 2.921 | 2.997 | 1.0076 | 1.0260 | 0.9797–1.0808 | same | `suites/results/bloodlab.json` |
| replay-verify 98 s game x1000 | 30 | blood-0.0.21 | rust-1.100.1-default | ms | 2.9405 | 2.8965 | 1.1519 | 0.9850 | 0.9236–1.0243 | same | `suites/results/bloodlab.json` |
| replay-verify 98 s game x1000 | 30 | blood-0.0.21 | rust-1.100.1-overflow-checks | ms | 2.9405 | 2.997 | 1.0076 | 1.0192 | 0.9650–1.0731 | same | `suites/results/bloodlab.json` |
| replay-verify 98 s game x1000 | 30 | blood-0.0.22 | rust-1.100.1-default | ms | 3.1005 | 2.8965 | 1.1519 | 0.9342 | 0.8898–1.0092 | same | `suites/results/bloodlab.json` |
| replay-verify 98 s game x1000 | 30 | blood-0.0.22 | rust-1.100.1-overflow-checks | ms | 3.1005 | 2.997 | 1.0076 | 0.9666 | 0.9329–1.0663 | same | `suites/results/bloodlab.json` |

## Hex dump

Four allowed CPUs versus unrestricted scheduling on 16 logical CPUs. Actual worker counts are unknown. Inputs are stand-ins. Output was checked separately and timing used /dev/null.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Published | Local | 95% interval | Stdout hash | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hexyl ascii64 --color=never | 30 | blood-0.0.19 | rust-idiomatic | ms | 40.9436 | 20.7746 | 0.6597 | 0.5074 | 0.5031–0.5156 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl ascii64 --color=never | 30 | blood-0.0.19 | rust-nostd | ms | 40.9436 | 19.4054 | 0.4958 | 0.4740 | 0.4517–0.4806 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl ascii64 --color=never | 30 | blood-0.0.22 | rust-idiomatic | ms | 40.8395 | 20.7746 | 0.6597 | 0.5087 | 0.5043–0.5162 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl ascii64 --color=never | 30 | blood-0.0.22 | rust-nostd | ms | 40.8395 | 19.4054 | 0.4958 | 0.4752 | 0.4531–0.4817 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.19 | rust-idiomatic | ms | 58.6688 | 26.6185 | 0.4414 | 0.4537 | 0.4501–0.4578 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.19 | rust-nostd | ms | 58.6688 | 28.5905 | 0.3646 | 0.4873 | 0.4834–0.4917 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.22 | rust-idiomatic | ms | 58.2587 | 26.6185 | 0.4414 | 0.4569 | 0.4524–0.4611 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.22 | rust-nostd | ms | 58.2587 | 28.5905 | 0.3646 | 0.4908 | 0.4856–0.4958 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 154.199 | 53.2241 | 0.3408 | 0.3452 | 0.3429–0.3466 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 154.199 | 61.9113 | 0.4094 | 0.4015 | 0.3937–0.4148 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 155.188 | 53.2241 | 0.3408 | 0.3430 | 0.3402–0.3449 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 155.188 | 61.9113 | 0.4094 | 0.3989 | 0.3910–0.4127 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl ascii64 --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 153.459 | 53.382 | 0.3920 | 0.3479 | 0.3451–0.3503 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl ascii64 --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 153.459 | 60.4511 | 0.6034 | 0.3939 | 0.3899–0.4050 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl ascii64 --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 155.182 | 53.382 | 0.3920 | 0.3440 | 0.3416–0.3466 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl ascii64 --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 155.182 | 60.4511 | 0.6034 | 0.3895 | 0.3866–0.4006 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.19 | rust-idiomatic | ms | 78.3404 | 21.7303 | 0.3049 | 0.2774 | 0.2711–0.2841 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.19 | rust-nostd | ms | 78.3404 | 22.7631 | 0.6829 | 0.2906 | 0.2778–0.2960 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.22 | rust-idiomatic | ms | 75.022 | 21.7303 | 0.3049 | 0.2897 | 0.2873–0.2959 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.22 | rust-nostd | ms | 75.022 | 22.7631 | 0.6829 | 0.3034 | 0.2916–0.3090 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 -g 4 -e --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 110.417 | 103.3 | 0.8944 | 0.9355 | 0.9314–0.9422 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 -g 4 -e --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 110.417 | 122.665 | — | 1.1109 | 1.0947–1.1247 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 -g 4 -e --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 107.529 | 103.3 | 0.8944 | 0.9607 | 0.9536–0.9695 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 -g 4 -e --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 107.529 | 122.665 | — | 1.1408 | 1.1227–1.1568 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 -b binary --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 105.058 | 99.7009 | 1.0585 | 0.9490 | 0.9394–0.9623 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 -b binary --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 105.058 | 121.763 | — | 1.1590 | 1.1389–1.1822 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 -b binary --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 97.4123 | 99.7009 | 1.0585 | 1.0235 | 1.0129–1.0386 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 -b binary --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 97.4123 | 121.763 | — | 1.2500 | 1.2312–1.2738 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --panels=4 --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 108.695 | 104.787 | 0.7965 | 0.9640 | 0.9573–0.9684 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --panels=4 --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 108.695 | 125.265 | — | 1.1524 | 1.1469–1.1743 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --panels=4 --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 101.258 | 104.787 | 0.7965 | 1.0348 | 1.0274–1.0398 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --panels=4 --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 101.258 | 125.265 | — | 1.2371 | 1.2284–1.2617 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --border=ascii --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 107.113 | 106.703 | 1.0884 | 0.9962 | 0.9870–1.0036 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --border=ascii --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 107.113 | 127.256 | — | 1.1881 | 1.1737–1.2104 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --border=ascii --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 101.815 | 106.703 | 1.0884 | 1.0480 | 1.0243–1.0659 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --border=ascii --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 101.815 | 127.256 | — | 1.2499 | 1.2218–1.2825 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --color-scheme=gradient | 30 | blood-0.0.19 | rust-idiomatic | ms | 103.783 | 118.441 | 1.0856 | 1.1412 | 1.1345–1.1500 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --color-scheme=gradient | 30 | blood-0.0.19 | rust-nostd | ms | 103.783 | 144.702 | — | 1.3943 | 1.3768–1.4079 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --color-scheme=gradient | 30 | blood-0.0.22 | rust-idiomatic | ms | 86.0596 | 118.441 | 1.0856 | 1.3763 | 1.3685–1.3874 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --color-scheme=gradient | 30 | blood-0.0.22 | rust-nostd | ms | 86.0596 | 144.702 | — | 1.6814 | 1.6647–1.6956 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --character-table=braille --color=never | 30 | blood-0.0.19 | rust-idiomatic | ms | 20.1628 | 32.7498 | 2.0242 | 1.6243 | 1.6131–1.6405 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --character-table=braille --color=never | 30 | blood-0.0.19 | rust-nostd | ms | 20.1628 | 65.2864 | — | 3.2380 | 3.1891–3.2752 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --character-table=braille --color=never | 30 | blood-0.0.22 | rust-idiomatic | ms | 20.022 | 32.7498 | 2.0242 | 1.6357 | 1.6179–1.6635 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --character-table=braille --color=never | 30 | blood-0.0.22 | rust-nostd | ms | 20.022 | 65.2864 | — | 3.2607 | 3.2064–3.3173 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --panels=8 -b binary | 30 | blood-0.0.19 | rust-idiomatic | ms | 102.043 | 109.388 | 1.2259 | 1.0720 | 1.0652–1.0816 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --panels=8 -b binary | 30 | blood-0.0.19 | rust-nostd | ms | 102.043 | 124.82 | — | 1.2232 | 1.2160–1.2430 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --panels=8 -b binary | 30 | blood-0.0.22 | rust-idiomatic | ms | 98.6191 | 109.388 | 1.2259 | 1.1092 | 1.1020–1.1171 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl bin16 --panels=8 -b binary | 30 | blood-0.0.22 | rust-nostd | ms | 98.6191 | 124.82 | — | 1.2657 | 1.2568–1.2867 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl startup 0 B --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 2.00573 | 2.11528 | 1.1897 | 1.0546 | 1.0393–1.0921 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl startup 0 B --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 2.00573 | 1.94118 | 0.7414 | 0.9678 | 0.9539–0.9960 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl startup 0 B --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 2.00173 | 2.11528 | 1.1897 | 1.0567 | 1.0316–1.0952 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl startup 0 B --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 2.00173 | 1.94118 | 0.7414 | 0.9698 | 0.9488–0.9826 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl startup 1 MiB --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 7.27249 | 6.277 | 0.9096 | 0.8631 | 0.8417–0.8804 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl startup 1 MiB --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 7.27249 | 6.245 | 0.9096 | 0.8587 | 0.8319–0.8955 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl startup 1 MiB --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 7.07669 | 6.277 | 0.9096 | 0.8870 | 0.8577–0.9082 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl startup 1 MiB --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 7.07669 | 6.245 | 0.9096 | 0.8825 | 0.8535–0.9210 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl stdin pipe 16 MiB --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 140.645 | 49.7615 | 0.3217 | 0.3538 | 0.3516–0.3549 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl stdin pipe 16 MiB --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 140.645 | 53.2674 | — | 0.3787 | 0.3772–0.3800 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl stdin pipe 16 MiB --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 138.388 | 49.7615 | 0.3217 | 0.3596 | 0.3566–0.3609 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl stdin pipe 16 MiB --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 138.388 | 53.2674 | — | 0.3849 | 0.3826–0.3861 | same | `suites/results/bhexyl-4cores-all.json` |
| hexyl ascii64 --color=never | 30 | blood-0.0.19 | rust-idiomatic | ms | 34.9371 | 64.0513 | 0.6597 | 1.8333 | 1.8160–1.8571 | same | `suites/results/bhexyl.json` |
| hexyl ascii64 --color=never | 30 | blood-0.0.19 | rust-nostd | ms | 34.9371 | 12.3062 | 0.4958 | 0.3522 | 0.3441–0.3563 | same | `suites/results/bhexyl.json` |
| hexyl ascii64 --color=never | 30 | blood-0.0.22 | rust-idiomatic | ms | 34.4027 | 64.0513 | 0.6597 | 1.8618 | 1.8436–1.8934 | same | `suites/results/bhexyl.json` |
| hexyl ascii64 --color=never | 30 | blood-0.0.22 | rust-nostd | ms | 34.4027 | 12.3062 | 0.4958 | 0.3577 | 0.3495–0.3627 | same | `suites/results/bhexyl.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.19 | rust-idiomatic | ms | 44.46 | 65.5188 | 0.4414 | 1.4737 | 1.4555–1.4916 | same | `suites/results/bhexyl.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.19 | rust-nostd | ms | 44.46 | 13.4207 | 0.3646 | 0.3019 | 0.2966–0.3066 | same | `suites/results/bhexyl.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.22 | rust-idiomatic | ms | 43.0001 | 65.5188 | 0.4414 | 1.5237 | 1.5091–1.5401 | same | `suites/results/bhexyl.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.22 | rust-nostd | ms | 43.0001 | 13.4207 | 0.3646 | 0.3121 | 0.3070–0.3168 | same | `suites/results/bhexyl.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 106.194 | 98.2395 | 0.3408 | 0.9251 | 0.9028–0.9440 | same | `suites/results/bhexyl.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 106.194 | 28.1626 | 0.4094 | 0.2652 | 0.2535–0.2686 | same | `suites/results/bhexyl.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 104.611 | 98.2395 | 0.3408 | 0.9391 | 0.9150–0.9706 | same | `suites/results/bhexyl.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 104.611 | 28.1626 | 0.4094 | 0.2692 | 0.2610–0.2757 | same | `suites/results/bhexyl.json` |
| hexyl ascii64 --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 108.868 | 96.2261 | 0.3920 | 0.8839 | 0.8739–0.8992 | same | `suites/results/bhexyl.json` |
| hexyl ascii64 --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 108.868 | 26.3007 | 0.6034 | 0.2416 | 0.2373–0.2466 | same | `suites/results/bhexyl.json` |
| hexyl ascii64 --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 104.752 | 96.2261 | 0.3920 | 0.9186 | 0.8993–0.9292 | same | `suites/results/bhexyl.json` |
| hexyl ascii64 --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 104.752 | 26.3007 | 0.6034 | 0.2511 | 0.2446–0.2545 | same | `suites/results/bhexyl.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.19 | rust-idiomatic | ms | 176.426 | 220.209 | 0.3049 | 1.2482 | 1.1797–1.3134 | same | `suites/results/bhexyl.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.19 | rust-nostd | ms | 176.426 | 16.5116 | 0.6829 | 0.0936 | 0.0918–0.0968 | same | `suites/results/bhexyl.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.22 | rust-idiomatic | ms | 171.319 | 220.209 | 0.3049 | 1.2854 | 1.2129–1.3533 | same | `suites/results/bhexyl.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.22 | rust-nostd | ms | 171.319 | 16.5116 | 0.6829 | 0.0964 | 0.0949–0.1003 | same | `suites/results/bhexyl.json` |
| hexyl bin16 -g 4 -e --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 77.1773 | 83.7561 | 0.8944 | 1.0852 | 1.0802–1.0912 | same | `suites/results/bhexyl.json` |
| hexyl bin16 -g 4 -e --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 77.1773 | 56.0363 | — | 0.7261 | 0.7133–0.7543 | same | `suites/results/bhexyl.json` |
| hexyl bin16 -g 4 -e --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 70.7529 | 83.7561 | 0.8944 | 1.1838 | 1.1732–1.1902 | same | `suites/results/bhexyl.json` |
| hexyl bin16 -g 4 -e --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 70.7529 | 56.0363 | — | 0.7920 | 0.7763–0.8226 | same | `suites/results/bhexyl.json` |
| hexyl bin16 -b binary --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 85.8502 | 89.467 | 1.0585 | 1.0421 | 1.0363–1.0511 | same | `suites/results/bhexyl.json` |
| hexyl bin16 -b binary --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 85.8502 | 55.5449 | — | 0.6470 | 0.6407–0.6667 | same | `suites/results/bhexyl.json` |
| hexyl bin16 -b binary --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 82.5248 | 89.467 | 1.0585 | 1.0841 | 1.0791–1.0942 | same | `suites/results/bhexyl.json` |
| hexyl bin16 -b binary --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 82.5248 | 55.5449 | — | 0.6731 | 0.6664–0.6928 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --panels=4 --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 68.8619 | 80.5113 | 0.7965 | 1.1692 | 1.1446–1.1859 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --panels=4 --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 68.8619 | 54.2722 | — | 0.7881 | 0.7640–0.8058 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --panels=4 --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 63.2957 | 80.5113 | 0.7965 | 1.2720 | 1.2350–1.2903 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --panels=4 --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 63.2957 | 54.2722 | — | 0.8574 | 0.8251–0.8771 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --border=ascii --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 61.3728 | 88.4518 | 1.0884 | 1.4412 | 1.4059–1.5028 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --border=ascii --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 61.3728 | 57.3609 | — | 0.9346 | 0.9159–0.9836 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --border=ascii --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 59.1114 | 88.4518 | 1.0884 | 1.4964 | 1.4606–1.5489 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --border=ascii --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 59.1114 | 57.3609 | — | 0.9704 | 0.9438–1.0210 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --color-scheme=gradient | 30 | blood-0.0.19 | rust-idiomatic | ms | 69.9769 | 87.5135 | 1.0856 | 1.2506 | 1.2424–1.2634 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --color-scheme=gradient | 30 | blood-0.0.19 | rust-nostd | ms | 69.9769 | 63.2562 | — | 0.9040 | 0.8974–0.9171 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --color-scheme=gradient | 30 | blood-0.0.22 | rust-idiomatic | ms | 63.7221 | 87.5135 | 1.0856 | 1.3734 | 1.3606–1.3891 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --color-scheme=gradient | 30 | blood-0.0.22 | rust-nostd | ms | 63.7221 | 63.2562 | — | 0.9927 | 0.9821–1.0099 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --character-table=braille --color=never | 30 | blood-0.0.19 | rust-idiomatic | ms | 14.9401 | 25.0657 | 2.0242 | 1.6777 | 1.6460–1.7480 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --character-table=braille --color=never | 30 | blood-0.0.19 | rust-nostd | ms | 14.9401 | 26.0561 | — | 1.7440 | 1.7045–1.8047 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --character-table=braille --color=never | 30 | blood-0.0.22 | rust-idiomatic | ms | 13.609 | 25.0657 | 2.0242 | 1.8418 | 1.8152–1.9077 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --character-table=braille --color=never | 30 | blood-0.0.22 | rust-nostd | ms | 13.609 | 26.0561 | — | 1.9146 | 1.8742–1.9493 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --panels=8 -b binary | 30 | blood-0.0.19 | rust-idiomatic | ms | 64.9522 | 85.006 | 1.2259 | 1.3087 | 1.2982–1.3233 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --panels=8 -b binary | 30 | blood-0.0.19 | rust-nostd | ms | 64.9522 | 52.6918 | — | 0.8112 | 0.8024–0.8210 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --panels=8 -b binary | 30 | blood-0.0.22 | rust-idiomatic | ms | 63.9472 | 85.006 | 1.2259 | 1.3293 | 1.3204–1.3494 | same | `suites/results/bhexyl.json` |
| hexyl bin16 --panels=8 -b binary | 30 | blood-0.0.22 | rust-nostd | ms | 63.9472 | 52.6918 | — | 0.8240 | 0.8162–0.8394 | same | `suites/results/bhexyl.json` |
| hexyl startup 0 B --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 1.10253 | 1.2492 | 1.1897 | 1.1330 | 1.1038–1.1590 | same | `suites/results/bhexyl.json` |
| hexyl startup 0 B --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 1.10253 | 1.04926 | 0.7414 | 0.9517 | 0.9333–0.9679 | same | `suites/results/bhexyl.json` |
| hexyl startup 0 B --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 1.12885 | 1.2492 | 1.1897 | 1.1066 | 1.0857–1.1337 | same | `suites/results/bhexyl.json` |
| hexyl startup 0 B --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 1.12885 | 1.04926 | 0.7414 | 0.9295 | 0.9157–0.9529 | same | `suites/results/bhexyl.json` |
| hexyl startup 1 MiB --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 4.72667 | 6.1521 | 0.9096 | 1.3016 | 1.2745–1.3279 | same | `suites/results/bhexyl.json` |
| hexyl startup 1 MiB --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 4.72667 | 4.23928 | 0.9096 | 0.8969 | 0.8717–0.9309 | same | `suites/results/bhexyl.json` |
| hexyl startup 1 MiB --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 4.57923 | 6.1521 | 0.9096 | 1.3435 | 1.3107–1.3708 | same | `suites/results/bhexyl.json` |
| hexyl startup 1 MiB --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 4.57923 | 4.23928 | 0.9096 | 0.9258 | 0.8949–0.9660 | same | `suites/results/bhexyl.json` |
| hexyl stdin pipe 16 MiB --color=always | 30 | blood-0.0.19 | rust-idiomatic | ms | 133.094 | 47.0263 | 0.3217 | 0.3533 | 0.3476–0.3691 | same | `suites/results/bhexyl.json` |
| hexyl stdin pipe 16 MiB --color=always | 30 | blood-0.0.19 | rust-nostd | ms | 133.094 | 49.9023 | — | 0.3749 | 0.3717–0.3952 | same | `suites/results/bhexyl.json` |
| hexyl stdin pipe 16 MiB --color=always | 30 | blood-0.0.22 | rust-idiomatic | ms | 130.407 | 47.0263 | 0.3217 | 0.3606 | 0.3517–0.3760 | same | `suites/results/bhexyl.json` |
| hexyl stdin pipe 16 MiB --color=always | 30 | blood-0.0.22 | rust-nostd | ms | 130.407 | 49.9023 | — | 0.3827 | 0.3764–0.4022 | same | `suites/results/bhexyl.json` |

## Hex dump allocator sensitivity

Each implementation against its own default on the same CPU set.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hexyl ascii64 --color=never | 30 | blood-0.0.19-keepmem | blood-0.0.19 | ms | 42.9813 | 41.4226 | 0.9637 | 0.9573–0.9710 | `suites/results/bhexyl-4cores.json` |
| hexyl ascii64 --color=never | 30 | blood-0.0.22-keepmem | blood-0.0.22 | ms | 42.9396 | 41.0099 | 0.9551 | 0.9429–0.9637 | `suites/results/bhexyl-4cores.json` |
| hexyl ascii64 --color=never | 30 | rust-idiomatic-keepmem | rust-idiomatic | ms | 24.9619 | 21.0035 | 0.8414 | 0.8240–0.8617 | `suites/results/bhexyl-4cores.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.19-keepmem | blood-0.0.19 | ms | 60.9975 | 59.5711 | 0.9766 | 0.9687–0.9837 | `suites/results/bhexyl-4cores.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.22-keepmem | blood-0.0.22 | ms | 61.8945 | 60.0759 | 0.9706 | 0.9616–0.9953 | `suites/results/bhexyl-4cores.json` |
| hexyl bin64 --color=never | 30 | rust-idiomatic-keepmem | rust-idiomatic | ms | 31.5661 | 27.8614 | 0.8826 | 0.8684–0.9044 | `suites/results/bhexyl-4cores.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.19-keepmem | blood-0.0.19 | ms | 155.167 | 154.443 | 0.9953 | 0.9914–0.9996 | `suites/results/bhexyl-4cores.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.22-keepmem | blood-0.0.22 | ms | 158.028 | 157.149 | 0.9944 | 0.9874–1.0020 | `suites/results/bhexyl-4cores.json` |
| hexyl bin64 --color=always | 30 | rust-idiomatic-keepmem | rust-idiomatic | ms | 60.7217 | 54.0387 | 0.8899 | 0.8756–0.9017 | `suites/results/bhexyl-4cores.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.19-keepmem | blood-0.0.19 | ms | 75.6156 | 74.8158 | 0.9894 | 0.9745–1.0080 | `suites/results/bhexyl-4cores.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.22-keepmem | blood-0.0.22 | ms | 70.2961 | 69.807 | 0.9930 | 0.9831–1.0040 | `suites/results/bhexyl-4cores.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | rust-idiomatic-keepmem | rust-idiomatic | ms | 30.3564 | 21.1282 | 0.6960 | 0.6818–0.7077 | `suites/results/bhexyl-4cores.json` |
| hexyl ascii64 --color=never | 30 | blood-0.0.19-keepmem | blood-0.0.19 | ms | 41.6838 | 38.5769 | 0.9255 | 0.9114–0.9411 | `suites/results/bhexyl-keepmem.json` |
| hexyl ascii64 --color=never | 30 | blood-0.0.22-keepmem | blood-0.0.22 | ms | 40.4733 | 37.8509 | 0.9352 | 0.9265–0.9480 | `suites/results/bhexyl-keepmem.json` |
| hexyl ascii64 --color=never | 30 | rust-idiomatic-keepmem | rust-idiomatic | ms | 76.4189 | 69.6121 | 0.9109 | 0.8989–0.9322 | `suites/results/bhexyl-keepmem.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.19-keepmem | blood-0.0.19 | ms | 50.0043 | 47.1965 | 0.9438 | 0.9331–0.9570 | `suites/results/bhexyl-keepmem.json` |
| hexyl bin64 --color=never | 30 | blood-0.0.22-keepmem | blood-0.0.22 | ms | 48.3344 | 45.5892 | 0.9432 | 0.9340–0.9491 | `suites/results/bhexyl-keepmem.json` |
| hexyl bin64 --color=never | 30 | rust-idiomatic-keepmem | rust-idiomatic | ms | 78.4555 | 72.0216 | 0.9180 | 0.9002–0.9368 | `suites/results/bhexyl-keepmem.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.19-keepmem | blood-0.0.19 | ms | 112.962 | 113.913 | 1.0084 | 1.0000–1.0194 | `suites/results/bhexyl-keepmem.json` |
| hexyl bin64 --color=always | 30 | blood-0.0.22-keepmem | blood-0.0.22 | ms | 109.564 | 108.335 | 0.9888 | 0.9778–1.0003 | `suites/results/bhexyl-keepmem.json` |
| hexyl bin64 --color=always | 30 | rust-idiomatic-keepmem | rust-idiomatic | ms | 114.223 | 103.447 | 0.9057 | 0.8974–0.9168 | `suites/results/bhexyl-keepmem.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.19-keepmem | blood-0.0.19 | ms | 183.706 | 182.602 | 0.9940 | 0.9752–1.0162 | `suites/results/bhexyl-keepmem.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | blood-0.0.22-keepmem | blood-0.0.22 | ms | 177.963 | 176.891 | 0.9940 | 0.9778–1.0089 | `suites/results/bhexyl-keepmem.json` |
| hexyl zeros256 (squeeze, flags not stated) | 30 | rust-idiomatic-keepmem | rust-idiomatic | ms | 279.252 | 217.175 | 0.7777 | 0.7087–0.8658 | `suites/results/bhexyl-keepmem.json` |

## B-tree ports and Rust twins

The first series lacks the original Rust tree. Astra and Opus use their own twin. For other ports the Astra twin is a common reference only. Reject rows marked DIFFER as speed evidence.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Stdout hash | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 104.23 | 96.25 | 0.9234 | 0.8909–0.9482 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 99.72 | 97.61 | 0.9788 | 0.9495–1.0095 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 156.28 | 96.25 | 0.6159 | 0.6056–0.6366 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 185.73 | 96.25 | 0.5182 | 0.4956–0.5378 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 371.16 | 96.25 | 0.2593 | 0.2477–0.2679 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 329.29 | 96.25 | 0.2923 | 0.2871–0.3029 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 106.77 | 96.25 | 0.9015 | 0.8833–0.9447 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 98.55 | 97.61 | 0.9905 | 0.9226–1.0173 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 150.28 | 96.25 | 0.6405 | 0.6174–0.6723 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 172.68 | 96.25 | 0.5574 | 0.5490–0.5734 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 371.96 | 96.25 | 0.2588 | 0.2561–0.2667 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/insert | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 322.5 | 96.25 | 0.2984 | 0.2915–0.3083 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 34.19 | 33.08 | 0.9675 | 0.9143–1.0399 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 51.94 | 51.27 | 0.9871 | 0.9466–1.1329 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 102.39 | 33.08 | 0.3231 | 0.3044–0.3425 | DIFFER | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 137.7 | 33.08 | 0.2402 | 0.2236–0.2496 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 187.4 | 33.08 | 0.1765 | 0.1678–0.1832 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 170.5 | 33.08 | 0.1940 | 0.1826–0.2040 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 35.15 | 33.08 | 0.9411 | 0.8772–1.0018 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 53.09 | 51.27 | 0.9657 | 0.8955–1.0582 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 108.19 | 33.08 | 0.3058 | 0.2853–0.3196 | DIFFER | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 143.59 | 33.08 | 0.2304 | 0.2164–0.2452 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 183.84 | 33.08 | 0.1799 | 0.1674–0.1868 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/hit | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 171.55 | 33.08 | 0.1928 | 0.1790–0.2009 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 18.56 | 18.02 | 0.9709 | 0.9342–1.0508 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 43.16 | 42.82 | 0.9921 | 0.9436–1.0354 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 61.26 | 18.02 | 0.2942 | 0.2761–0.3136 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 135.72 | 18.02 | 0.1328 | 0.1293–0.1414 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 171.13 | 18.02 | 0.1053 | 0.1008–0.1136 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 155.66 | 18.02 | 0.1158 | 0.1126–0.1255 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 18.6 | 18.02 | 0.9688 | 0.9441–1.0421 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 44.03 | 42.82 | 0.9725 | 0.9315–1.0190 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 63.26 | 18.02 | 0.2849 | 0.2747–0.3070 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 134.88 | 18.02 | 0.1336 | 0.1295–0.1421 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 170.72 | 18.02 | 0.1056 | 0.1028–0.1130 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/miss | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 155.68 | 18.02 | 0.1158 | 0.1125–0.1241 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 30.89 | 29.19 | 0.9450 | 0.9166–0.9819 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 38.72 | 33.61 | 0.8680 | 0.8136–0.9209 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 73.36 | 29.19 | 0.3979 | 0.3757–0.4184 | DIFFER | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 143.11 | 29.19 | 0.2040 | 0.1956–0.2151 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 186.78 | 29.19 | 0.1563 | 0.1510–0.1662 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 170.51 | 29.19 | 0.1712 | 0.1675–0.1811 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 30.24 | 29.19 | 0.9653 | 0.9067–1.0396 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 36.25 | 33.61 | 0.9272 | 0.8441–0.9763 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 70.72 | 29.19 | 0.4128 | 0.3994–0.4315 | DIFFER | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 140.83 | 29.19 | 0.2073 | 0.2009–0.2174 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 184.34 | 29.19 | 0.1583 | 0.1533–0.1664 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/batch | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 170.48 | 29.19 | 0.1712 | 0.1683–0.1774 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 106.85 | 110.46 | 1.0338 | 0.9749–1.1114 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 115.2 | 106.48 | 0.9243 | 0.8819–0.9540 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 204.3 | 110.46 | 0.5407 | 0.5222–0.5757 | DIFFER | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 169.35 | 110.46 | 0.6523 | 0.6343–0.6985 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 229.34 | 110.46 | 0.4816 | 0.4668–0.5071 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 388.91 | 110.46 | 0.2840 | 0.2759–0.3024 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 98.79 | 110.46 | 1.1181 | 1.0633–1.1973 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 114.52 | 106.48 | 0.9298 | 0.8942–0.9645 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 185.82 | 110.46 | 0.5944 | 0.5738–0.6354 | DIFFER | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 154.93 | 110.46 | 0.7130 | 0.6899–0.7686 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 228.27 | 110.46 | 0.4839 | 0.4553–0.5153 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/delete | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 385.72 | 110.46 | 0.2864 | 0.2725–0.2979 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 233.95 | 246.5 | 1.0536 | 1.0025–1.1183 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 247.14 | 239.13 | 0.9676 | 0.9130–1.0150 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 414.87 | 246.5 | 0.5942 | 0.5696–0.6368 | DIFFER | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 294.44 | 246.5 | 0.8372 | 0.8185–0.8849 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 292.56 | 246.5 | 0.8426 | 0.8165–0.8936 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 579.43 | 246.5 | 0.4254 | 0.4078–0.4473 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 233.94 | 246.5 | 1.0537 | 1.0137–1.1120 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 250.44 | 239.13 | 0.9548 | 0.8945–1.0020 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 399.18 | 246.5 | 0.6175 | 0.5900–0.6488 | DIFFER | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 291.65 | 246.5 | 0.8452 | 0.8138–0.8773 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 283.19 | 246.5 | 0.8704 | 0.8365–0.9111 | same | `suites/results/btree.json` |
| btree/benchmark-keys/uint64/scan64 | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 595.28 | 246.5 | 0.4141 | 0.4001–0.4284 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 160.21 | 108.21 | 0.6754 | 0.6549–0.7267 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 195.07 | 181.94 | 0.9327 | 0.8826–0.9964 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 521.47 | 108.21 | 0.2075 | 0.2009–0.2232 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 789.63 | 108.21 | 0.1370 | 0.1303–0.1461 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 633.32 | 108.21 | 0.1709 | 0.1651–0.1809 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 329.22 | 108.21 | 0.3287 | 0.3112–0.3550 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 161.4 | 108.21 | 0.6704 | 0.6491–0.7275 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 198.38 | 181.94 | 0.9171 | 0.8922–0.9741 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 505.99 | 108.21 | 0.2139 | 0.2082–0.2315 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 738.28 | 108.21 | 0.1466 | 0.1399–0.1586 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 602.22 | 108.21 | 0.1797 | 0.1728–0.1914 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/insert | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 319.62 | 108.21 | 0.3386 | 0.3300–0.3650 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 115.21 | 60.61 | 0.5261 | 0.5167–0.5618 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 168.83 | 154.07 | 0.9126 | 0.8900–0.9672 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 668.99 | 60.61 | 0.0906 | 0.0867–0.0962 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 642.06 | 60.61 | 0.0944 | 0.0900–0.1003 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 423.19 | 60.61 | 0.1432 | 0.1363–0.1525 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 181.56 | 60.61 | 0.3338 | 0.3149–0.3573 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 116.49 | 60.61 | 0.5203 | 0.4953–0.5626 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 164.59 | 154.07 | 0.9361 | 0.9067–1.0043 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 616.83 | 60.61 | 0.0983 | 0.0937–0.1043 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 638.16 | 60.61 | 0.0950 | 0.0912–0.1013 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 427.52 | 60.61 | 0.1418 | 0.1336–0.1523 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/hit | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 214.31 | 60.61 | 0.2828 | 0.2714–0.3064 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 86.86 | 35.71 | 0.4111 | 0.3814–0.4513 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 78.29 | 77.53 | 0.9903 | 0.9554–1.0332 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 338.87 | 35.71 | 0.1054 | 0.0979–0.1123 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 563.43 | 35.71 | 0.0634 | 0.0565–0.0675 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 404.61 | 35.71 | 0.0883 | 0.0817–0.0975 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 171.59 | 35.71 | 0.2081 | 0.1896–0.2232 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 87.82 | 35.71 | 0.4066 | 0.3701–0.4353 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 81.44 | 77.53 | 0.9520 | 0.9021–1.0009 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 329.75 | 35.71 | 0.1083 | 0.0992–0.1161 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 555.75 | 35.71 | 0.0643 | 0.0598–0.0702 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 389.07 | 35.71 | 0.0918 | 0.0840–0.0991 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/miss | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 198.72 | 35.71 | 0.1797 | 0.1678–0.2032 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 87.1 | 37.16 | 0.4266 | 0.4089–0.4449 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 91.33 | 81.31 | 0.8903 | 0.8717–0.9269 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 604.81 | 37.16 | 0.0614 | 0.0600–0.0644 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 636.65 | 37.16 | 0.0584 | 0.0553–0.0612 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 431.45 | 37.16 | 0.0861 | 0.0822–0.0903 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 189.17 | 37.16 | 0.1964 | 0.1857–0.2046 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 89.17 | 37.16 | 0.4167 | 0.4086–0.4340 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 88.97 | 81.31 | 0.9139 | 0.8767–0.9529 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 585.15 | 37.16 | 0.0635 | 0.0625–0.0658 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 622.12 | 37.16 | 0.0597 | 0.0585–0.0624 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 422.44 | 37.16 | 0.0880 | 0.0860–0.0908 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/batch | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 181.88 | 37.16 | 0.2043 | 0.1997–0.2124 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 188.29 | 122.92 | 0.6528 | 0.6295–0.7243 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 222.8 | 201.6 | 0.9048 | 0.8655–0.9324 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 795.14 | 122.92 | 0.1546 | 0.1502–0.1722 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 648.39 | 122.92 | 0.1896 | 0.1818–0.2086 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 474.55 | 122.92 | 0.2590 | 0.2501–0.2911 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 379.96 | 122.92 | 0.3235 | 0.3041–0.3559 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 186.54 | 122.92 | 0.6589 | 0.6503–0.7264 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 222.63 | 201.6 | 0.9055 | 0.8688–0.9506 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 775.3 | 122.92 | 0.1585 | 0.1514–0.1738 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 608.27 | 122.92 | 0.2021 | 0.1932–0.2228 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 460.91 | 122.92 | 0.2667 | 0.2582–0.2918 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/delete | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 378.5 | 122.92 | 0.3248 | 0.3171–0.3529 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.19-astra | rust-twin-astra | ns/op | 366.32 | 261.77 | 0.7146 | 0.6755–0.7693 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.19-opus | rust-twin-opus | ns/op | 571.46 | 490.3 | 0.8580 | 0.8394–0.8815 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.19-neon | rust-twin-astra | ns/op | 2818.12 | 261.77 | 0.0929 | 0.0879–0.0975 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.19-m4 | rust-twin-astra | ns/op | 909.87 | 261.77 | 0.2877 | 0.2708–0.3049 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.19-kimi | rust-twin-astra | ns/op | 566.3 | 261.77 | 0.4622 | 0.4354–0.4935 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.19-deepseek | rust-twin-astra | ns/op | 532.68 | 261.77 | 0.4914 | 0.4599–0.5245 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.22-astra | rust-twin-astra | ns/op | 350.75 | 261.77 | 0.7463 | 0.6868–0.7862 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.22-opus | rust-twin-opus | ns/op | 555.14 | 490.3 | 0.8832 | 0.8106–0.9139 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.22-neon | rust-twin-astra | ns/op | 2675.2 | 261.77 | 0.0979 | 0.0921–0.1035 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.22-m4 | rust-twin-astra | ns/op | 867.46 | 261.77 | 0.3018 | 0.2863–0.3176 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.22-kimi | rust-twin-astra | ns/op | 537.68 | 261.77 | 0.4869 | 0.4662–0.5181 | same | `suites/results/btree.json` |
| btree/benchmark-keys/string/scan64 | 15 | blood-0.0.22-deepseek | rust-twin-astra | ns/op | 540.43 | 261.77 | 0.4844 | 0.4730–0.5055 | same | `suites/results/btree.json` |

## B-tree with reconstructed Rust reference

Published numbers compare against the original. The local original uses a replacement driver. DIFFER marks unequal normalized outputs.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Published | Local | 95% interval | Stdout hash | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| btree/benchmark-keys/uint64/insert | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 104.615 | 95.175 | — | 0.9098 | 0.8931–0.9365 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/insert | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 104.615 | 164.205 | 1.0440 | 1.5696 | 1.5331–1.6034 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/insert | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 98.555 | 97.495 | — | 0.9892 | 0.9759–1.0032 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/insert | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 98.555 | 164.205 | 0.9071 | 1.6661 | 1.6552–1.6900 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/insert | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 156.375 | 164.205 | 0.5889 | 1.0501 | 1.0380–1.0666 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/insert | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 183.86 | 164.205 | 0.6303 | 0.8931 | 0.8833–0.9035 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/insert | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 362.995 | 164.205 | 0.3652 | 0.4524 | 0.4488–0.4573 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/insert | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 317.69 | 164.205 | 0.3749 | 0.5169 | 0.5134–0.5240 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/hit | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 33.285 | 32.64 | — | 0.9806 | 0.9255–1.0214 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/hit | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 33.285 | 122.275 | 3.5595 | 3.6736 | 3.4348–3.8204 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/hit | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 52.72 | 51.39 | — | 0.9748 | 0.9333–1.0346 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/hit | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 52.72 | 122.275 | 1.0419 | 2.3193 | 2.2399–2.4668 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/hit | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 108.59 | 122.275 | 0.4449 | 1.1260 | 1.0116–1.2147 | DIFFER | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/hit | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 138.365 | 122.275 | 0.4732 | 0.8837 | 0.8322–0.9206 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/hit | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 186.79 | 122.275 | 0.3886 | 0.6546 | 0.6337–0.6832 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/hit | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 170.93 | 122.275 | 0.3747 | 0.7154 | 0.6863–0.7443 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/miss | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 19.01 | 18.215 | — | 0.9582 | 0.9232–0.9910 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/miss | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 19.01 | 110.735 | 2.7020 | 5.8251 | 5.6112–6.0109 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/miss | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 43.705 | 42.905 | — | 0.9817 | 0.9647–1.0193 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/miss | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 43.705 | 110.735 | 0.7743 | 2.5337 | 2.4879–2.6353 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/miss | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 64.46 | 110.735 | 0.1790 | 1.7179 | 1.6405–1.7900 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/miss | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 137.105 | 110.735 | 0.2710 | 0.8077 | 0.7827–0.8332 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/miss | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 173.155 | 110.735 | 0.1836 | 0.6395 | 0.6037–0.6596 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/miss | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 157.235 | 110.735 | 0.2184 | 0.7043 | 0.6688–0.7297 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/batch | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 31.59 | 30.42 | — | 0.9630 | 0.9277–0.9973 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/batch | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 31.59 | 68.84 | 2.6477 | 2.1792 | 2.0821–2.2341 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/batch | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 38.61 | 33.83 | — | 0.8762 | 0.8507–0.8917 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/batch | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 38.61 | 68.84 | 1.1586 | 1.7830 | 1.7036–1.8080 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/batch | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 75.875 | 68.84 | 0.3482 | 0.9073 | 0.8771–0.9234 | DIFFER | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/batch | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 148.93 | 68.84 | 0.2659 | 0.4622 | 0.4414–0.4690 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/batch | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 193.455 | 68.84 | 0.1967 | 0.3558 | 0.3391–0.3616 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/batch | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 180.545 | 68.84 | 0.2099 | 0.3813 | 0.3615–0.3876 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/delete | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 103.405 | 110.33 | — | 1.0670 | 1.0271–1.1146 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/delete | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 103.405 | 176.945 | 1.1339 | 1.7112 | 1.6550–1.7747 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/delete | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 112.595 | 105.225 | — | 0.9345 | 0.9148–0.9518 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/delete | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 112.595 | 176.945 | 0.9856 | 1.5715 | 1.5298–1.6071 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/delete | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 206.11 | 176.945 | 0.5497 | 0.8585 | 0.8263–0.8750 | DIFFER | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/delete | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 162.315 | 176.945 | 0.7549 | 1.0901 | 1.0655–1.1073 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/delete | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 224.25 | 176.945 | 0.5159 | 0.7891 | 0.7607–0.8036 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/delete | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 391.895 | 176.945 | 0.2961 | 0.4515 | 0.4406–0.4614 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/scan64 | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 232.53 | 232.93 | — | 1.0017 | 0.9754–1.0332 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/scan64 | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 232.53 | 558.25 | 2.0033 | 2.4008 | 2.3366–2.4921 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/scan64 | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 241.87 | 235.095 | — | 0.9720 | 0.9570–0.9994 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/scan64 | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 241.87 | 558.25 | 1.7305 | 2.3081 | 2.2467–2.3741 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/scan64 | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 393.345 | 558.25 | 1.1255 | 1.4192 | 1.3799–1.4619 | DIFFER | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/scan64 | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 276.34 | 558.25 | 1.6221 | 2.0202 | 1.9482–2.0675 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/scan64 | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 278.185 | 558.25 | 1.8586 | 2.0068 | 1.9521–2.0568 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/uint64/scan64 | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 546.455 | 558.25 | 0.8245 | 1.0216 | 0.9953–1.0463 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/insert | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 152.545 | 108.315 | — | 0.7101 | 0.6855–0.7268 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/insert | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 152.545 | 321.575 | 2.3111 | 2.1081 | 2.0365–2.1724 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/insert | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 191.585 | 185.24 | — | 0.9669 | 0.9506–0.9888 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/insert | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 191.585 | 321.575 | 1.4853 | 1.6785 | 1.6430–1.7342 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/insert | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 495.905 | 321.575 | 0.6977 | 0.6485 | 0.6375–0.6654 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/insert | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 765.765 | 321.575 | 0.3704 | 0.4199 | 0.4112–0.4324 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/insert | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 603.985 | 321.575 | 0.6221 | 0.5324 | 0.5183–0.5473 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/insert | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 314.815 | 321.575 | 1.1424 | 1.0215 | 0.9991–1.0505 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/hit | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 116.645 | 61.585 | — | 0.5280 | 0.5032–0.5573 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/hit | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 116.645 | 428.32 | 3.8883 | 3.6720 | 3.4916–3.8057 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/hit | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 168.165 | 154.945 | — | 0.9214 | 0.8738–0.9705 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/hit | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 168.165 | 428.32 | 1.7946 | 2.5470 | 2.3734–2.6216 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/hit | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 669.43 | 428.32 | 0.5581 | 0.6398 | 0.6090–0.6576 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/hit | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 639.675 | 428.32 | 0.5345 | 0.6696 | 0.6352–0.6879 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/hit | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 424.41 | 428.32 | 0.9262 | 1.0092 | 0.9614–1.0344 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/hit | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 185.4 | 428.32 | 1.8248 | 2.3102 | 2.2128–2.4230 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/miss | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 85.52 | 35.38 | — | 0.4137 | 0.3930–0.4289 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/miss | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 85.52 | 198.115 | 1.7127 | 2.3166 | 2.2156–2.3975 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/miss | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 81.635 | 77.88 | — | 0.9540 | 0.8991–0.9820 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/miss | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 81.635 | 198.115 | 1.2682 | 2.4268 | 2.3087–2.5060 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/miss | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 351.59 | 198.115 | 0.3749 | 0.5635 | 0.5358–0.5852 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/miss | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 579.995 | 198.115 | 0.2484 | 0.3416 | 0.3255–0.3568 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/miss | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 410.78 | 198.115 | 0.3518 | 0.4823 | 0.4558–0.5167 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/miss | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 171.08 | 198.115 | 0.7142 | 1.1580 | 1.1034–1.2127 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/batch | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 87.305 | 38.405 | — | 0.4399 | 0.4316–0.4610 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/batch | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 87.305 | 134.29 | 2.0139 | 1.5382 | 1.5066–1.5702 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/batch | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 90.655 | 81.87 | — | 0.9031 | 0.8720–0.9292 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/batch | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 90.655 | 134.29 | 1.4245 | 1.4813 | 1.4292–1.5213 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/batch | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 600.165 | 134.29 | 0.2400 | 0.2238 | 0.2171–0.2303 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/batch | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 631.935 | 134.29 | 0.1953 | 0.2125 | 0.2068–0.2171 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/batch | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 430.72 | 134.29 | 0.2907 | 0.3118 | 0.3030–0.3192 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/batch | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 181.48 | 134.29 | 0.5590 | 0.7400 | 0.7234–0.7617 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/delete | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 184.86 | 128.395 | — | 0.6946 | 0.6712–0.7151 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/delete | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 184.86 | 398.32 | 2.0761 | 2.1547 | 2.1164–2.2312 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/delete | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 224.305 | 202.86 | — | 0.9044 | 0.8672–0.9495 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/delete | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 224.305 | 398.32 | 1.6587 | 1.7758 | 1.7392–1.8463 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/delete | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 787.03 | 398.32 | 0.5151 | 0.5061 | 0.4883–0.5211 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/delete | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 643.365 | 398.32 | 0.6050 | 0.6191 | 0.6069–0.6476 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/delete | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 456.61 | 398.32 | 0.9451 | 0.8723 | 0.8461–0.8973 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/delete | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 378.195 | 398.32 | 1.0056 | 1.0532 | 1.0188–1.0843 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/scan64 | 30 | blood-0.0.19-astra | rust-twin-astra | ns/op | 346.495 | 255.015 | — | 0.7360 | 0.7058–0.7466 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/scan64 | 30 | blood-0.0.19-astra | rust-original-1.100.1 | ns/op | 346.495 | 1135.05 | 3.1903 | 3.2758 | 3.1492–3.3583 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/scan64 | 30 | blood-0.0.19-opus | rust-twin-opus | ns/op | 541.47 | 462.145 | — | 0.8535 | 0.8449–0.8905 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/scan64 | 30 | blood-0.0.19-opus | rust-original-1.100.1 | ns/op | 541.47 | 1135.05 | 2.2745 | 2.0962 | 2.0690–2.1611 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/scan64 | 30 | blood-0.0.19-neon | rust-original-1.100.1 | ns/op | 2687.24 | 1135.05 | 0.5059 | 0.4224 | 0.4078–0.4307 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/scan64 | 30 | blood-0.0.19-m4 | rust-original-1.100.1 | ns/op | 876.14 | 1135.05 | 1.4128 | 1.2955 | 1.2546–1.3264 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/scan64 | 30 | blood-0.0.19-kimi | rust-original-1.100.1 | ns/op | 549.425 | 1135.05 | 2.1274 | 2.0659 | 1.9867–2.1173 | same | `suites/results/btree-ref.json` |
| btree/benchmark-keys/string/scan64 | 30 | blood-0.0.19-deepseek | rust-original-1.100.1 | ns/op | 513.775 | 1135.05 | 1.9842 | 2.2092 | 2.1117–2.2608 | same | `suites/results/btree-ref.json` |

## B-tree geometric means

Six operations per key type, omitting the entire Neon integer group after output mismatches. Published values combine operation ratios and may differ from aggregate claims.

| Case | N | Engine | Reference | Published | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| btree string | 6 | blood-0.0.19-astra | rust-twin-astra | — | 0.5545 | 0.5476–0.5762 | `suites/results/btree.json` |
| btree string | 6 | blood-0.0.19-deepseek | rust-twin-astra | — | 0.2989 | 0.2912–0.3079 | `suites/results/btree.json` |
| btree string | 6 | blood-0.0.19-kimi | rust-twin-astra | — | 0.1677 | 0.1648–0.1742 | `suites/results/btree.json` |
| btree string | 6 | blood-0.0.19-m4 | rust-twin-astra | — | 0.1173 | 0.1145–0.1206 | `suites/results/btree.json` |
| btree string | 6 | blood-0.0.19-neon | rust-twin-astra | — | 0.1098 | 0.1081–0.1135 | `suites/results/btree.json` |
| btree string | 6 | blood-0.0.19-opus | rust-twin-opus | — | 0.9139 | 0.9036–0.9340 | `suites/results/btree.json` |
| btree string | 6 | blood-0.0.22-astra | rust-twin-astra | — | 0.5545 | 0.5433–0.5737 | `suites/results/btree.json` |
| btree string | 6 | blood-0.0.22-deepseek | rust-twin-astra | — | 0.2865 | 0.2828–0.2966 | `suites/results/btree.json` |
| btree string | 6 | blood-0.0.22-kimi | rust-twin-astra | — | 0.1729 | 0.1696–0.1781 | `suites/results/btree.json` |
| btree string | 6 | blood-0.0.22-m4 | rust-twin-astra | — | 0.1218 | 0.1195–0.1258 | `suites/results/btree.json` |
| btree string | 6 | blood-0.0.22-neon | rust-twin-astra | — | 0.1144 | 0.1120–0.1177 | `suites/results/btree.json` |
| btree string | 6 | blood-0.0.22-opus | rust-twin-opus | — | 0.9177 | 0.8986–0.9368 | `suites/results/btree.json` |
| btree uint64 | 6 | blood-0.0.19-astra | rust-twin-astra | — | 0.9813 | 0.9650–1.0092 | `suites/results/btree.json` |
| btree uint64 | 6 | blood-0.0.19-deepseek | rust-twin-astra | — | 0.2267 | 0.2237–0.2321 | `suites/results/btree.json` |
| btree uint64 | 6 | blood-0.0.19-kimi | rust-twin-astra | — | 0.2595 | 0.2558–0.2659 | `suites/results/btree.json` |
| btree uint64 | 6 | blood-0.0.19-m4 | rust-twin-astra | — | 0.3501 | 0.3445–0.3588 | `suites/results/btree.json` |
| btree uint64 | 6 | blood-0.0.19-opus | rust-twin-opus | — | 0.9519 | 0.9320–0.9789 | `suites/results/btree.json` |
| btree uint64 | 6 | blood-0.0.22-astra | rust-twin-astra | — | 0.9888 | 0.9707–1.0164 | `suites/results/btree.json` |
| btree uint64 | 6 | blood-0.0.22-deepseek | rust-twin-astra | — | 0.2266 | 0.2232–0.2310 | `suites/results/btree.json` |
| btree uint64 | 6 | blood-0.0.22-kimi | rust-twin-astra | — | 0.2626 | 0.2579–0.2685 | `suites/results/btree.json` |
| btree uint64 | 6 | blood-0.0.22-m4 | rust-twin-astra | — | 0.3591 | 0.3544–0.3679 | `suites/results/btree.json` |
| btree uint64 | 6 | blood-0.0.22-opus | rust-twin-opus | — | 0.9565 | 0.9311–0.9788 | `suites/results/btree.json` |
| btree-ref string | 6 | blood-0.0.19-astra | rust-original-1.100.1 | 2.4288 | 2.4075 | 2.3711–2.4367 | `suites/results/btree-ref.json` |
| btree-ref string | 6 | blood-0.0.19-astra | rust-twin-astra | — | 0.5716 | 0.5622–0.5794 | `suites/results/btree-ref.json` |
| btree-ref string | 6 | blood-0.0.19-deepseek | rust-original-1.100.1 | 1.0882 | 1.2945 | 1.2750–1.3135 | `suites/results/btree-ref.json` |
| btree-ref string | 6 | blood-0.0.19-kimi | rust-original-1.100.1 | 0.7008 | 0.7253 | 0.7133–0.7359 | `suites/results/btree-ref.json` |
| btree-ref string | 6 | blood-0.0.19-m4 | rust-original-1.100.1 | 0.4491 | 0.5039 | 0.4969–0.5107 | `suites/results/btree-ref.json` |
| btree-ref string | 6 | blood-0.0.19-neon | rust-original-1.100.1 | 0.4572 | 0.4729 | 0.4657–0.4784 | `suites/results/btree-ref.json` |
| btree-ref string | 6 | blood-0.0.19-opus | rust-original-1.100.1 | 1.6214 | 1.9630 | 1.9319–1.9879 | `suites/results/btree-ref.json` |
| btree-ref string | 6 | blood-0.0.19-opus | rust-twin-opus | — | 0.9165 | 0.9025–0.9313 | `suites/results/btree-ref.json` |
| btree-ref uint64 | 6 | blood-0.0.19-astra | rust-original-1.100.1 | 1.9808 | 2.5883 | 2.5418–2.6230 | `suites/results/btree-ref.json` |
| btree-ref uint64 | 6 | blood-0.0.19-astra | rust-twin-astra | — | 0.9789 | 0.9656–0.9933 | `suites/results/btree-ref.json` |
| btree-ref uint64 | 6 | blood-0.0.19-deepseek | rust-original-1.100.1 | 0.3410 | 0.5981 | 0.5887–0.6042 | `suites/results/btree-ref.json` |
| btree-ref uint64 | 6 | blood-0.0.19-kimi | rust-original-1.100.1 | 0.4124 | 0.6887 | 0.6780–0.6956 | `suites/results/btree-ref.json` |
| btree-ref uint64 | 6 | blood-0.0.19-m4 | rust-original-1.100.1 | 0.5454 | 0.9305 | 0.9153–0.9389 | `suites/results/btree-ref.json` |
| btree-ref uint64 | 6 | blood-0.0.19-opus | rust-original-1.100.1 | 1.0634 | 1.9964 | 1.9736–2.0247 | `suites/results/btree-ref.json` |
| btree-ref uint64 | 6 | blood-0.0.19-opus | rust-twin-opus | — | 0.9539 | 0.9451–0.9678 | `suites/results/btree-ref.json` |

## Edits to unused code

The five outer rounds in compile.json each report one inner median in seconds. Converted to ms before analysis. Inner observations are lost. The published edit was unspecified.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Published | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| compiler iteration: 1-line edit check | 5 | blood-0.0.19 | cargo-1.100.1 | ms | 25.7 | 116.9 | 5.9319 | 4.5486 | 4.4789–5.0945 | `suites/results/compile.json` |
| compiler iteration: 1-line edit check | 5 | blood-0.0.22 | cargo-1.100.1 | ms | 27.7 | 116.9 | 5.9319 | 4.2202 | 4.0732–4.6547 | `suites/results/compile.json` |
| compiler iteration: 1-line edit build --release | 5 | blood-0.0.19 | cargo-1.100.1 | ms | 58.4 | 3489.6 | 13.9915 | 59.7534 | 57.6168–63.1227 | `suites/results/compile.json` |
| compiler iteration: 1-line edit build --release | 5 | blood-0.0.22 | cargo-1.100.1 | ms | 64.1 | 3489.6 | 13.9915 | 54.4399 | 52.5751–55.7735 | `suites/results/compile.json` |
| compiler iteration: 1-line edit build --dev | 5 | blood-0.0.19 | cargo-1.100.1 | ms | 57.1 | 243.1 | 0.8439 | 4.2574 | 3.9337–4.6322 | `suites/results/compile.json` |
| compiler iteration: 1-line edit build --dev | 5 | blood-0.0.22 | cargo-1.100.1 | ms | 63.5 | 243.1 | 0.8439 | 3.8283 | 3.5232–4.1785 | `suites/results/compile.json` |
| btree/one-line-edit-check/opus | 5 | blood-0.0.19 | cargo-1.100.1 | ms | 22.3 | 50.5 | 5.0000 | 2.2646 | 2.2545–2.3165 | `suites/results/compile.json` |
| btree/one-line-edit-check/opus | 5 | blood-0.0.22 | cargo-1.100.1 | ms | 23.4 | 50.5 | 5.0000 | 2.1581 | 2.0917–2.2009 | `suites/results/compile.json` |
| btree/one-line-edit-build/opus | 5 | blood-0.0.19 | cargo-1.100.1 | ms | 45.8 | 2456.4 | 3.0448 | 53.6332 | 0.4061–54.6362 | `suites/results/compile.json` |
| btree/one-line-edit-build/opus | 5 | blood-0.0.22 | cargo-1.100.1 | ms | 53.4 | 2456.4 | 3.0448 | 46.0000 | 0.3388–50.6626 | `suites/results/compile.json` |
| btree/one-line-edit-check/astra | 5 | blood-0.0.19 | cargo-1.100.1 | ms | 20.9 | 53.1 | 4.6667 | 2.5407 | 2.5407–2.5991 | `suites/results/compile.json` |
| btree/one-line-edit-check/astra | 5 | blood-0.0.22 | cargo-1.100.1 | ms | 22.6 | 53.1 | 4.6667 | 2.3496 | 2.3451–2.4686 | `suites/results/compile.json` |
| btree/one-line-edit-build/astra | 5 | blood-0.0.19 | cargo-1.100.1 | ms | 45.9 | 2420.4 | 2.6556 | 52.7320 | 51.0381–56.2989 | `suites/results/compile.json` |
| btree/one-line-edit-build/astra | 5 | blood-0.0.22 | cargo-1.100.1 | ms | 50.3 | 2420.4 | 2.6556 | 48.1193 | 47.3659–49.5749 | `suites/results/compile.json` |

## Synthetic checks

Warm speed relative to cold, in ms. Each outer round reports one cold and one warm value. Suffix r3 or r11 gives the inner repetition count.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Published | Local | 95% interval | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| incremental check 500 functions blood-0.0.19-r3 | 5 | incremental_check_warm_s | full_check_cold_s | ms | 29.9 | 182.1 | 4.1750 | 6.0903 | 5.2101–6.3493 | `suites/results/compile.json` |
| incremental check 500 functions blood-0.0.19-r11 | 5 | incremental_check_warm_s | full_check_cold_s | ms | 30.2 | 186.2 | 4.1750 | 6.1656 | 5.9153–6.5563 | `suites/results/compile.json` |
| incremental check 500 functions blood-0.0.22-r3 | 5 | incremental_check_warm_s | full_check_cold_s | ms | 31.3 | 202.8 | 4.1750 | 6.4792 | 5.6328–6.5160 | `suites/results/compile.json` |
| incremental check 500 functions blood-0.0.22-r11 | 5 | incremental_check_warm_s | full_check_cold_s | ms | 30.8 | 201.2 | 4.1750 | 6.5325 | 6.3009–6.5779 | `suites/results/compile.json` |
| incremental check 2000 functions blood-0.0.19-r3 | 5 | incremental_check_warm_s | full_check_cold_s | ms | 70.9 | 250.7 | 2.4739 | 3.5360 | 3.4136–3.5516 | `suites/results/compile.json` |
| incremental check 2000 functions blood-0.0.19-r11 | 5 | incremental_check_warm_s | full_check_cold_s | ms | 73.3 | 251 | 2.4739 | 3.4243 | 3.3793–3.5957 | `suites/results/compile.json` |
| incremental check 2000 functions blood-0.0.22-r3 | 5 | incremental_check_warm_s | full_check_cold_s | ms | 76.7 | 267.9 | 2.4739 | 3.4928 | 3.3489–3.7154 | `suites/results/compile.json` |
| incremental check 2000 functions blood-0.0.22-r11 | 5 | incremental_check_warm_s | full_check_cold_s | ms | 75.9 | 268.5 | 2.4739 | 3.5375 | 3.3063–3.5468 | `suites/results/compile.json` |

## Edits to live code

Changed means all saved executable hashes were distinct according to the harness. Checks emit no executable.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Changed | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bhexyl, output-size formula, check | 30 | blood-0.0.19 | cargo | ms | 27.8835 | 118.054 | 4.2338 | 4.1970–4.2776 | — | `suites/results/live-edit.json` |
| bhexyl, output-size formula, check | 30 | blood-0.0.22 | cargo | ms | 30.1454 | 118.054 | 3.9162 | 3.8567–3.9592 | — | `suites/results/live-edit.json` |
| bhexyl, output-size formula, build --release | 30 | blood-0.0.19 | cargo | ms | 1266.89 | 3492.53 | 2.7568 | 2.6353–2.7777 | yes | `suites/results/live-edit.json` |
| bhexyl, output-size formula, build --release | 30 | blood-0.0.22 | cargo | ms | 1328.2 | 3492.53 | 2.6295 | 2.6162–2.6468 | yes | `suites/results/live-edit.json` |
| bhexyl, output-size formula, build --dev | 30 | blood-0.0.19 | cargo | ms | 925.696 | 258.82 | 0.2796 | 0.2749–0.2839 | yes | `suites/results/live-edit.json` |
| bhexyl, output-size formula, build --dev | 30 | blood-0.0.22 | cargo | ms | 1174.2 | 258.82 | 0.2204 | 0.2182–0.2239 | yes | `suites/results/live-edit.json` |
| btree opus, printed label, check | 30 | blood-0.0.19 | cargo | ms | 50.8242 | 56.2339 | 1.1064 | 1.0976–1.1176 | — | `suites/results/live-edit.json` |
| btree opus, printed label, check | 30 | blood-0.0.22 | cargo | ms | 54.5283 | 56.2339 | 1.0313 | 1.0197–1.0404 | — | `suites/results/live-edit.json` |
| btree opus, printed label, build --release | 30 | blood-0.0.19 | cargo | ms | 1174.35 | 2632.29 | 2.2415 | 2.2033–2.3717 | yes | `suites/results/live-edit.json` |
| btree opus, printed label, build --release | 30 | blood-0.0.22 | cargo | ms | 1184.57 | 2632.29 | 2.2222 | 2.2033–2.3092 | yes | `suites/results/live-edit.json` |
| btree astra, tree code, check | 30 | blood-0.0.19 | cargo | ms | 30.6171 | 63.1392 | 2.0622 | 2.0341–2.0822 | — | `suites/results/live-edit.json` |
| btree astra, tree code, check | 30 | blood-0.0.22 | cargo | ms | 34.3232 | 63.1392 | 1.8395 | 1.8194–1.8614 | — | `suites/results/live-edit.json` |
| btree astra, tree code, build --release | 30 | blood-0.0.19 | cargo | ms | 1326.64 | 2580.01 | 1.9448 | 1.9196–1.9581 | yes | `suites/results/live-edit.json` |
| btree astra, tree code, build --release | 30 | blood-0.0.22 | cargo | ms | 1298.95 | 2580.01 | 1.9862 | 1.9626–2.0013 | yes | `suites/results/live-edit.json` |

## Encoder speed and compressed size

Bytes are single observations from suites/results/fairimage-sizes.txt. Each speed interval compares one input and preset. Output dimensions alone cannot certify a round trip.

| Case | N | Engine | Reference | Unit | Engine median | Ref. median | Local | 95% interval | Engine bytes | Ref. bytes | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| png window | 30 | blood-0.0.19 | libpng-png1 | ms | 367.043 | 514.011 | 1.4004 | 1.3400–1.4476 | 11880935 | 13464611 | `suites/results/fairimage.json` |
| png window | 30 | blood-0.0.19 | libpng-png3 | ms | 367.043 | 741.562 | 2.0204 | 1.9200–2.1206 | 11880935 | 12779299 | `suites/results/fairimage.json` |
| png window | 30 | blood-0.0.19 | libpng-png6 | ms | 367.043 | 1999.17 | 5.4467 | 5.2666–5.6649 | 11880935 | 12321754 | `suites/results/fairimage.json` |
| png window | 30 | blood-0.0.19 | libpng-pngsub1 | ms | 367.043 | 353.947 | 0.9643 | 0.9470–0.9769 | 11880935 | 14229795 | `suites/results/fairimage.json` |
| png window | 30 | blood-0.0.22 | libpng-png1 | ms | 370.337 | 514.011 | 1.3880 | 1.3347–1.4280 | 11880935 | 13464611 | `suites/results/fairimage.json` |
| png window | 30 | blood-0.0.22 | libpng-png3 | ms | 370.337 | 741.562 | 2.0024 | 1.9223–2.1090 | 11880935 | 12779299 | `suites/results/fairimage.json` |
| png window | 30 | blood-0.0.22 | libpng-png6 | ms | 370.337 | 1999.17 | 5.3982 | 5.2471–5.5988 | 11880935 | 12321754 | `suites/results/fairimage.json` |
| png window | 30 | blood-0.0.22 | libpng-pngsub1 | ms | 370.337 | 353.947 | 0.9557 | 0.9265–0.9820 | 11880935 | 14229795 | `suites/results/fairimage.json` |
| webp-lossless horizon | 30 | blood-0.0.19 | libwebp-level0 | ms | 179.916 | 548.307 | 3.0476 | 3.0268–3.0785 | 8297116 | 8427922 | `suites/results/fairimage.json` |
| webp-lossless horizon | 30 | blood-0.0.19 | libwebp-level1 | ms | 179.916 | 1764.09 | 9.8051 | 9.7543–9.8924 | 8297116 | 8226920 | `suites/results/fairimage.json` |
| webp-lossless horizon | 30 | blood-0.0.19 | libwebp-level3 | ms | 179.916 | 2576.16 | 14.3187 | 14.2364–14.3938 | 8297116 | 6673570 | `suites/results/fairimage.json` |
| webp-lossless horizon | 30 | blood-0.0.19 | libwebp-default | ms | 179.916 | 4439.71 | 24.6766 | 24.4970–24.9086 | 8297116 | 6633216 | `suites/results/fairimage.json` |
| webp-lossless horizon | 30 | blood-0.0.22 | libwebp-level0 | ms | 177.762 | 548.307 | 3.0845 | 3.0600–3.1120 | 8297116 | 8427922 | `suites/results/fairimage.json` |
| webp-lossless horizon | 30 | blood-0.0.22 | libwebp-level1 | ms | 177.762 | 1764.09 | 9.9239 | 9.8670–10.0002 | 8297116 | 8226920 | `suites/results/fairimage.json` |
| webp-lossless horizon | 30 | blood-0.0.22 | libwebp-level3 | ms | 177.762 | 2576.16 | 14.4922 | 14.3991–14.5500 | 8297116 | 6673570 | `suites/results/fairimage.json` |
| webp-lossless horizon | 30 | blood-0.0.22 | libwebp-default | ms | 177.762 | 4439.71 | 24.9756 | 24.7896–25.1625 | 8297116 | 6633216 | `suites/results/fairimage.json` |
| png cupola | 30 | blood-0.0.19 | libpng-png1 | ms | 96.1533 | 154.952 | 1.6115 | 1.5812–1.6242 | 3589812 | 4136015 | `suites/results/fairimage.json` |
| png cupola | 30 | blood-0.0.19 | libpng-png3 | ms | 96.1533 | 223.484 | 2.3242 | 2.2807–2.3418 | 3589812 | 3915422 | `suites/results/fairimage.json` |
| png cupola | 30 | blood-0.0.19 | libpng-png6 | ms | 96.1533 | 628.788 | 6.5394 | 6.4400–6.5888 | 3589812 | 3674061 | `suites/results/fairimage.json` |
| png cupola | 30 | blood-0.0.19 | libpng-pngsub1 | ms | 96.1533 | 107.551 | 1.1185 | 1.0875–1.1228 | 3589812 | 4291581 | `suites/results/fairimage.json` |
| png cupola | 30 | blood-0.0.22 | libpng-png1 | ms | 95.2704 | 154.952 | 1.6264 | 1.5927–1.6383 | 3589812 | 4136015 | `suites/results/fairimage.json` |
| png cupola | 30 | blood-0.0.22 | libpng-png3 | ms | 95.2704 | 223.484 | 2.3458 | 2.2923–2.3620 | 3589812 | 3915422 | `suites/results/fairimage.json` |
| png cupola | 30 | blood-0.0.22 | libpng-png6 | ms | 95.2704 | 628.788 | 6.6000 | 6.4591–6.6520 | 3589812 | 3674061 | `suites/results/fairimage.json` |
| png cupola | 30 | blood-0.0.22 | libpng-pngsub1 | ms | 95.2704 | 107.551 | 1.1289 | 1.0914–1.1355 | 3589812 | 4291581 | `suites/results/fairimage.json` |
| webp-lossless cupola | 30 | blood-0.0.19 | libwebp-level0 | ms | 42.587 | 141.847 | 3.3307 | 3.2827–3.3490 | 2943328 | 2860472 | `suites/results/fairimage.json` |
| webp-lossless cupola | 30 | blood-0.0.19 | libwebp-level1 | ms | 42.587 | 528.394 | 12.4074 | 12.1843–12.5972 | 2943328 | 2775582 | `suites/results/fairimage.json` |
| webp-lossless cupola | 30 | blood-0.0.19 | libwebp-level3 | ms | 42.587 | 695.205 | 16.3244 | 16.0591–16.4492 | 2943328 | 2653600 | `suites/results/fairimage.json` |
| webp-lossless cupola | 30 | blood-0.0.19 | libwebp-default | ms | 42.587 | 1276.75 | 29.9799 | 29.4544–30.2521 | 2943328 | 2633948 | `suites/results/fairimage.json` |
| webp-lossless cupola | 30 | blood-0.0.22 | libwebp-level0 | ms | 42.1926 | 141.847 | 3.3619 | 3.3073–3.3970 | 2943328 | 2860472 | `suites/results/fairimage.json` |
| webp-lossless cupola | 30 | blood-0.0.22 | libwebp-level1 | ms | 42.1926 | 528.394 | 12.5234 | 12.3544–12.6771 | 2943328 | 2775582 | `suites/results/fairimage.json` |
| webp-lossless cupola | 30 | blood-0.0.22 | libwebp-level3 | ms | 42.1926 | 695.205 | 16.4769 | 16.1857–16.6508 | 2943328 | 2653600 | `suites/results/fairimage.json` |
| webp-lossless cupola | 30 | blood-0.0.22 | libwebp-default | ms | 42.1926 | 1276.75 | 30.2601 | 29.7620–30.6162 | 2943328 | 2633948 | `suites/results/fairimage.json` |
| png editor | 30 | blood-0.0.19 | libpng-png1 | ms | 139.724 | 162.734 | 1.1647 | 1.1586–1.1706 | 924230 | 1124296 | `suites/results/fairimage.json` |
| png editor | 30 | blood-0.0.19 | libpng-png3 | ms | 139.724 | 165.113 | 1.1817 | 1.1760–1.1867 | 924230 | 1098926 | `suites/results/fairimage.json` |
| png editor | 30 | blood-0.0.19 | libpng-png6 | ms | 139.724 | 235.916 | 1.6884 | 1.6802–1.6972 | 924230 | 995056 | `suites/results/fairimage.json` |
| png editor | 30 | blood-0.0.19 | libpng-pngsub1 | ms | 139.724 | 80.6322 | 0.5771 | 0.5738–0.5802 | 924230 | 1231649 | `suites/results/fairimage.json` |
| png editor | 30 | blood-0.0.22 | libpng-png1 | ms | 135.525 | 162.734 | 1.2008 | 1.1915–1.2080 | 924230 | 1124296 | `suites/results/fairimage.json` |
| png editor | 30 | blood-0.0.22 | libpng-png3 | ms | 135.525 | 165.113 | 1.2183 | 1.2102–1.2235 | 924230 | 1098926 | `suites/results/fairimage.json` |
| png editor | 30 | blood-0.0.22 | libpng-png6 | ms | 135.525 | 235.916 | 1.7408 | 1.7293–1.7503 | 924230 | 995056 | `suites/results/fairimage.json` |
| png editor | 30 | blood-0.0.22 | libpng-pngsub1 | ms | 135.525 | 80.6322 | 0.5950 | 0.5905–0.5982 | 924230 | 1231649 | `suites/results/fairimage.json` |
| webp-lossless editor | 30 | blood-0.0.19 | libwebp-level0 | ms | 68.2711 | 197.712 | 2.8960 | 2.8611–2.9220 | 525268 | 1498274 | `suites/results/fairimage.json` |
| webp-lossless editor | 30 | blood-0.0.19 | libwebp-level1 | ms | 68.2711 | 279.021 | 4.0870 | 4.0445–4.1029 | 525268 | 559166 | `suites/results/fairimage.json` |
| webp-lossless editor | 30 | blood-0.0.19 | libwebp-level3 | ms | 68.2711 | 356.598 | 5.2233 | 5.1623–5.2602 | 525268 | 342498 | `suites/results/fairimage.json` |
| webp-lossless editor | 30 | blood-0.0.19 | libwebp-default | ms | 68.2711 | 368.642 | 5.3997 | 5.3501–5.4429 | 525268 | 251406 | `suites/results/fairimage.json` |
| webp-lossless editor | 30 | blood-0.0.22 | libwebp-level0 | ms | 69.0111 | 197.712 | 2.8649 | 2.8378–2.8892 | 525268 | 1498274 | `suites/results/fairimage.json` |
| webp-lossless editor | 30 | blood-0.0.22 | libwebp-level1 | ms | 69.0111 | 279.021 | 4.0431 | 3.9988–4.0767 | 525268 | 559166 | `suites/results/fairimage.json` |
| webp-lossless editor | 30 | blood-0.0.22 | libwebp-level3 | ms | 69.0111 | 356.598 | 5.1673 | 5.1170–5.2264 | 525268 | 342498 | `suites/results/fairimage.json` |
| webp-lossless editor | 30 | blood-0.0.22 | libwebp-default | ms | 69.0111 | 368.642 | 5.3418 | 5.2949–5.3966 | 525268 | 251406 | `suites/results/fairimage.json` |
| webp-lossless window | 30 | blood-0.0.19 | libwebp-level0 | ms | 173.367 | 526.142 | 3.0348 | 2.9475–3.0885 | 9371094 | 9057092 | `suites/results/fairimage.json` |
| webp-lossless window | 30 | blood-0.0.19 | libwebp-level1 | ms | 173.367 | 1819.29 | 10.4938 | 10.1015–10.6642 | 9371094 | 8790546 | `suites/results/fairimage.json` |
| webp-lossless window | 30 | blood-0.0.19 | libwebp-level3 | ms | 173.367 | 2505.93 | 14.4545 | 13.8498–14.6197 | 9371094 | 8788446 | `suites/results/fairimage.json` |
| webp-lossless window | 30 | blood-0.0.19 | libwebp-default | ms | 173.367 | 4440.59 | 25.6138 | 24.6563–25.9285 | 9371094 | 8747258 | `suites/results/fairimage.json` |
| webp-lossless window | 30 | blood-0.0.22 | libwebp-level0 | ms | 171.756 | 526.142 | 3.0633 | 3.0116–3.1334 | 9371094 | 9057092 | `suites/results/fairimage.json` |
| webp-lossless window | 30 | blood-0.0.22 | libwebp-level1 | ms | 171.756 | 1819.29 | 10.5923 | 10.2695–10.7716 | 9371094 | 8790546 | `suites/results/fairimage.json` |
| webp-lossless window | 30 | blood-0.0.22 | libwebp-level3 | ms | 171.756 | 2505.93 | 14.5901 | 13.9727–14.8064 | 9371094 | 8788446 | `suites/results/fairimage.json` |
| webp-lossless window | 30 | blood-0.0.22 | libwebp-default | ms | 171.756 | 4440.59 | 25.8541 | 25.0633–26.2136 | 9371094 | 8747258 | `suites/results/fairimage.json` |
| png horizon | 30 | blood-0.0.19 | libpng-png1 | ms | 365.262 | 464.439 | 1.2715 | 1.2320–1.3190 | 9335569 | 11588087 | `suites/results/fairimage.json` |
| png horizon | 30 | blood-0.0.19 | libpng-png3 | ms | 365.262 | 721.512 | 1.9753 | 1.8573–2.0515 | 9335569 | 10428696 | `suites/results/fairimage.json` |
| png horizon | 30 | blood-0.0.19 | libpng-png6 | ms | 365.262 | 2063.48 | 5.6493 | 5.3198–5.8530 | 9335569 | 10108110 | `suites/results/fairimage.json` |
| png horizon | 30 | blood-0.0.19 | libpng-pngsub1 | ms | 365.262 | 308.114 | 0.8435 | 0.8166–0.8752 | 9335569 | 12056609 | `suites/results/fairimage.json` |
| png horizon | 30 | blood-0.0.22 | libpng-png1 | ms | 355.993 | 464.439 | 1.3046 | 1.2993–1.3144 | 9335569 | 11588087 | `suites/results/fairimage.json` |
| png horizon | 30 | blood-0.0.22 | libpng-png3 | ms | 355.993 | 721.512 | 2.0268 | 1.8984–2.0519 | 9335569 | 10428696 | `suites/results/fairimage.json` |
| png horizon | 30 | blood-0.0.22 | libpng-png6 | ms | 355.993 | 2063.48 | 5.7964 | 5.4464–5.8526 | 9335569 | 10108110 | `suites/results/fairimage.json` |
| png horizon | 30 | blood-0.0.22 | libpng-pngsub1 | ms | 355.993 | 308.114 | 0.8655 | 0.8597–0.8720 | 9335569 | 12056609 | `suites/results/fairimage.json` |
