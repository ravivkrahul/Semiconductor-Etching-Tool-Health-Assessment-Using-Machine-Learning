# Training explained (scripts/04_train.py, src/model.py)

Training uses **only the 75 healthy baseline runs** (25 per etcher). No fault examples and no labels.

## 1. Features (src/features.py)
For each run, each of the 17 kept sensors and each etch step k ∈ {4, 5}, with samples x₁ … xₙ at times t₁ … tₙ:

| statistic | formula |
|---|---|
| mean | x̄ = Σxᵢ / n |
| std | √(Σ(xᵢ − x̄)² / n) |
| max | max xᵢ |
| range | max xᵢ − min xᵢ |
| slope | b of the least-squares line x = a + b·t (units per second) |

17 × 5 × 2 = 170 features. Features with std ≤ 10⁻⁹ in the baseline of any etcher are removed (6: He_Press max and
Vat_Valve max / range in both steps) → **164 features**. The minimum is not used: range = max − min already contains it,
and keeping it produced 4 outlier baseline runs instead of 1.

## 2. Per-etcher normalisation
The etchers work at different levels, so every feature j of a run from etcher e is z-scored with that etcher's baseline:

  zⱼ = (xⱼ − μₑ,ⱼ) / σₑ,ⱼ    (zⱼ = 0 if σₑ,ⱼ = 0)

μ and σ are the mean and std of the 25 baseline (training) runs of etcher e. Test wafers use the μ, σ of their own
etcher; inside the leave-one-out loop they come from the other 24 runs of that etcher. A feature with zero spread in the
reference runs cannot show a deviation and gets z = 0 (this happens once: run 71, RF_Btm_Pwr max step 5, where the
other 24 etcher-3 runs all read 136 W). No lower limit (floor) on σ is used: an earlier floor turned that 1-W
difference into z = −23 and an outlier health index of 521. Stored in `results/model/normalisation.csv`.

## 3. PCA (one model for all etchers)
Stack the 75 normalised runs: Z (75 × 164). Covariance C = ZᵀZ / 74 (the columns of Z already have mean 0).
Eigen-decomposition C vᵢ = λᵢ vᵢ; the share of component i is λᵢ / Σλ. Keep the smallest k with cumulative share ≥ 90 %
→ **k = 41**. P = [v₁ … v₄₁] (164 × 41). There are 72 non-zero eigenvalues (75 runs minus the 3 etcher means).

Stored: `pca_mean.csv` (m, ≈ 0), `pca_components.csv` (P, the loadings), `pca_eigenvalues.csv` (λ, share, cumulative).

## 4. Health index
For a normalised run z: scores t = (z − m)P, rebuild ẑ = tPᵀ + m, residual e = z − ẑ,

  **HI = ‖e‖² = Σⱼ eⱼ²**

A healthy run follows the healthy correlation patterns and is rebuilt almost exactly; a fault breaks them and leaves a
large residual. This is the Q statistic / SPE of Jackson & Mudholkar (1979), used on this data by Wise et al. (1999).

## 5. Leave-one-out health indices
A run that was used to fit the PCA is rebuilt too well. To see how *new* healthy wafers score, for every baseline run i:
1. remove run i of etcher e;
2. recompute μₑ, σₑ from the other 24 runs of etcher e;
3. normalise the other 74 runs;
4. fit PCA on them (90 % → 41 components every time);
5. normalise run i with the 24-run statistics;
6. project and rebuild; 7. HIᵢ = ‖zᵢ − ẑᵢ‖².
This gives 75 fresh health indices (`baseline_loo_health_index.csv`). Total: 75 + 1 = 76 PCA fits.

## 6. Threshold
  **threshold = max(HI₁ … HI₇₅) = 168.8**  (baseline run 26, etcher 2 run 1; `threshold.json`)

After the clean-up (no minimum, no σ floor) the 75 baseline health indices lie between 67 and 169 with no outliers,
so the worst healthy run marks the edge of healthy behaviour: a wafer that scores higher is less healthy than every
baseline run. No multiplier has to be chosen.

## 7. Testing (scripts/05_test.py)
Each test run is normalised with its etcher's stored 25-run μ, σ, projected with the stored P (fitted on all 75 baseline
runs) and m, rebuilt, and its HI compared with 168.8. HI > threshold → faulty. Only the CSV files in `results/model/`
are used. Result: 48 / 48 correct (highest healthy 162.6, lowest faulty 173.9).

## 8. Worked example
`scripts/06_hi_examples.py` writes `results/model/HI_examples.xlsx`: the whole calculation for baseline runs 26
(HI 168.8, the threshold) and 71 (HI 113.2) with live Excel formulas – z, the 41 scores, the rebuild, e and e².
