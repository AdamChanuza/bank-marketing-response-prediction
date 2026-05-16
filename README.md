# Bank Marketing Response Prediction & Campaign Targeting Optimization

## Project Overview

This project predicts whether a bank client is likely to subscribe to a term deposit based on historical direct marketing campaign data.

The goal is not only to build a classification model, but also to use predicted probabilities for campaign targeting optimization. Instead of contacting all clients, the bank can prioritize clients with the highest predicted probability of positive response.

## Business Problem

Marketing campaigns usually have limited budgets and limited contact capacity. Contacting every client may be inefficient, especially when only a small share of clients respond positively.

This project answers the following question:

> Can machine learning help identify the clients most likely to respond positively to a bank marketing campaign?

## Dataset

The project uses the UCI Bank Marketing dataset.

The target variable is:

- `y = yes` — the client subscribed to a term deposit,
- `y = no` — the client did not subscribe.

The dataset is strongly imbalanced. Only about 11.27% of clients subscribed to a term deposit.

The `duration` variable was excluded from predictive modeling because it is only known after the phone call has already taken place. Including it would create data leakage in a realistic campaign targeting scenario.

## Project Workflow

The project includes:

1. Data loading and initial inspection
2. Exploratory data analysis
3. Target definition and feature selection
4. Train-test split and preprocessing pipeline
5. Baseline and advanced model training
6. Model comparison
7. Threshold analysis
8. Campaign targeting optimization
9. Model interpretability using permutation importance
10. Final model selection and artifact export

## Models Tested

The following models were evaluated:

- Logistic Regression
- Decision Tree
- Random Forest
- Extra Trees
- Gradient Boosting
- MLP Neural Network

## Model Comparison

The models were evaluated using accuracy, precision, recall, F1-score, ROC-AUC, and average precision.

| Model | Accuracy | Precision | Recall | F1-score | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Random Forest | 0.8730 | 0.4532 | 0.6164 | 0.5224 | 0.8079 |
| Gradient Boosting | 0.8569 | 0.4137 | 0.6487 | 0.5052 | 0.8164 |
| Extra Trees | 0.8540 | 0.4050 | 0.6315 | 0.4935 | 0.7991 |
| Decision Tree | 0.8280 | 0.3549 | 0.6444 | 0.4577 | 0.7960 |
| Logistic Regression | 0.9009 | 0.6905 | 0.2188 | 0.3322 | 0.8008 |
| MLP Neural Network | 0.9013 | 0.7106 | 0.2091 | 0.3231 | 0.8012 |

## Threshold Optimization

The default classification threshold of 0.5 was treated only as a technical benchmark.

For the final Random Forest model, threshold optimization showed that a threshold of 0.60 provides the best F1-score for the positive class.

Final Random Forest results with optimized threshold:

| Metric | Value |
|---|---:|
| Threshold | 0.60 |
| Accuracy | 0.8865 |
| Precision | 0.4967 |
| Recall | 0.5754 |
| F1-score | 0.5332 |
| ROC-AUC | 0.8079 |

Final confusion matrix:

|  | Predicted no | Predicted yes |
|---|---:|---:|
| Actual no | 6769 | 541 |
| Actual yes | 394 | 534 |

## Campaign Targeting Results

The strongest business result was achieved by using the model to rank clients by predicted probability.

When targeting only the top 10% of clients according to the Random Forest model:

- contacted clients: 823,
- positive responses found: 455,
- response rate: 55.29%,
- positive capture rate: 49.03%,
- lift vs baseline: 4.91.

This means that almost half of all positive responses in the test set could be captured by contacting only 10% of clients.

## Key Business Insight

The final model should be treated as a decision-support tool for campaign targeting.

Instead of using the model only as a binary classifier, the bank can use predicted probabilities to prioritize clients and adjust campaign size depending on budget, contact cost, and expected business value.

## Model Interpretability

Permutation importance was used to identify the most relevant predictors in the final Random Forest model.

The most important features included:

- `contact`,
- `emp.var.rate`,
- `euribor3m`,
- `nr.employed`,
- `campaign`,
- `month`,
- `poutcome`.

The interpretation shows that the model relies mainly on campaign-related and macroeconomic variables rather than only on demographic characteristics.

## Repository Structure

```text
bank-marketing-response-prediction/

├── data/
│   ├── raw/
│   │   └── README.md
│   └── processed/
│       └── README.md
│
├── notebooks/
│   └── 01_bank_marketing_response_prediction.ipynb
│
├── outputs/
│   ├── model_comparison_results.csv
│   ├── threshold_analysis_results.csv
│   ├── best_thresholds_by_model.csv
│   ├── campaign_targeting_results.csv
│   ├── random_forest_permutation_importance.csv
│   └── final_random_forest_predictions.csv
│
├── models/
│   └── .gitkeep
│
├── reports/
│   ├── figures/
│   │   ├── campaign_targeting_lift.svg
│   │   ├── model_comparison_metrics.svg
│   │   ├── random_forest_permutation_importance.svg
│   │   ├── random_forest_threshold_tradeoff.svg
│   │   └── README.md
│   └── html/
│       └── 01_bank_marketing_response_prediction.html
│
├── scripts/
│   └── generate_report_figures.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Generated Reports

The repository includes report-ready outputs in two forms:

- `reports/html/01_bank_marketing_response_prediction.html` — exported notebook report,
- `reports/figures/*.svg` — charts regenerated from the CSV files in `outputs/`.

To refresh the figures after rerunning the notebook:

```bash
python3 scripts/generate_report_figures.py
```

## Model Artifact Note

The trained `final_random_forest_model.joblib` file is generated locally by the notebook but is not tracked in this repository because it is a large exported artifact. The model can be recreated by running the notebook from start to finish.

## How to Run

Install the required packages:

```bash
pip install -r requirements.txt
```

Then open and run the notebook:

```text
notebooks/01_bank_marketing_response_prediction.ipynb
```

## Main Tools

- Python
- pandas
- NumPy
- scikit-learn
- matplotlib
- joblib
- Google Colab
- VS Code

## Final Recommendation

Random Forest with an optimized threshold of 0.60 is selected as the final classification model.

For highly selective campaign targeting, the bank should prioritize the top 10% of clients with the highest predicted probability of positive response.

For broader campaigns, Gradient Boosting should also be considered because of its strong probability-ranking performance.
