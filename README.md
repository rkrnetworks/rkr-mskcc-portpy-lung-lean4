# RKR Medical — MSKCC PortPy 180-Patient Real Lung Cancer Cohort Verification Pack

Formal Lean 4 cohort verification certificate and reproducible beam-angle witness pack for **180 real lung cancer patients** from the Memorial Sloan Kettering Cancer Center (**MSKCC**) open clinical radiotherapy dataset (`PortPy-Project/PortPy_Dataset`, `Lung_2Gy_30Fx` protocol).

## Verified Cohort Summary (`n = 180` Real MSKCC Lung Patients)

All plans are evaluated on the exact `[5, 5, 2]` voxel grid with full un-downsampled clinical beamlets and 100% default MSKCC `Lung_2Gy_30Fx` objective weights using `CLARABEL`.

| Comparison (`n = 180`) | Win Rate | Mean `T(Obj)` | Median `T(Obj)` | Peak `T(Obj)` |
| :--- | :---: | :---: | :---: | :---: |
| **RKR vs MSKCC Clinical Manual** | **`149 / 180` (`82.78%`)** | **`-5.28%`** | **`-2.28%`** | **`-75.41%`** |
| **RKR vs `PortPy step-3` Automated BAO** | **`138 / 180` (`76.67%`)** | **`-4.23%`** | **`-2.70%`** | — |
| **RKR Beats Both Simultaneously** | **`115 / 180` (`63.89%`)** | — | — | — |

### Cohort-Wide Organ-at-Risk & Tumor Coverage (`RKR` vs `MSKCC Manual`)

| Structure / Metric | `n` | MSKCC Manual Mean | RKR Mean | `T(Mean)` |
| :--- | :---: | :---: | :---: | :---: |
| Tumor `PTV D95` (higher = better) | `180` | `59.64 Gy` | **`59.73 Gy`** | **`+0.087 Gy`** |
| Tumor `PTV Max` (lower = better) | `180` | `64.00 Gy` | **`63.74 Gy`** | **`-0.263 Gy`** |
| Heart Mean Dose | `75` | `5.27 Gy` | **`4.72 Gy`** | **`-0.552 Gy` (`-10.5%`)** |
| Heart `V30` (`%` >= 30 Gy) | `75` | `4.26%` | **`3.52%`** | **`-0.736 pp` (`-17.3%` rel.)** |
| Spinal Cord Mean Dose | `177` | `8.10 Gy` | **`7.52 Gy`** | **`-0.578 Gy` (`-7.1%`)** |
| Spinal Cord Max Dose (`<= 50 Gy`) | `177` | `27.86 Gy` | **`27.33 Gy`** | **`-0.533 Gy`** |
| Esophagus Mean Dose | `156` | `12.69 Gy` | **`12.39 Gy`** | **`-0.306 Gy` (`-2.4%`)** |
| Esophagus Max Dose (`<= 66 Gy`) | `156` | `37.96 Gy` | **`37.41 Gy`** | **`-0.547 Gy`** |
| Healthy Lung `V20` (`%` >= 20 Gy) | `180` | `20.03%` | **`20.00%`** | **`-0.035 pp`** |

- **Hard clinical criteria (`Lung_2Gy_30Fx`):** `176 / 180` RKR plans pass all 7 hard limits (vs `177 / 180` on MSKCC's manual plans; large-tumor cases such as `Lung_Patient_100` already exceed `37%` Lung `V20` on Manual).
- **Excluded patients (`21` of `201`):** `14` upstream `PortPy_Dataset` metadata/HDF5 schema exceptions and `7` long-running large-tumor stragglers excluded from the 180-patient verified cohort.

## What Each File Verifies

- `RKR_MSKCC_PortPy_Cohort180_Proof.lean`: Machine-checks in Lean `4.33.1` (no Mathlib, no `sorry`, no `native_decide`, zero axioms) all 180 embedded patient records: distinct patient IDs, valid distinct beam sets matching each patient's clinical beam count, exact win counts (`149/180`, `138/180`, `115/180`), exact aggregate objective sums, hard-criteria counts, and simultaneous cohort-wide OAR sum dominance.
- `verify_portpy_cohort180.py`: Checks the SHA-256 of `rkr_portpy_mskcc_cohort180_witness.json` (`1bc2cebb11cabb5bd1b8efd46cca7b841e52e07a475e3f230a875dbbd4f9f5aa`), verifies every embedded Lean tuple matches the JSON witness byte-for-byte, and optionally re-solves any patient live against `PortPy` + `CLARABEL` (`--reverify-patient Lung_Patient_14 --data-dir <path>`).

## Quick Verification

```bash
lean RKR_MSKCC_PortPy_Cohort180_Proof.lean
python3 verify_portpy_cohort180.py
```

## License & Attribution

MIT License — Copyright (c) 2026 Ravipati Ajay Kumar, RKR Networks.
