# Vertical Temperature Gradient Analysis of Oil-Filled Transformers

Project C25-01: characterizing how oil temperature varies from bottom to top in oil-filled transformers using thermistor data collected in Newfoundland between January and June 2026. Originally scoped to inform RTD count and orientation decisions for a Retrofit Overhead Transformer Sensor (ROHTS) using data collected from Oil Level Sensors installed in pad mount transformers.

## Interactive Viewer

GitHub renders the notebooks with static plot images. For interactive Plotly
figures (hover, zoom, legend toggling), open them in nbviewer:

- [01 — Vertical Temperature Gradient Analysis](https://nbviewer.org/github/stephengilbert1/thermal-gradient-analysis/blob/main/notebooks/01_vertical_temp_gradient_analysis.ipynb)

## Background

Convective circulation in oil-filled transformers is what keeps the transformer windings cool. Warmer oil rises. Cooler oil sinks. This produces a vertical temperature gradient from bottom to top. This project set out to characterize that gradient using thermistor data from four transformers. It then went further to explore what might be driving measurement differences between sensors.

## The finding

Oil temperature increases steadily from the bottom of the tank to the top across all four transformers. This is consistent with normal convective circulation. The size of the increase varies by transformer from roughly 1.1 to 1.7°C per inch of oil.

Measurement differences between the topmost submerged thermistor and the others were also examined. Ambient temperature is a consistently stronger correlate than the reference thermowell (r = -0.75 to -0.86 vs. r = -0.32 to -0.59 across the four transformers). This suggests ambient conditions play a real role in the differences observed between sensors.

## Data

Four transformers (0002180, 0002181, 0002184, 0002190), Jan-Jun 2026. Each has 16 thermistors, TX_00 at the bottom to TX_15 at the top, spaced 0.25" apart, logged as JSON. Ambient and thermowell reference readings come separately from SignalPort modules as CSV. This meant dealing with Newfoundland's NST/NDT labeling across the March DST change. Everything gets resampled to 15 minute intervals and merged per transformer for analysis.

<p align="center">
  <img src="references/thermistor_array.png" width="400" alt="Thermistor string layout: TX_00 at the bottom of the oil volume through TX_08 near the top, with TX_09–TX_15 in the airspace above">
</p>

Raw data is excluded from this repository due to confidentiality. Notebook outputs are committed as-run so all figures and interpretation render directly on GitHub without needing to execute the code.

## Two hardware issues corrected in code

**0002181** was physically installed with its sensor array upside down. This was confirmed on site. It is visible in the data as the only transformer with a negative temperature-vs-position trend where the other three are positive. Fixed by reversing the column order.

**0002190** had its reference thermowell physically swapped out mid-dataset (June 9-10). Old and new device readings briefly overlap in the source files under the same column name. These are coalesced with combine_first rather than dropped.

## How it's put together

**Notebook 1: 01_vertical_temp_gradient_analysis**

1. Ingest. JSON and CSV sources parsed independently into tidy per-reading DataFrames
2. Data quality. Coverage, gaps, and missing values checked per transformer rather than assumed clean
3. Scope the analysis. Plotting the mean profile shows a steady rise from TX_00 to TX_08, then a flattening from TX_09 up. This is consistent with those upper sensors sitting above the oil rather than in it. Everything from here on uses TX_00-TX_08 only

<p align="center">
  <img src="exports/figures/vertical_temperature_profile.png" width="700" alt="Mean temperature profiles for all four transformers, TX_00 through TX_08">
</p>

4. Characterize the gradient. Magnitude and consistency of the bottom-to-top increase across all four transformers
5. Export. Merged, corrected, resampled data saved to parquet for the next notebook

**Notebook 2: 02_measurement_error_exploration** (in progress)
Measurement differences by depth relative to the topmost submerged thermistor. Their relationship to ambient and thermowell conditions.

## Known limitations

0002190 has two data quality quirks. It has no thermistor readings before Jan 19 due to an early startup gap. It also has unexplained gaps in its thermowell readings scattered through most of the dataset. Neither is large enough to affect the analysis but both are documented rather than glossed over.

The always-submerged thermistor closest to the oil surface is used as the reference point for measurement differences. This means correlations involving it are not fully independent of how that metric was defined.

The data comes from 3-phase pad mount transformers. These units were never particularly hot or heavily loaded over the monitoring period. Thermowell readings topped out at 48.3°C well below the 100°C+ range transformers can reach under full load. Whether the gradient behaves the same way on overhead units or under heavier load is not covered here.

## Structure

```
data/
  raw/          # excluded, confidential
  processed/    # parquet handoff between notebooks, excluded
notebooks/
  vertical_temp_gradient_analysis.ipynb   # notebook 1
  deeper_exploration.ipynb                 # notebook 2
src/
  file_index.py       # shared file discovery
  thermistor_io.py     # JSON thermistor loading
  topoil_io.py          # CSV ambient/thermowell loading
  corrections.py        # known hardware fixes
  pipeline.py            # resample + merge
exports/
  figures/              # exported chart PNGs
```

## Tools

Python, pandas, Plotly, SciPy and statsmodels. Figures exported via kaleido. Formatted with black. Full list in requirements.txt.

## Next

Continue the ambient and thermowell exploration in notebook 2. This includes testing the rate of change relationship and running autocorrelation on the error signal.

Validate the ambient temperature relationship out of sample instead of relying on in sample correlation.

If possible compare against data from an overhead unit or one operating under heavier load. This would help check whether the gradient rate generalizes beyond this dataset.
