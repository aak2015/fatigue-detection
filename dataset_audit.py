# pylint: disable=no-member
import sys
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

dataset = sys.argv[1]
outdir = sys.argv[2]

plots = os.path.join(outdir, "plots")
reports = os.path.join(outdir, "reports")

print("Loading dataset...")
df = pd.read_csv(dataset)

print("Dataset shape:", df.shape)


# BASIC SUMMARY

summary = df.describe(include='all').T
summary.to_csv(os.path.join(reports, "summary_statistics.csv"))

# MISSING VALUES

missing = df.isnull().sum()
missing.to_csv(os.path.join(reports, "missing_values.csv"))

plt.figure()
missing.sort_values().plot(kind="barh")
plt.title("Missing Values Per Column")
plt.tight_layout()
plt.savefig(os.path.join(plots, "missing_values.png"))
plt.close()

# UNIQUE VALUES

unique_counts = df.nunique()
unique_counts.to_csv(os.path.join(reports, "unique_values.csv"))

# LOW VARIANCE FEATURES

low_var = df.var(numeric_only=True).sort_values()
low_var.to_csv(os.path.join(reports, "feature_variance.csv"))

# CORRELATION MATRIX

print("Computing correlation matrix...")
corr = df.corr(numeric_only=True)

corr.to_csv(os.path.join(reports, "correlation_matrix.csv"))

plt.figure(figsize=(12,10))
plt.imshow(corr, aspect='auto')
plt.colorbar()
plt.title("Feature Correlation Heatmap")
plt.tight_layout()
plt.savefig(os.path.join(plots, "correlation_heatmap.png"))
plt.close()

# HIGH CORRELATION FEATURES

upper = corr.where(np.triu(np.ones(corr.shape), k=1).astype(bool))

high_corr = [
    column for column in upper.columns
    if any(upper[column] > 0.95)
]

pd.Series(high_corr).to_csv(os.path.join(reports, "highly_correlated_features.csv"))

# HISTOGRAMS FOR NUMERIC FEATURES

print("Generating histograms...")

numeric_cols = df.select_dtypes(include=np.number).columns

for col in numeric_cols[:25]:  # limit for speed
    plt.figure()
    df[col].hist(bins=50)
    plt.title(col)
    plt.tight_layout()
    plt.savefig(os.path.join(plots, f"hist_{col}.png"))
    plt.close()

# OUTLIER DETECTION

print("Detecting outliers...")

outlier_counts = {}

for col in numeric_cols:
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    outliers = df[(df[col] < q1 - 1.5*iqr) | (df[col] > q3 + 1.5*iqr)]
    outlier_counts[col] = len(outliers)

pd.Series(outlier_counts).to_csv(os.path.join(reports, "outlier_counts.csv"))

# ACTIVITY DISTRIBUTION

possible_labels = ["activity","Activity","label","sport","Sport"]

for col in possible_labels:
    if col in df.columns:
        activity_counts = df[col].value_counts()
        activity_counts.to_csv(os.path.join(reports,"activity_distribution.csv"))

        plt.figure()
        activity_counts.plot(kind="bar")
        plt.title("Activity Distribution")
        plt.tight_layout()
        plt.savefig(os.path.join(plots,"activity_distribution.png"))
        plt.close()

# TIME CONSISTENCY CHECK

time_cols = [c for c in df.columns if "time" in c.lower()]

if len(time_cols) > 0:
    tcol = time_cols[0]

    diffs = df[tcol].diff()

    diffs.describe().to_csv(os.path.join(reports,"time_interval_stats.csv"))

    plt.figure()
    diffs.hist(bins=50)
    plt.title("Sampling Interval Distribution")
    plt.tight_layout()
    plt.savefig(os.path.join(plots,"sampling_intervals.png"))
    plt.close()

print("Dataset audit finished.")