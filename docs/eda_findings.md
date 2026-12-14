# DemandIQ - Exploratory Data Analysis

## 1. Project Overview

DemandIQ is a retail demand forecasting and
inventory optimization project.

## 2. Dataset Information

- Dataset: Corporación Favorita Store Sales
- Source: Kaggle
- Records: 3,000,888
- Columns: 6
- Period: 2013-01-01 to 2017-08-15

## 3. Data Quality

- Missing values: 0
- Duplicate rows: 0
- Date column converted to datetime.

## 4. Sales Distribution

The sales distribution is right-skewed.
Most observations have relatively low sales,
while a smaller number have high sales.

## 5. Business Analysis

### Product Family Analysis
The top-performing product families based on total sales include:

    GROCERY I        3.434627e+08
    BEVERAGES        2.169545e+08
    PRODUCE          1.227047e+08
    CLEANING         9.752129e+07
    DAIRY            6.448771e+07
    BREAD/BAKERY     4.213395e+07
    POULTRY          3.187600e+07
    MEATS            3.108647e+07
    PERSONAL CARE    2.459205e+07
    DELI             2.411032e+07

    CLEANING recorded the highest total sales among the displayed product families.

### Store Performance
The top-performing stores based on total sales are:

    44    6.208755e+07
    45    5.449801e+07
    47    5.094831e+07
    3     5.048191e+07
    49    4.342010e+07
    46    4.189606e+07
    48    3.593313e+07
    51    3.291149e+07
    8     3.049429e+07
    50    2.865302e+07

    store 44 recorded the highest total sales among the analysed stores.

### Weekday Analysis
Average sales by weekday
   
    Monday       346.544732
    Tuesday      319.823843
    Wednesday    332.909401
    Thursday     283.540517
    Friday       325.238138
    Saturday     433.336472
    Sunday       463.085366

    Sunday recorded the highest average sales, While Thursday recorded the lowest sales.This indicates potential weeekly demand patterns.


## 6. Key Findings

    1.The dataset contains 3,000,888 records.
    2.The dataset contains 6 columns.
    3.No missing values were detected.
    4.No duplicate rows were detected.
    5.Sales distribution is strongly right-skewed.
    6.Mean sales are 357.78, while median sales are 11.
    7.Maximum recorded sales are 124,717.
    8.Minimum recorded sales are zero.
    9.There are 939,130 zero-sales records.
    10.CLEANING is the highest-selling product family among the displayed results.
    11.Store 44 has the highest total sales.
    12.Sunday has the highest average sales among weekdays.

## 7. Next Steps

- MySQL database development
- Data preparation
- Feature engineering
- Demand forecasting
- Model evaluation
- Inventory optimization
