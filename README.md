# AI Prime Predictor

A small end-to-end pipeline that generates datasets of large integers, extracts digit- and bit-level features, trains a `RandomForestClassifier` to predict primality, and saves/loads models for inference.

This repository contains:

* dataset generation (`dataset_builder.py`)
* feature extraction for single integers (`big_number_properties.py`)
* model training/evaluation and persistence (`model_trainer.py`)
* an orchestrating entrypoint (`main.py`)

---

# Table of contents

* [Quick start](#quick-start)
* [Project layout](#project-layout)
* [Requirements](#requirements)
* [How it works (overview)](#how-it-works-overview)
* [Usage](#usage)

  * [Generate dataset, train & evaluate (CLI)](#generate-dataset-train--evaluate-cli)
  * [Load model & predict on new numbers](#load-model--predict-on-new-numbers)
  * [Programmatic examples](#programmatic-examples)
* [Design notes & caveats](#design-notes--caveats)
* [Troubleshooting & common errors](#troubleshooting--common-errors)
* [Development & tests](#development--tests)
* [Contributing](#contributing)
* [License](#license)

---

# Quick start

```bash
# create and activate a venv (recommended)
python3 -m venv .venv
source .venv/bin/activate

# install dependencies
pip install -r requirements.txt

# run the full pipeline (build dataset, train model, evaluate)
python3 main.py
```

Default `main.py` call (example) writes `data/dataset.csv` and `data/model.joblib`. See `main.py` args in the script to adjust dataset size, digit length, and train/test split.

---

# Project layout

```
.
├─ big_number_properties.py    # feature extraction for a single integer
├─ dataset_builder.py          # generate datasets (list-of-dicts + save csv)
├─ model_trainer.py            # prepare data, train RandomForest, save artifact
├─ main.py                     # orchestrator: build dataset -> train -> evaluate
├─ data/                       # dataset/model outputs (created at runtime)
├─ requirements.txt
└─ README.md
```

---

# Requirements

Tested with:

* Python 3.10+ (should work with 3.8+)
* numpy
* pandas
* scikit-learn
* joblib

Optional (recommended for reliable prime handling & faster prime generation):

* sympy

Example `requirements.txt`:

```
numpy
pandas
scikit-learn
joblib
sympy  # optional, if you plan to use sympy for prime generation or more robust primality checks
```

Install with:

```bash
pip install -r requirements.txt
```

---

# How it works (overview)

1. **DatasetBuilder** produces `N` unique random integers of up to `max_size_of_number` digits. For each number it calls `BigNumberProperties` to compute a dictionary of features (digit counts, sums, binary stats, `is_prime`, etc.). Result saved as CSV and kept in memory as `list[dict]` → converted to `pd.DataFrame` for training.

2. **BigNumberProperties** contains many deterministic features derived from a single integer (decimal-digit statistics, binary statistics, Luhn, Armstrong, bit-length, etc.). It includes a Miller–Rabin-based `is_prime()` intended for numbers up to 2^64; for larger numbers use `sympy.isprime()` or a probabilistic MR tuned for larger sizes.

3. **ModelTrainer**:

   * selects numeric/bool feature columns,
   * encodes labels when needed (keeps a `LabelEncoder`),
   * splits train/test (stratified if requested),
   * trains a `RandomForestClassifier` (default `class_weight='balanced'`),
   * saves an artifact (a dict) containing: `{"model": model, "label_encoder": le, "feature_columns": feature_cols}` via `joblib.dump`.

4. **main.py** wires everything together and provides `load_model_and_make_predictions()` to load the artifact and predict on new data. The loader handles both the artifact dict and a raw saved sklearn model (backwards compatibility).

---

# Usage

## Generate dataset, train & evaluate (CLI)

The simplest run (defaults are in `main.py`):

```bash
python3 main.py
```

This will:

* generate a dataset (default size can be changed in `main.py`),
* save `data/dataset.csv`,
* train the model and save `data/model.joblib`,
* print evaluation metrics.

To customize, edit the `full_setup(...)` invocation in `main.py` or call the functions from another script.

## Load model & predict on new numbers

`main.py` exposes `load_model_and_make_predictions(model_filename, input_data)`.

Example usage in Python:

```python
from main import load_model_and_make_predictions
import pandas as pd

# Load model and predict on a DataFrame that contains the same feature columns
df_input = pd.read_csv("some_feature_dataframe.csv")
preds = load_model_and_make_predictions("data/model.joblib", df_input)
print(preds.head())
```

If `input_data` is `None`, the loader will generate a single random number and predict on it (useful for quick smoke tests).

### Predict from a raw integer (recommended pattern)

If you have a raw integer and want to get model prediction:

```python
from big_number_properties import BigNumberProperties
import pandas as pd
from main import load_model_and_make_predictions

n = 1234567891011
features = BigNumberProperties(n).get_properties()
df = pd.DataFrame([features])
pred = load_model_and_make_predictions("data/model.joblib", df)
print(pred.iloc[0])
```

This ensures the model receives exactly the features it expects.

---

# Design notes & caveats

* **Primality labeling**: `BigNumberProperties.is_prime()` uses Miller–Rabin bases deterministic for values below 2^64. If you generate numbers larger than that, labels may be incorrect. For larger numbers, either:

  * install & use `sympy.isprime()` for labeling, or
  * implement a probabilistic Miller–Rabin with appropriate bases and accept probabilistic labels.

* **Prime fraction target**: attempting to force a large fraction of primes for very large numbers is expensive (primes are rare as numbers grow). If you want many primes, reduce the digit size or use prime generation utilities (e.g., `sympy.randprime()`).

* **Feature stability**: saved model artifact contains `feature_columns`. When you do inference, ensure your input DataFrame provides exactly those features (missing columns are filled with 0 by the loader).

* **Imbalance**: predicting primes is typically an imbalanced classification task. The trainer uses `class_weight='balanced'` by default; monitor precision/recall and consider resampling or reweighting strategies if needed.

* **Reproducibility**: dataset generation uses `random`. For exact reproducibility, seed the RNG in `DatasetBuilder` or modify generation to accept a `random_state`.

---

# Troubleshooting & common errors

* `KeyError: "['is_prime'] not found in axis"`
  Reason: `is_prime` column is not numeric/bool (likely strings like `"PRIME"`). Fix:

  * regenerate dataset so `is_prime` is boolean/int, or
  * update `ModelTrainer.split_data()` to ignore missing drops (the codebase includes a robust version already).

* `Too many collisions while generating unique numbers`
  Reason: you requested more unique numbers than the number space allows for chosen `max_size_of_number`. Use larger digit length or reduce `number_of_entries`.

* `Slow prime generation` / `RuntimeError: Stopped after X attempts`
  Reason: trying to find many primes among very large numbers. Lower `max_size_of_number` or use `sympy.randprime()`.

* `Model saved as dict but load expects raw model`
  The project saves an artifact dict by design. `load_model_and_make_predictions` handles this format. If you saved a raw model previously, the loader still tries to be compatible.

If you run into anything not covered here, paste the traceback and I’ll help you pinpoint the issue.

---

# Development & tests

* Add unit tests for:

  * `BigNumberProperties` methods (edge cases: negative numbers, 0).
  * `DatasetBuilder` uniqueness and prime fraction constraints (use small digit sizes for fast testing).
  * `ModelTrainer` end-to-end training/evaluation on a synthetic toy dataset.

* Suggested commands for development:

```bash
# run flake8 / black if you want to lint/format
pip install -U black flake8
black .
flake8
```

---

# Contributing

Contributions welcome — open a PR with:

* a short description of the change,
* tests for new/changed behavior,
* update to README if the public interface changes.

---

# License

This project is released under the MIT License. See `LICENSE` (or paste your preferred license here).