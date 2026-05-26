"""Predict per-session conversion using Logistic Regression / RF / Decision Tree."""
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, confusion_matrix,
                             roc_curve, auc, classification_report)

FEATURES_NUM = ["pages_visited", "click_count", "session_duration_min",
                "engagement_score", "bounce"]
FEATURES_CAT = ["device_type", "traffic_source", "browser", "user_type"]
TARGET = "conversion"


def prepare(df: pd.DataFrame):
    s = df.groupby("session_id").first().reset_index()
    X = s[FEATURES_NUM + FEATURES_CAT].copy()
    y = s[TARGET].astype(int)
    X = pd.get_dummies(X, columns=FEATURES_CAT, drop_first=True)
    scaler = StandardScaler()
    X[FEATURES_NUM] = scaler.fit_transform(X[FEATURES_NUM])
    return X, y, scaler


def train(df: pd.DataFrame, out_dir="outputs"):
    X, y, scaler = prepare(df)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2,
                                          stratify=y, random_state=42)
    models = {
        "LogisticRegression": (LogisticRegression(max_iter=1000, class_weight="balanced"),
                               {"C": [0.5, 1, 3]}),
        "DecisionTree":       (DecisionTreeClassifier(random_state=42, class_weight="balanced"),
                               {"max_depth": [5, 10]}),
        "RandomForest":       (RandomForestClassifier(random_state=42, n_jobs=-1,
                                                      class_weight="balanced"),
                               {"n_estimators": [200], "max_depth": [10, 20]}),
    }
    results, fitted = {}, {}
    for name, (est, grid) in models.items():
        gs = GridSearchCV(est, grid, cv=3, scoring="roc_auc", n_jobs=-1)
        gs.fit(Xtr, ytr)
        m = gs.best_estimator_
        proba = m.predict_proba(Xte)[:, 1]
        pred = (proba >= 0.5).astype(int)
        results[name] = {
            "best_params": gs.best_params_,
            "accuracy":  round(accuracy_score(yte, pred), 4),
            "precision": round(precision_score(yte, pred, zero_division=0), 4),
            "recall":    round(recall_score(yte, pred), 4),
            "f1":        round(f1_score(yte, pred, zero_division=0), 4),
            "roc_auc":   round(roc_auc_score(yte, proba), 4),
        }
        fitted[name] = m
        print(f"{name:18s} -> {results[name]}")

    best = max(results, key=lambda k: results[k]["roc_auc"])
    print(f"\n>>> Best: {best}")
    Path(f"{out_dir}/models").mkdir(parents=True, exist_ok=True)
    Path(f"{out_dir}/reports").mkdir(parents=True, exist_ok=True)
    Path(f"{out_dir}/charts").mkdir(parents=True, exist_ok=True)
    joblib.dump(fitted[best], f"{out_dir}/models/best_model.pkl")
    joblib.dump(scaler,        f"{out_dir}/models/scaler.pkl")

    # plots for best
    proba = fitted[best].predict_proba(Xte)[:, 1]
    pred = (proba >= 0.5).astype(int)
    cm = confusion_matrix(yte, pred)
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", ax=ax,
                xticklabels=["No", "Yes"], yticklabels=["No", "Yes"])
    ax.set_title(f"Confusion Matrix — {best}")
    fig.tight_layout(); fig.savefig(f"{out_dir}/charts/11_confusion_matrix.png", dpi=120); plt.close(fig)

    fpr, tpr, _ = roc_curve(yte, proba)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(fpr, tpr, label=f"AUC = {auc(fpr, tpr):.3f}")
    ax.plot([0, 1], [0, 1], "k--"); ax.set_title(f"ROC Curve — {best}")
    ax.set_xlabel("FPR"); ax.set_ylabel("TPR"); ax.legend()
    fig.tight_layout(); fig.savefig(f"{out_dir}/charts/12_roc_curve.png", dpi=120); plt.close(fig)

    importance = (fitted[best].feature_importances_
                  if hasattr(fitted[best], "feature_importances_")
                  else np.abs(fitted[best].coef_[0]))
    imp = pd.Series(importance, index=X.columns).sort_values(ascending=False).head(15)
    fig, ax = plt.subplots(figsize=(8, 6))
    imp[::-1].plot.barh(ax=ax, color="#16a085")
    ax.set_title(f"Top Features — {best}")
    fig.tight_layout(); fig.savefig(f"{out_dir}/charts/13_feature_importance.png", dpi=120); plt.close(fig)

    Path(f"{out_dir}/reports/model_comparison.json").write_text(
        json.dumps({"best": best, "results": results}, indent=2))
    Path(f"{out_dir}/reports/classification_report.txt").write_text(
        classification_report(yte, pred, target_names=["No", "Yes"]))
    return best, fitted, results


if __name__ == "__main__":
    df = pd.read_csv("data/processed/cleaned.csv")
    train(df)
