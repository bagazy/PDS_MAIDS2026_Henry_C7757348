
# Mobile Money Fraud Detection (PaySim)
# Outline: 1) Load and inspect, 2) Clean, 3) EDA, 4) Outlier experiment, 5) Features and split, 6) Models,
# 7) Evaluation, 8) Leakage check, 9) Deployment (Gradio).

import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler, FunctionTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import (classification_report, confusion_matrix, ConfusionMatrixDisplay,
                             roc_auc_score, average_precision_score, roc_curve,
                             precision_recall_curve, precision_score, recall_score, f1_score)

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid")
RANDOM_STATE = 123

# 1. Load and inspect


DATA_PATH = "Financial_Transactions.csv"  # change to the .xlsx name if you upload the Excel file

df = pd.read_csv(DATA_PATH)
print("Shape:", df.shape)
df.info()
df.head()

# missing values
print("Missing values per column:\n", df.isna().sum(), "\n")
print("Rows with any missing value:", df.isna().any(axis=1).sum(),
      f"({df.isna().any(axis=1).mean():.1%})")
print("Duplicate rows:", df.duplicated().sum())

money_cols = ["amount", "oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", "newbalanceDest"]
print("\nNegative values:\n", (df[money_cols] < 0).sum())

print("\nClass balance (isFraud):\n", df["isFraud"].value_counts(normalize=True).rename("share"))

# Observations
# About 23% of rows have at least one missing value. Dropping them all would waste a lot of data, so we impute
# inside the modelling pipeline (after the train/test split, so test data never influences the imputer).
# Some balances are negative, which is impossible, so they are treated as invalid and set to missing.
# The fraud rate is far higher than in real mobile-money data, so the dataset has clearly been sampled or
# rebalanced. Accuracy alone is misleading, so we report precision, recall, F1, ROC-AUC and PR-AUC.

# 2. Cleaning

clean = df.copy()
for c in ["oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", "newbalanceDest"]:
    clean.loc[clean[c] < 0, c] = np.nan          # invalid -> missing, imputed later

# 'Amount Category' is just a binned copy of amount; identifiers are unique per row -> no predictive value
clean["dest_is_merchant"] = clean["nameDest"].astype(str).str.startswith("M").astype(int)
clean = clean.drop(columns=["Amount Category", "nameOrig", "nameDest"])


#  3. Exploratory data analysis

print(clean[money_cols].describe().T)
print("\nSkewness:\n", clean[money_cols].skew())
print("\nMode of 'type':", clean["type"].mode().iloc[0])

fig, axes = plt.subplots(1, 3, figsize=(17, 4.5))

clean["isFraud"].value_counts().sort_index().plot.bar(ax=axes[0], color=["#4c72b0", "#c44e52"])
axes[0].set_xticklabels(["Legit", "Fraud"], rotation=0)
axes[0].set_title("Class balance")

ct = clean.groupby("type")["isFraud"].agg(["sum", "count"])
ct["rate"] = ct["sum"] / ct["count"]
sns.barplot(x=ct.index, y=ct["rate"], ax=axes[1], color="#c44e52")
axes[1].set_title("Fraud rate by transaction type")
axes[1].set_ylabel("Fraud rate")

sns.boxplot(data=clean, x="isFraud", y="amount", ax=axes[2], showfliers=True)
axes[2].set_yscale("log")
axes[2].set_xticklabels(["Legit", "Fraud"])
axes[2].set_title("Amount by class (log scale)")
plt.tight_layout()
plt.savefig("eda_overview.png", dpi=150)
plt.show()
print(ct)


# Fraud appears only in `TRANSFER` and `CASH_OUT` transactions, and fraudulent amounts are typically much larger.

fig, axes = plt.subplots(1, 2, figsize=(15, 5))
sns.heatmap(clean[money_cols + ["step", "isFraud"]].corr(), annot=True, fmt=".2f", cmap="coolwarm",
            center=0, ax=axes[0])
axes[0].set_title("Correlation matrix")

# boxplot of numeric columns on a log scale (a single linear axis hides everything but the largest values)
np.log10(clean[money_cols].clip(lower=0) + 1).plot.box(ax=axes[1])
axes[1].set_title("Boxplot of money columns (log10 scale) to show outliers")
axes[1].tick_params(axis="x", rotation=30)
plt.tight_layout()
plt.savefig("eda_corr_box.png", dpi=150)
plt.show()

# IQR outlier counts
q1, q3 = clean["amount"].quantile([.25, .75]); iqr = q3 - q1
n_out = ((clean["amount"] > q3 + 1.5 * iqr) | (clean["amount"] < q1 - 1.5 * iqr)).sum()
print(f"IQR outliers in amount: {n_out} ({n_out / clean['amount'].notna().sum():.1%})")


