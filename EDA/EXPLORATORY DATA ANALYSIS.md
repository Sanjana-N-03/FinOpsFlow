&#x20;FINOPSFLOW – EXPLORATORY DATA ANALYSIS (EDA)





1\. Data Loading

Loaded the cleaned FinOpsFlow dataset using Pandas. It contains 10,000 rows and 43 columns with cloud billing information.



2\. Dataset Overview

Checked the dataset structure, data types, missing values and basic statistical summary to understand the data.



3\. Total Cloud Expenditure

Calculated total and average cloud expenditure using the `BilledCost` column. Created a bar chart to show overall spending.



4\. Spending by Service

Grouped cloud costs by `ServiceName` and identified the top 10 highest-spending services using a bar chart.



5\. Spending by Department

Extracted department details from the `Tags` column using `business\_unit` and analysed department-wise expenditure.



6\. Spending by Project

Extracted project details using the `application` field from `Tags` and compared project-wise expenditure.



7\. Monthly Spending

Analysed expenditure using `ChargePeriodStart`. The dataset contains only September 2024 records, so monthly trends could not be compared.



8\. Outlier Detection

Applied the IQR method to identify unusual billing records. Found 2,242 high-cost and 72 low-cost outliers. These records require further investigation.



9\. Spending by Environment

Extracted environment details from `Tags` and analysed spending across different environments such as development and production.



&#x20;Key Findings



The Exploratory Data Analysis was performed on the cleaned FinOpsFlow dataset containing 10,000 billing records and 43 columns.



The following findings were identified:



1\. Total Cloud Expenditure:The total net cloud expenditure was 151.43.



2\. Service Analysis: Amazon Elastic Compute Cloud was the highest-spending service, with an expenditure of 88.28.



3\. Department Analysis: PeoriaData was identified as the highest-spending business unit, with an expenditure of 153.61 in the earlier grouped analysis.



4\. Project Analysis: BrightPathMatrix was identified as the highest-spending project, with an expenditure of 153.61 in the earlier grouped analysis.



5\. Monthly Spending: The dataset contains billing records for September 2024 only, with a total expenditure of 151.43. A month-to-month trend could not be established.



6\. Anomaly Detection: The IQR method identified 2,242 high-cost outliers and 72 low-cost outliers.



7\. Environment Analysis: The development (dev) environment had the highest expenditure in the earlier grouped analysis, with a value of 178.88.



Conclusion



Exploratory Data Analysis was performed on the FinOpsFlow cloud billing dataset using Python.



Different analyses were conducted to understand overall cloud expenditure, service-wise spending, department-wise spending, project-wise spending, monthly expenditure, and environment-wise costs.



Matplotlib and Seaborn were used to create visualizations, including bar charts, line charts, and boxplots.



The IQR method was applied to identify unusual billing records. The analysis also highlighted the importance of billing adjustments and missing tags when interpreting cloud expenditure.



Overall, this analysis provides useful insights into cloud spending patterns and can help organizations monitor cloud expenses and improve cost management.

