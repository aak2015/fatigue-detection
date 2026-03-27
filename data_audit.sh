#!/bin/bash

DATASET="$1"
OUTDIR="dataset_audit"

echo "Starting dataset audit..."

mkdir -p $OUTDIR
mkdir -p $OUTDIR/plots
mkdir -p $OUTDIR/reports

echo "Basic dataset info..."
wc -l $DATASET > $OUTDIR/reports/row_count.txt
head -n 5 $DATASET > $OUTDIR/reports/sample_rows.txt
head -n 1 $DATASET | tr ',' '\n' > $OUTDIR/reports/column_list.txt

echo "Checking column consistency..."
awk -F, '{print NF}' $DATASET | sort | uniq -c > $OUTDIR/reports/column_counts.txt

echo "Running Python dataset analysis..."
python dataset_audit.py $DATASET $OUTDIR

echo "Audit complete."
echo "Results stored in $OUTDIR/"