# 4. Outlier experiment: effect on mean, median and mode
s = clean["amount"].dropna()
high = pd.concat([s, pd.Series([s.max() * 5])], ignore_index=True)
low = pd.concat([s, pd.Series([s.min() - (s.max() - s.min())])], ignore_index=True)  # illustrative only (goes negative)

def stats(x):
    return pd.Series({"mean": x.mean(), "median": x.median(), "mode": x.mode().iloc[0],
                      "std": x.std(), "skew": x.skew()})

comparison = pd.DataFrame({"original": stats(s), "with high outlier": stats(high),
                           "with low outlier": stats(low)}).round(2)
print(comparison)

# Reading the table: the mean, standard deviation and skew move noticeably when one extreme value is added, while
# the median barely changes, so the median is the robust measure for skewed money data. The mode of a continuous
# variable is not informative, so it is better used for categorical columns such as `type`.


#  5. Features and train/test split

def add_features(d):
    d = d.copy()
    d["errorBalanceOrig"] = d["newbalanceOrig"] + d["amount"] - d["oldbalanceOrg"]
    d["errorBalanceDest"] = d["oldbalanceDest"] + d["amount"] - d["newbalanceDest"]
    d["hour"] = d["step"] % 24
    return d

data = add_features(clean)
y = data["isFraud"]
X = data.drop(columns=["isFraud"])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=RANDOM_STATE)
print("Train fraud rate:", round(y_train.mean(), 4), "| Test fraud rate:", round(y_test.mean(), 4))

cat_cols = ["type"]
num_cols = [c for c in X.columns if c not in cat_cols]

def make_preprocessor(num, scale):
    num_steps = [("impute", SimpleImputer(strategy="median", add_indicator=True))]
    if scale:
        num_steps.append(("scale", StandardScaler()))
    return ColumnTransformer([
        ("num", Pipeline(num_steps), num),
        ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                          ("ohe", OneHotEncoder(handle_unknown="ignore"))]), cat_cols),
    ])

def build_models(num):
    return {
        "Logistic Regression": Pipeline([("prep", make_preprocessor(num, True)),
                                         ("clf", LogisticRegression(max_iter=2000, class_weight="balanced"))]),
        "Random Forest": Pipeline([("prep", make_preprocessor(num, False)),
                                   ("clf", RandomForestClassifier(n_estimators=300, class_weight="balanced",
                                                                  n_jobs=-1, random_state=RANDOM_STATE))]),
        "Gradient Boosting": Pipeline([("prep", make_preprocessor(num, False)),
                                       ("clf", HistGradientBoostingClassifier(random_state=RANDOM_STATE))]),
    }


#  6. Train models and cross-validate

models = build_models(num_cols)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

for name, m in models.items():
    cv_auc = cross_val_score(m, X_train, y_train, cv=cv, scoring="roc_auc", n_jobs=-1)
    m.fit(X_train, y_train)
    print(f"{name:20s} 5-fold CV ROC-AUC: {cv_auc.mean():.4f} +/- {cv_auc.std():.4f}")


# ## 7. Evaluation on the held-out test set

def evaluate(models, X_te, y_te):
    rows, probs = [], {}
    for name, m in models.items():
        p = m.predict_proba(X_te)[:, 1]
        pred = (p >= 0.5).astype(int)
        probs[name] = p
        rows.append({"Model": name,
                     "Precision": precision_score(y_te, pred), "Recall": recall_score(y_te, pred),
                     "F1": f1_score(y_te, pred), "ROC-AUC": roc_auc_score(y_te, p),
                     "PR-AUC": average_precision_score(y_te, p)})
    return pd.DataFrame(rows).set_index("Model").round(4), probs

results, probs = evaluate(models, X_test, y_test)
results


fig, axes = plt.subplots(1, 3, figsize=(18, 5))
for name, p in probs.items():
    fpr, tpr, _ = roc_curve(y_test, p)
    axes[0].plot(fpr, tpr, label=f"{name} (AUC={roc_auc_score(y_test, p):.3f})")
    pr, rc, _ = precision_recall_curve(y_test, p)
    axes[1].plot(rc, pr, label=f"{name} (AP={average_precision_score(y_test, p):.3f})")
