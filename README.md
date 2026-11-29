# Sleep Behavior Tracker

Final project for Applied Computing in Healthcare (UNISINOS, 2026/2), by Rodrigo Felitti da Silva D'Ávila.

The project reads sleep data from a Samsung Galaxy Fit 3, labels each night as good or poor sleep with a classifier trained on a public dataset, and compares those labels with habits logged every morning (caffeine, alcohol, last meal, screen time, physical activity, stress and bedtime). The records are also exported as HL7 FHIR.

It is not a medical device and does not diagnose sleep disorders.

## How it works

The work is split in three phases:

1. **Training.** A Random Forest is trained on the [Sleep Health and Lifestyle Dataset](https://www.kaggle.com/datasets/uom190346a/sleep-health-and-lifestyle-dataset), using the five features the watch also provides: sleep duration, heart rate, physical activity, stress and daily steps. A logistic regression is trained as a baseline for comparison. The winner is saved to `models/model.pkl`.
2. **Collection.** The watch is worn every night and a short script asks about the previous day every morning.
3. **Analysis.** The Samsung Health export is converted to the training format, the model labels each night, and the labels are joined with the self-report by date. Each habit is then correlated with the subjective sleep rating.

## Results

The classifier reached an F1 of 0.98 on the Kaggle test split, but on 14 real nights it agreed with the morning rating only 57% of the time. Stress drove the model (correlation of -0.70 with its output) while having almost no relation to the subjective rating (-0.07). No habit showed a clear link with poor sleep. The full discussion is in the final report.

## How it works

![Architecture](architecture.png)

## Running

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
```

Put the Kaggle CSV in `data/kaggle/` and run the two notebooks in `notebooks/` to explore the data and train the model. Then:

```bash
python src/morning_report.py                                   # every morning
python src/align_features.py --export-dir path/to/samsung_export
python src/predict.py
python src/analyze.py
python src/make_plots.py
python src/to_fhir.py
```

`align_features.py` expects the unzipped Samsung Health export folder. All scripts read and write inside `data/personal/`, `reports/` and `fhir/` by default.

## Structure

```
notebooks/   data exploration and model training
src/         self-report, alignment, prediction, analysis, plots and FHIR export
data/        Kaggle dataset and personal data (not versioned)
models/      trained model and metrics
reports/     analysis summary and plots
fhir/        FHIR bundle output (not versioned)
```

## Privacy

All data stays on the local machine. Personal files (wearable export, self-report, predictions, FHIR bundle) are listed in `.gitignore` and never go to the repository.
