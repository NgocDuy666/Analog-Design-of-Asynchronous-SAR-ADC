---
name: sar-cdac-analysis
description: >-
  Analyze, verify, and debug the 8-bit fully differential bottom-plate-sampling
  capacitive DAC (CDAC) SAR ADC in this workspace. Use when tracing bit cycling
  (d7 to d0), verifying top-plate voltages (outp/outn) by charge conservation,
  citing the UT Austin reference theses (Kardonik 2013, Gandara 2012), or
  debugging Cadence ideal-switch transient waveforms.
---

# SAR ADC 8-bit Differential CDAC Analysis & Debug Cheatsheet

## 1. Circuit Topology & Polarity Convention
- Reference schematics:
  - `Analog-Design-of-Asynchronous-SAR-ADC/Circuit_Schematics/3_0_DAC_mono.png`
  - `Analog-Design-of-Asynchronous-SAR-ADC/Circuit_Schematics/3_1_SwitchNW_mono.png`
  - `Analog-Design-of-Asynchronous-SAR-ADC/Circuit_Schematics/0_WholeSystem_mono.png`
- Array sizing per branch: binary-weighted $128C, 64C, \dots, 1C$ + $C_{\text{dummy}} = 1C \Rightarrow C_{\text{tot}} = 256C$.
- Nominal testbench levels: $V_{\text{ref},p} = V_{dd} = 1000\text{ mV}$, $V_{\text{ref},n} = 0\text{ mV}$, $V_{cm} = 500\text{ mV}$.
- Cross-coupled bottom-plate sampling (cancels the physical minus sign of bottom-plate sampling so the reconstructed output stays in-phase with $V_{in,p}$):
  - **Upper branch (`outp` / `Vx_p` $\rightarrow$ Comparator `+`):** samples `Vinn`; when `S = 0`, `d_k = 0` connects to `Vref_p` (`1 V`), `d_k = 1` connects to `Vref_n` (`0 V`); `Cdummy1` stays on `Vref_p`.
  - **Lower branch (`outn` / `Vx_n` $\rightarrow$ Comparator `−`):** samples `Vinp`; when `S = 0`, `d_k = 0` connects to `Vref_n` (`0 V`), `d_k = 1` connects to `Vref_p` (`1 V`); `Cdummy2` stays on `Vref_n`.

## 2. Step-by-Step Charge Conservation & Bit-Cycling Verification
Always derive from $Q_{\text{tổng cũ}} = Q_{\text{tổng mới}}$ with explicit algebraic expansion (do not skip distribution/grouping steps):
1. **Sampling (`S = 1`):**
   - $Q_{\text{cũ},p} = 256C(V_{cm} - V_{in,n})$
   - $Q_{\text{cũ},n} = 256C(V_{cm} - V_{in,p})$
2. **Bit Cycling (`S = 0`) at 8-bit code $D \in [0, 255]$, $V_{\text{DAC}} = \frac{D}{256} V_{dd}$:**
   - Upper branch has $(256 - D)C$ on $V_{dd}$ and $DC$ on `0`:
     $$Q_{\text{mới},p} = DC(V_{x\_p} - 0) + (256 - D)C(V_{x\_p} - V_{dd}) = 256C\cdot V_{x\_p} - (256 - D)C\cdot V_{dd}$$
     $$\implies V_{x\_p} = V_{cm} - V_{in,n} + V_{dd} - V_{\text{DAC}}$$
   - Lower branch has $DC$ on $V_{dd}$ and $(256 - D)C$ on `0`:
     $$Q_{\text{mới},n} = DC(V_{x\_n} - V_{dd}) + (256 - D)C(V_{x\_n} - 0) = 256C\cdot V_{x\_n} - DC\cdot V_{dd}$$
     $$\implies V_{x\_n} = V_{cm} - V_{in,p} + V_{\text{DAC}}$$
3. **Built-in Sanity Checks:**
   - **MSB test (`d7 = 1`, $D = 128$, $V_{\text{DAC}} = \frac{1}{2}V_{dd}$):** with $V_{cm} = \frac{1}{2}V_{dd}$ and symmetric differential inputs ($V_{in,p} + V_{in,n} = V_{dd}$), $V_{x\_p} = V_{in,p}$ and $V_{x\_n} = V_{in,n}$.
   - **Common-mode sum invariant across all cycles:** $V_{x\_p} + V_{x\_n} = 2V_{cm} + V_{dd} - (V_{in,p} + V_{in,n}) \approx 2V_{cm}$.
   - **Convergence:** after `d0`, both $V_{x\_p}$ and $V_{x\_n}$ converge within $< 1\text{ LSB}$ ($3.906\text{ mV}$) of $V_{cm}$.

## 3. Cadence Ideal-Switch CDAC Debugging Checklist
When simulated `outp`/`outn` deviates from the hand calculation above:
1. **Verify `d7 = 1` first** against the MSB check ($V_{x\_p} \approx V_{in,p}$, $V_{x\_n} \approx V_{in,n}$).
2. **Check for Top-Plate / Bottom-Plate Overlap:**
   - Symptom: at small `Ron` (`10–20 mΩ`), $\tau = R_{\text{on}} C_{\text{tot}}$ is sub-picosecond, so any picosecond overlap while top-plate `Vcm` switches are still closing/opening as `Sb` switches bottom plates to `Vref` wipes out sampled charge (e.g., `outp` collapses toward `0 V` or drops below `Vcm`, forcing `d7 = 0` so reconstructed `vout` clips to `0–500 mV`).
   - Fix: keep `Ron` small (`10–20 mΩ`) and separate `S_top` so the 3 top-plate `Vcm` switches open **strictly before** bottom-plate `VIN` and `Sb` transitions (using `clk_sample_pre`, an early-falling `vpulse`, or staggered `Open`/`Close` thresholds on `analogLib/switch`).
3. **Confirm Comparator & SAR Logic Polarity:** if `outp > outn` at `d7 = 1` yet `d7` resets to `0`, inspect comparator output polarity and SAR feedback routing in `0_WholeSystem_mono.png` / `2_0_Comparator_mono.png`.

## 4. Reference Map into UT Austin Theses
- **Kardonik (2013)** (`MS_Thesis_Asynchronous_SAR_UTAustin_KARDONIK-MASTERSREPORT-2013.pdf`):
  - Sec. 1.5, Fig. 1.5–1.7 (report pp. 8–10, PDF pp. 20–22): 3-bit differential cross-coupled charge-conservation derivation (`Vx_p`, `Vx_n`).
  - Sec. 2.3, Fig. 2.1 (report pp. 13–15, PDF pp. 25–27): bottom-plate vs. top-plate sampling trade-offs.
  - Sec. 5.1 & 5.3, Table 5.1, Fig. 5.1–5.5 (report pp. 34–39, PDF pp. 46–51): implementation details.
- **Gandara (2012)** (`MS_Thesis_SAR_Pipeine_Texas_Austin_gandara_report_20129.pdf`):
  - Sec. 1.3.1, Fig. 1.4, Eq. 1.20–1.28 (report pp. 11–14, PDF pp. 24–27): bottom-plate sampling minus sign and $\bar{C}$ inversion alternative.
  - Sec. 3.4.1–3.4.2, Fig. 3.11, Eq. 3.32–3.36, Table 3.19 (report pp. 75–78, PDF pp. 88–91): CDAC switching & verification.
