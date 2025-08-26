import joblib
from typing import Optional, Dict, Any, List
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
    classification_report,
)


class ModelTrainer:
    """
    Train a RandomForestClassifier to predict `target_col` from numeric/bool features.

    Usage:
        mt = ModelTrainer(df, target_col="is_prime", id_col="number", random_state=42)
        mt.split_data(test_size=0.2, stratify=True)
        mt.train_and_save_model("rf_model.joblib")
        metrics = mt.evaluate_model()
    """

    def __init__(
        self,
        dataset: pd.DataFrame,
        target_col: str = "is_prime",
        id_col: Optional[str] = "number",
        random_state: int = 42,
    ):
        self.dataset = dataset.copy()
        self.target_col = target_col
        self.id_col = id_col
        self.random_state = random_state

        self.model: Optional[RandomForestClassifier] = None
        self.le: Optional[LabelEncoder] = None
        self.feature_cols: List[str] = []

    def _prepare_labels(self, y: pd.Series) -> np.ndarray:
        """Ensure labels are numeric and return encoded labels. Save LabelEncoder if needed."""
        if pd.api.types.is_numeric_dtype(y) or pd.api.types.is_bool_dtype(y):
            # cast booleans to int to be safe
            return y.astype(int).to_numpy()
        else:
            # string/object labels -> encode
            self.le = LabelEncoder()
            return self.le.fit_transform(y)

    def split_data(self, test_size: float = 0.2, stratify: bool = True):
        """
        Split dataset into train/test reproducibly.
        If stratify=True and target is available, uses stratified split (better for imbalanced labels).
        """
        assert self.target_col in self.dataset.columns, f"{self.target_col} not in dataset"
        df = self.dataset.copy()
        if self.id_col and self.id_col in df.columns:
            df = df.drop(columns=[self.id_col])

        # safer: pick numeric + bool columns and explicitly exclude target_col if present
        num_bool = df.select_dtypes(include=[np.number, "bool"])
        feature_cols = [c for c in num_bool.columns if c != self.target_col]
        feature_df = num_bool[feature_cols]

        # Save selected feature column names
        self.feature_cols = feature_df.columns.tolist()

        X = feature_df.fillna(0)

        y_series = df[self.target_col]
        y = self._prepare_labels(y_series)

        strat = y if (stratify and len(np.unique(y)) > 1) else None

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=self.random_state, stratify=strat
        )

        self.X_train = X_train
        self.X_test = X_test
        self.y_train = y_train
        self.y_test = y_test

    def train_and_save_model(
        self,
        filename: str,
        n_estimators: int = 100,
        class_weight: Optional[str] = "balanced",
        compress: int = 3,
    ):
        """
        Train RandomForest on the prepared data and save model + metadata (encoder + features).
        """
        if not hasattr(self, "X_train"):
            raise RuntimeError("You must call split_data(...) before training.")

        # convert booleans to ints and ensure numpy numeric arrays
        X_train = self.X_train.astype(int)
        X_test = getattr(self, "X_test", None)
        y_train = self.y_train

        self.model = RandomForestClassifier(
            n_estimators=n_estimators, random_state=self.random_state, class_weight=class_weight
        )
        self.model.fit(X_train, y_train)

        # Save model + metadata so later inference can reconstruct exactly the same pipeline
        to_save = {
            "model": self.model,
            "label_encoder": self.le,            # may be None
            "feature_columns": self.feature_cols,
            "target_col": self.target_col,
        }
        joblib.dump(to_save, filename, compress=compress)

    def evaluate_model(self) -> Dict[str, Any]:
        """Evaluate the trained model on the test set and return multiple metrics."""
        if self.model is None:
            raise RuntimeError("Model has not been trained yet.")

        X_test = self.X_test.astype(int)
        y_true = self.y_test

        y_pred = self.model.predict(X_test)

        # if we encoded labels, inverse-transform predictions for human-readable report
        if self.le is not None:
            y_true_readable = self.le.inverse_transform(y_true)
            y_pred_readable = self.le.inverse_transform(y_pred)
        else:
            y_true_readable = y_true
            y_pred_readable = y_pred

        acc = accuracy_score(y_true, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_true, y_pred, average="binary" if len(np.unique(y_true)) == 2 else "weighted", zero_division=0
        )
        cm = confusion_matrix(y_true, y_pred)
        report = classification_report(y_true, y_pred, zero_division=0)

        return {
            "accuracy": acc,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "confusion_matrix": cm,
            "classification_report": report,
            "y_true_readable_sample": list(map(str, y_true_readable[:10])),
            "y_pred_readable_sample": list(map(str, y_pred_readable[:10])),
        }

    def full_setup(self, model_filename: str, test_size: float = 0.2, stratify: bool = True) -> Dict[str, Any]:
        """Convenience: split -> train -> save -> evaluate."""
        self.split_data(test_size=test_size, stratify=stratify)
        self.train_and_save_model(model_filename)
        return self.evaluate_model()
