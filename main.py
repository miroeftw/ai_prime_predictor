# main.py
import os
from typing import Optional
import pandas as pd
import joblib

from dataset_builder import DatasetBuilder
from model_trainer import ModelTrainer
from big_number_properties import BigNumberProperties


def full_setup(
    number_of_entries: int,
    max_size_of_number: int,
    dataset_location: str,
    model_filename: str,
    train_size: float = 0.8,
) -> dict:
    """
    Build dataset, save CSV, train model and evaluate.

    - train_size: fraction of data used for training (0..1). Converted to test_size internally.
    Returns evaluation metrics dict from ModelTrainer.evaluate_model().
    """
    # create parent dir for dataset and model
    os.makedirs(os.path.dirname(dataset_location) or ".", exist_ok=True)
    os.makedirs(os.path.dirname(model_filename) or ".", exist_ok=True)

    # Build dataset (DatasetBuilder.dataset is a list of dicts)
    dataset_builder = DatasetBuilder(number_of_entries, max_size_of_number)
    # Save csv
    dataset_builder.save_to_csv(dataset_location)

    # Convert dataset to DataFrame before passing to ModelTrainer
    df = pd.DataFrame(dataset_builder.dataset)

    # Initialize trainer with DataFrame
    model_trainer = ModelTrainer(df, target_col="is_prime", id_col="number", random_state=42)

    # Convert train_size -> test_size for ModelTrainer.full_setup semantics
    test_size = 1.0 - train_size
    metrics = model_trainer.full_setup(model_filename, test_size=test_size, stratify=True)

    return metrics


def load_model_and_make_predictions(model_filename: str, input_data: Optional[pd.DataFrame] = None) -> pd.Series:
    """
    Load saved model artifact (dict saved by ModelTrainer.train_and_save_model)
    and make predictions on input_data.

    If input_data is None, generate a single random example (with the same features).
    input_data should be either:
      - a pd.DataFrame already containing feature columns (or superset), or
      - a list/dict convertible to pd.DataFrame with keys matching feature names.

    Returns a pd.Series of readable predicted labels.
    """
    # Load artifact (we expect a dict: {"model":..., "label_encoder":..., "feature_columns": ...})
    artifact = joblib.load(model_filename)
    if isinstance(artifact, dict) and "model" in artifact:
        model = artifact["model"]
        le = artifact.get("label_encoder", None)
        feature_cols = artifact.get("feature_columns", None)
    else:
        # Backwards compatibility: user may have saved the raw model
        model = artifact
        le = None
        feature_cols = None

    # If no input_data: create a single example using DatasetBuilder/BigNumberProperties
    if input_data is None:
        # generate one random number and turn into features
        db = DatasetBuilder(1, 16)  # single entry, up to 16 digits
        # db.dataset is a list of dicts: convert to df and take the first row
        input_df = pd.DataFrame(db.dataset)
    else:
        if not isinstance(input_data, pd.DataFrame):
            input_df = pd.DataFrame(input_data)
        else:
            input_df = input_data.copy()

    # If feature columns were saved, pick them (and fill missing columns)
    if feature_cols is not None:
        # create missing columns filled with 0
        for col in feature_cols:
            if col not in input_df.columns:
                input_df[col] = 0
        X = input_df[feature_cols].fillna(0)
    else:
        # If we don't have saved feature list, try to infer numeric/bool columns
        import numpy as np
        X = input_df.select_dtypes(include=[np.number, "bool"]).fillna(0)

    # Cast booleans to ints and ensure numeric array
    X = X.astype(int)

    # Predict
    preds = model.predict(X)

    # If label encoder exists, inverse transform to readable labels
    if le is not None:
        try:
            readable = le.inverse_transform(preds)
        except Exception:
            # If preds are strings already or incompatible shape
            readable = preds
    else:
        readable = preds

    return pd.Series(readable)


if __name__ == "__main__":
    metrics = full_setup(
        number_of_entries=20000,
        max_size_of_number=16,
        dataset_location="data/dataset.csv",
        model_filename="data/model.joblib",
        train_size=0.8,
    )
    print("Training metrics:", metrics)

    # load model and run a sample prediction
    preds = load_model_and_make_predictions("data/model.joblib", input_data=None)
    print("Sample prediction(s):", preds.head().tolist())