axes[0].plot([0, 1], [0, 1], "k--", alpha=.4)
axes[0].set(xlabel="False positive rate", ylabel="True positive rate", title="ROC curve"); axes[0].legend()
axes[1].set(xlabel="Recall", ylabel="Precision", title="Precision-recall curve"); axes[1].legend()
results[["Precision", "Recall", "F1", "ROC-AUC", "PR-AUC"]].plot.bar(ax=axes[2], rot=15)
axes[2].set_ylim(0, 1.3); axes[2].set_title("Model comparison")
axes[2].legend(ncol=3, fontsize=8, loc="upper center")
plt.tight_layout(); plt.savefig("model_curves.png", dpi=150); plt.show()


fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
for ax, (name, m) in zip(axes, models.items()):
    ConfusionMatrixDisplay.from_estimator(m, X_test, y_test, display_labels=["Legit", "Fraud"],
                                          cmap="Blues", ax=ax, colorbar=False)
    ax.set_title(name)
plt.tight_layout(); plt.savefig("confusion_matrices.png", dpi=150); plt.show()

best_name = results["PR-AUC"].idxmax()
print(f"Best model by PR-AUC: {best_name}\n")
print(classification_report(y_test, models[best_name].predict(X_test), target_names=["Legit", "Fraud"]))


# Which features drive the best model? (permutation importance on the test set)
best = models[best_name]
imp = permutation_importance(best, X_test, y_test, scoring="average_precision",
                             n_repeats=5, random_state=RANDOM_STATE, n_jobs=-1)
imp_s = pd.Series(imp.importances_mean, index=X_test.columns).sort_values()
imp_s.plot.barh(figsize=(8, 5), color="#4c72b0")
plt.title(f"Permutation importance ({best_name})"); plt.xlabel("Drop in PR-AUC when shuffled")
plt.tight_layout(); plt.savefig("feature_importance.png", dpi=150); plt.show()


# Trade-off between catching fraud and false alarms: choose a threshold instead of defaulting to 0.5
p = probs[best_name]
pr, rc, th = precision_recall_curve(y_test, p)
ok = np.where(pr[:-1] >= 0.90)[0]
if len(ok):
    i = ok[0]
    print(f"At threshold {th[i]:.3f}: precision {pr[i]:.3f}, recall {rc[i]:.3f}")


# 8. Leakage check: do the balance columns give the answer away?
# The case study says fraudulent transactions were *nullified*, so balances may reflect that and leak the label.
# We retrain without any balance-based features and compare.


balance_feats = ["oldbalanceOrg", "newbalanceOrig", "oldbalanceDest", "newbalanceDest",
                 "errorBalanceOrig", "errorBalanceDest"]
num_nobal = [c for c in num_cols if c not in balance_feats]
nb_models = build_models(num_nobal)
for m in nb_models.values():
    m.fit(X_train[num_nobal + cat_cols], y_train)
nb_results, _ = evaluate(nb_models, X_test[num_nobal + cat_cols], y_test)

compare = pd.concat({"with balances": results, "without balances": nb_results}, axis=1)
print(compare[[("with balances", "F1"), ("without balances", "F1"),
               ("with balances", "PR-AUC"), ("without balances", "PR-AUC")]])



#9. Save the model and build the Gradio demo

import joblib
joblib.dump(models[best_name], "fraud_model.joblib")
model = joblib.load("fraud_model.joblib")

def predict_fraud(step, type_, amount, oldbalanceOrg, newbalanceOrig,
                  oldbalanceDest, newbalanceDest, dest_is_merchant):
    row = pd.DataFrame([{
        "step": step, "type": type_, "amount": amount,
        "oldbalanceOrg": oldbalanceOrg, "newbalanceOrig": newbalanceOrig,
        "oldbalanceDest": oldbalanceDest, "newbalanceDest": newbalanceDest,
        "dest_is_merchant": int(dest_is_merchant)}])
    row = add_features(row)[X_train.columns]
    prob = float(model.predict_proba(row)[0, 1])
    return ("FRAUD" if prob >= 0.5 else "Legit"), round(prob, 4)

print(predict_fraud(544, "TRANSFER", 179997.78, 179997.78, 0, 0, 0, 0))


LAUNCH_GRADIO = False  # set True in Colab
if LAUNCH_GRADIO:
    import gradio as gr
    gr.Interface(
        fn=predict_fraud,
        inputs=[gr.Number(label="step (hour of simulation)"),
                gr.Dropdown(["CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"], label="type"),
                gr.Number(label="amount"), gr.Number(label="oldbalanceOrg"), gr.Number(label="newbalanceOrig"),
                gr.Number(label="oldbalanceDest"), gr.Number(label="newbalanceDest"),
                gr.Checkbox(label="Destination is a merchant")],
        outputs=[gr.Textbox(label="Prediction"), gr.Number(label="Fraud probability")],
        title="Mobile money fraud detector").launch()