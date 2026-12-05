# RESEARCH PROJECT CONTEXT

## 1. Project Identity

- **Research Direction:** Capstone Project Praktikum Pengolahan Citra Digital (2 Tahap: Fase 1 Full PCD Klasik, Fase 2 + Machine Learning Sederhana)

- **Title:** Analysis of Changes in the Distribution of Water Inundation That May Disrupt Rice Fields Using Digital Image Processing Based on Sentinel-2 in Citrajaya Village, Subang Regency
- **Title (id):** Analisis Perubahan Sebaran Genangan Air Menggunakan Pengolahan Citra Digital Berbasis Sentinel-2 di Pesawahan Desa Citrajaya, Kabupaten Subang

- **Study Location:** Desa Citrajaya, Kabupaten Subang, Jawa Barat.

- **Area of Interest (AOI) Specifications:**

  - **Survey Polygon (`config.AOI_RING`):** 28 vertices, geodesic area **172.7 ha** (~1.9 km × 1.7 km), replacing an earlier exploratory bounding box.

  - **Validation Points Store (`src/validation_points.json`):** Managed via `src/config.py` and the blind labeling tab in `src/app.py` (initially 4 survey points: Sawah Kontrak 1, Sawah Impres [outside AOI], Sawah PU & Keprak, Sawah Kontrak 2; extensible via blind labeling with ≥ 60 m spacing and metadata).

## 2. Background & Actual Technical Constraints

- **Agronomic Context:** Young rice plants have a maximum water-submergence tolerance of 3–4 days. Exceeding this duration can lead to crop failure.

- **Environmental Characteristics & Turbid Water Problem:** Floodwater inundation and river overflows around the AOI (Kali Cigadung & Kali Anyar) consist of **turbid water with a high mud-sediment content**. Standard NDWI (Green/NIR) fails to detect this because of the high reflectance of the sediment.

- **Morphological Operation Problem (Pixel Erosion):** To remove *noise* (wet mud/field bunds), a spatial erosion filter (`focal_min`) is used. Unfortunately, this operation also **removes narrow, linear water features**, causing river channels to disappear from the resulting map.

- **Proposed Solution:** Develop an automated mapping system using a SWIR-based water index, combined with a *linear feature preservation* technique to retain river shapes while removing land-related *noise*.

## 3. Two-Phase Methodology (Capstone Praktikum PCD)

- **Phase 1 (`v2` — First Half of Semester, Implemented):** Exclusively uses classical pixel-based algorithms and spatial operations (No *Machine Learning*).
- **Phase 2 (`v3` — Late December / Early January, Planned):** Adds lightweight Machine Learning (e.g., *K-Means* / *Decision Tree* / *Random Forest* on multi-band + spectral features) to reduce false positives from saturated tillage soil, followed by the same `morphology.clean()` post-processing.

- **Primary Data:** Sentinel-2 Level-2A surface reflectance (`COPERNICUS/S2_SR_HARMONIZED`, 10 m B2/B3/B4/B8, 20 m B11 resampled to 10 m, plus SCL).

- **Phase 1 Image Processing Workflow:**

  1. **Cloud Masking & Median Composite:** Mask clouds, cloud shadows, and cirrus per pixel using `SCL` (default) in `src/sentinel.py` (`qa60` and `strict` retained as selectable baselines; `QA60` alone over-rejects clear scenes at this humid AOI).
  2. **Water Extraction (MNDWI vs NDWI):** Use MNDWI `(Green - SWIR1) / (Green + SWIR1)` so sediment-laden turbid water is separated from wet soil (`src/indices.py`), keeping NDWI as comparison baseline.
  3. **Multitemporal Delta & Thresholding:** Compute `delta MNDWI` (`event - reference`) and apply calibrated operating point `0.05` (`src/calibrate_threshold.py`), corroborated by label-free Otsu (`0.045`).
  4. **Noise Removal & River Preservation:** Apply 17-orientation path opening with 1-pixel dilation/erosion (`preserve_linear`, length 15 px) and closing (`src/morphology.py`) so narrow Kali Cigadung / Kali Anyar channels survive while bunds and specks are removed.
  5. **Null-Model Control:** Run the identical chain across 17 quiet 16-day windows (`src/null_model.py`) to quantify seasonal cropping-stage confounds.

## 4. Data Status & Verification (Current State)

The project is currently at the empirical confirmation stage. Some raw data have been collected but **have not yet been fully tested**, including:

- **Local Residents' Statements (Historical Flood Events):** Flood events have reportedly occurred on **February 17, 2025, January 24, 2026, and January 29, 2026**. These dates will be used as the primary parameters for the `t1_start` through `t2_end` variables in the GEE script validation process.

