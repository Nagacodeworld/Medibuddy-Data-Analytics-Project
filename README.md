# Medibuddy-Data-Analytics-Project
End-to-end Healthcare Insurance Data Analytics and Machine Learning project using Python, SQL (if used), and Power BI.
# MediBuddy Insurance Data Analysis & Predictive Modelling

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-Regression-green)
![Status](https://img.shields.io/badge/Project-In%20Progress-orange)

## 1. Project Overview

The MediBuddy Insurance Data Analysis project focuses on analyzing health insurance expenditure, identifying important cost-related factors, and developing machine learning models to predict insurance charges.

The project uses Python for data analytics and machine learning, Antigravity for AI-assisted development, and Microsoft Power BI for interactive business intelligence dashboards.

The objective is to transform raw insurance data into meaningful insights that can support data-driven business decisions.

## 2. Business Objectives

The project investigates eight major business questions:

1. Does gender influence insurance expenditure?
2. What is the average expenditure per insurance policy?
3. Do geographical regions influence insurance charges?
4. Does the number of dependents affect insurance expenditure?
5. Is BMI associated with insurance charges?
6. Does smoking status influence insurance expenditure?
7. How does age affect insurance charges?
8. Can BMI-based wellness incentives or discounts be considered?

Additionally, the project develops and evaluates machine learning regression models to predict insurance charges.

## 3. Dataset Description

The project uses two Excel datasets.

### Dataset 1: Insurance Price

| Column | Description |
|---|---|
| Policy no. | Unique policy identifier |
| age | Policyholder age |
| sex | Gender |
| bmi | Body Mass Index |
| charges in INR | Insurance expenditure target |

### Dataset 2: Personal Details

| Column | Description |
|---|---|
| Policy no. | Unique policy identifier |
| children | Number of dependents |
| smoker | Smoking status |
| region | Geographical region |

### Dataset Information

- Insurance Price Records: 1,338
- Personal Details Records: 1,338
- Matching Policy IDs: 1,338
- Final Expected Records: 1,338
- Merge Key: Policy no.

The datasets are combined using a one-to-one merge on Policy no.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data analysis and development |
| Pandas | Data manipulation |
| NumPy | Numerical calculations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Scikit-learn | Machine learning |
| XGBoost | Advanced regression |
| Jupyter Notebook | Analysis documentation |
| Antigravity | AI-assisted development |
| Microsoft Power BI | Interactive dashboards |
| GitHub | Version control and hosting |

## 5. Project Architecture

```text
MediBuddy-Insurance-Analytics/
│
├── data/
│   ├── raw/
│   │   ├── personal_details.xlsx
│   │   └── insurance_price.xlsx
│   │
│   └── processed/
│       └── medibuddy_cleaned.csv
│
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_exploratory_analysis.ipynb
│   ├── 03_statistical_analysis.ipynb
│   └── 04_machine_learning.ipynb
│
├── src/
│   ├── data_cleaning.py
│   ├── eda.py
│   ├── model_training.py
│   └── evaluation.py
│
├── models/
│   └── best_model.pkl
│
├── reports/
│   ├── figures/
│   └── final_report.md
│
├── powerbi/
│   ├── MediBuddy_Dashboard.pbix
│   └── DAX_Measures.md
│
├── requirements.txt
├── README.md
└── .gitignore
```

## 6. Data Analysis Methodology

### Step 1: Data Cleaning

- Load both Excel datasets.
- Inspect columns and data types.
- Merge datasets using Policy no.
- Check missing values.
- Identify duplicate records.
- Validate numerical and categorical fields.
- Perform data quality checks.
- Export the cleaned dataset.

### Step 2: Exploratory Data Analysis

Perform analysis across:

- Age and insurance expenditure.
- Gender and insurance expenditure.
- BMI and insurance expenditure.
- Smoking status and expenditure.
- Number of children and expenditure.
- Regional expenditure differences.

### Step 3: Statistical Analysis

Apply:

- Descriptive statistics.
- Correlation analysis.
- Hypothesis testing.
- Welch's t-test.
- ANOVA and non-parametric alternatives.
- Multivariable regression.

### Step 4: Feature Engineering

Create additional analytical features:

- Age Group
- BMI Category
- Smoker Status
- Total Dependents
- Region Category

## 7. Machine Learning Methodology

This project uses supervised machine learning regression to predict insurance charges.

### Target Variable

`charges in INR`

### Input Features

- Age
- Gender
- BMI
- Children
- Smoker
- Region

### Algorithms

1. Linear Regression
2. Decision Tree Regressor
3. Random Forest Regressor
4. Gradient Boosting Regressor
5. XGBoost Regressor

### Model Evaluation

The following metrics are used:

| Metric | Description |
|---|---|
| MAE | Mean Absolute Error |
| MSE | Mean Squared Error |
| RMSE | Root Mean Squared Error |
| R² | Coefficient of Determination |

### Hyperparameter Optimization

Use GridSearchCV or RandomizedSearchCV with 5-fold cross-validation to optimize model performance.

The best-performing model is saved using Joblib.

## 8. Power BI Dashboard

The project includes four interactive dashboard pages.

### Page 1: Executive Overview
- Total Policies
- Average Charges
- Total Charges
- Average Age
- Average BMI
- Regional Analysis

### Page 2: Customer Health Analysis
- Age Analysis
- BMI Analysis
- Smoking Analysis
- Gender Analysis
- Dependents Analysis

### Page 3: Regional and Policy Analysis
- Regional Charges
- Policy Distribution
- Regional Cost Comparison
- Dependents Analysis

### Page 4: Machine Learning Performance
- Actual vs Predicted Charges
- Model Comparison
- MAE
- RMSE
- R² Score
- Feature Importance

Interactive slicers allow users to explore the data by age, gender, BMI category, smoking status and region.

## 9. Installation and Setup

### Prerequisites

- Python 3.10 or higher
- Microsoft Power BI Desktop
- Google Antigravity
- Git

### Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/MediBuddy-Insurance-Data-Analysis.git

cd MediBuddy-Insurance-Data-Analysis
```

### Create Virtual Environment

```bash
python -m venv venv
```

### Activate Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Jupyter Notebook

```bash
jupyter notebook
```

Execute the notebooks in numerical order, beginning with data cleaning.

## 10. Expected Project Deliverables

- Cleaned and merged insurance dataset.
- Data quality report.
- Exploratory data analysis.
- Statistical analysis.
- Machine learning model comparison.
- Hyperparameter tuning results.
- Saved predictive model.
- Interactive Power BI dashboard.
- DAX documentation.
- Final business analysis report.

## 11. Business Value

The analysis aims to help understand factors associated with insurance expenditure, evaluate cost patterns across policyholder groups, and explore predictive analytics for insurance planning.

The findings should support evidence-based business decisions while considering fairness, privacy, and responsible use of health-related information.

## 12. Limitations

- The dataset contains 1,338 records.
- The data represents a limited sample of policyholders.
- Insurance charges are not necessarily equivalent to actual paid claims.
- Correlation does not establish causation.
- Machine learning performance may vary on unseen datasets.
- The currency unit should be verified against the original dataset documentation.

## 13. Author

**Project:** MediBuddy Insurance Data Analysis and Predictive Modelling

**Domain:** Data Analytics and Machine Learning

**Tools:** Python | Antigravity | Power BI | Scikit-learn | XGBoost

**Repository:** MediBuddy-Insurance-Data-Analysis

---

*This project is developed for educational and data analytics portfolio purposes.*
