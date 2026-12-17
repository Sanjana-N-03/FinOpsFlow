Exploratory Data Analysis (EDA)

This folder contains the EDA notebook, analysis code, visualizations, and key findings for the FinOpsFlow project.
FinOpsFlow – Exploratory Data Analysis (EDA)

Member 2 – Data Analyst

1. Project Overview
This project focuses on Exploratory Data Analysis (EDA) of cloud billing data to understand cloud expenditure, identify spending patterns, and detect unusual cost records.

The main goal is to help understand where cloud money is being spent and identify areas where cost optimisation may be possible.

2. Objectives
- Calculate total cloud expenditure.
- Analyse spending by service.
- Analyse spending by department and project.
- Study monthly cloud spending.
- Identify unusual cost records using the IQR method.
- Create charts and visualisations to understand spending patterns.

 3. Dataset Information
- Original records: 10,000
- Original columns: 44
- Final records: 10,000
- Final columns: 43
- Empty column removed: `ChargeClass`
- Duplicate records removed: 0

 4. Tools and Technologies
- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Google Colab

5. Data Cleaning
The following cleaning steps were performed:
- Checked and removed duplicate records.
- Removed the completely empty column.
- Converted date columns into datetime format.
- Converted cost and quantity columns into numeric format.
- Checked missing values.
- Extracted department, project, and environment information from the Tags column.

6. Exploratory Data Analysis
The following analyses were performed:
- Total cloud expenditure analysis.
- Service-wise spending analysis.
- Department-wise spending analysis.
- Project-wise spending analysis.
- Monthly spending analysis.
- Environment-wise spending analysis.
- Outlier detection using the IQR method.

 7. Key Findings
- Total net billed cost: 151.43 (currency not specified in the dataset summary).
- Highest spending service: Amazon Elastic Compute Cloud.
- Cost of the highest spending service: 88.28.
- The dataset contains billing records only for September 2024.
- High-cost outliers identified: 2,242.
- Low-cost outliers identified: 72.
- Negative billed costs were also observed and require investigation as they may represent credits or billing adjustments.

Note: Since the dataset contains only one month of records, a month-to-month spending trend cannot be established.

8. Conclusion
EDA helped us understand cloud spending patterns and identify the services contributing to cloud expenditure. Outlier detection also helped identify unusual cost records that may need further investigation.

This analysis can support better cloud cost monitoring and future cost optimisation.

 