- **Literature & References (*paper-references/*):** Several papers related to turbid water handling and spatial filters have been collected. The technical implementation of these references in Python/GEE code is still at the experimental stage (for example: transitioning from standard NDWI + Morphology to shape-preservation algorithms or other noise-handling methods).

## 5. Expected Outputs

1. Multitemporal maps that accurately display persistent inundation in the target rice field plots.

2. The Kali Cigadung and Kali Anyar river networks remain visible on the map as geographical references.

3. Validated synchronization between satellite maps and the flood-event dates reported by local residents.

## 6. Research Limitations

The system is vulnerable to complete cloud cover throughout the T1 or T2 duration, which is common during the peak monsoon period. Distinguishing flooded areas from rice fields that are intentionally irrigated depends heavily on the accuracy of temporal comparisons.

# AI AGENT CONTEXT & GUIDELINES

## 1. Technical Environment & Setup
- **Platform:** Google Earth Engine (GEE).
- **Local Environment:** Conda environment named `ee`. Agents must assume that all Python scripts or GEE CLI commands will be executed within this environment.
- **Key Libraries:** `earthengine-api`, `geemap` (if applicable for Python), and standard spatial data manipulation libraries.
- **Project Structure:**
  - `AGENTS.md`: This file (Agent instructions).
  - `README.md`: General project documentation.
  - `paper-references/`: Directory containing literature regarding turbid water detection and morphological linear feature preservation.

## 2. Core Methodologies (Two-Phase Capstone Rules)
- **Phase 1 (`v2`):** Must adhere strictly to classical digital image processing operators. **Do NOT add Machine Learning/Deep Learning models to Phase 1 pipelines.**
- **Phase 2 (`v3`):** Simple ML models may be added in dedicated modules/notebooks as a comparative extension built on top of Phase 1 cloud masking, feature extraction, and morphological post-processing (`morphology.clean()`).

1.  **Cloud Masking:** Default to `SCL` per-pixel masking (`CLOUD_MASK_MODE = "scl"` in `src/config.py`) with `MAX_CLOUDY_PIXEL_PERCENTAGE = 100`. Keep `qa60` and `strict` available for comparison.
2.  **Water Extraction (MNDWI):** Use Modified Normalized Difference Water Index (`MNDWI`: Green B3 and SWIR1 B11) for sediment-laden water; retain `NDWI` as comparison baseline.
3.  **Delta & Thresholding:** Use `delta MNDWI` (`event - reference`) with operating threshold `0.05`, corroborated by label-free Otsu (`0.045`) and verified against `src/validation_points.json` (never add points after viewing index values — use the blind labeling tab in `src/app.py`).
4.  **Morphological Filtering & Linear Feature Preservation:** Apply `morphology.clean()` (`preserve_linear` 17-direction path opening + closing) so narrow 1–2 px river channels are retained while field bunds and isolated specks are removed.
5.  **Null-Model Control:** Compare event extent against quiet-window null distribution (`src/null_model.py`) before making spatial-extent claims.

## 3. Operational Rules for AI Agents
- **Code Generation:** When generating Python/GEE API code, ensure it is optimized for Earth Engine server-side execution. Avoid unnecessary client-side loops (`getInfo()`) unless absolutely required for exporting metrics.
- **Contextual Awareness:** Always refer to the `paper-references/` directory when proposing improvements to the thresholding or morphological steps.
- **Language:** Maintain code syntax and inline comments in English, but preserve Indonesian terms for local geographic markers (e.g., "Sawah", "Kali", "Desa Citrajaya").
- **Error Handling:** If GEE returns "Image with no bands" or similar errors, the agent must automatically suggest expanding the temporal window or relaxing the `CLOUDY_PIXEL_PERCENTAGE` filter, as this is a known issue during the Indonesian monsoon season.

## 5. Environments Specs

### 1. Google Earth Engine Project ID
```
tubes-pcd-praktik-004-019
```

### 2. Repository Structure
```
deteksi-genangan-sawah/
│
├── data/
│
├── notebooks/
│
├── src/
│
├── outputs/
│
├── docs/
│   ├── AGENTS.md
│   └── paper-references/
│  
└── README.md
```

### 3. Installed Packages

Top-level dependencies are declared in `environment.yml` at the repository root. The exact
environment that produced the current results is pinned in `environment.lock.yml` (a full
`conda list --export`), kept separate because it is machine-generated, contains every
transitive dependency, and changes on every install.

```bash
conda env create -f environment.yml
conda activate ee
earthengine authenticate
```

Verified versions at the time of writing: Python 3.12.16, earthengine-api 1.7.51,
streamlit 1.66.1, streamlit-folium 0.27.4, folium 0.20.0, pandas 3.1.0, geemap 0.38.9.

Only these are imported directly by `src/`: `ee` (earthengine-api), `geemap`, `streamlit`,
`streamlit_folium`, `folium`, `pandas`, `requests`. Everything else in the lock file is a
transitive dependency.
