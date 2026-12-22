# Power BI DAX measures

Import `data/processed/medibuddy_powerbi.csv` and rename its table to **MediBuddy BI**. The test-only prediction columns are blank on training rows. Currency measures use INR, as stated by the source header.

```DAX
Total Policies =
COUNTROWS('MediBuddy BI')

Average Charges (INR) =
AVERAGE('MediBuddy BI'[charges_inr])

Total Charges (INR) =
SUM('MediBuddy BI'[charges_inr])

Average Age (Years) =
AVERAGE('MediBuddy BI'[age])

Average BMI (kg/m2) =
AVERAGE('MediBuddy BI'[bmi])

Smoker Share =
DIVIDE(
    CALCULATE(COUNTROWS('MediBuddy BI'), 'MediBuddy BI'[smoker] = "yes"),
    COUNTROWS('MediBuddy BI')
)

Test Prediction Count =
COUNTROWS(
    FILTER(
        'MediBuddy BI',
        'MediBuddy BI'[is_test_set] = 1
            && NOT(ISBLANK('MediBuddy BI'[predicted_charges_inr]))
    )
)

Test MAE (INR) =
AVERAGEX(
    FILTER(
        'MediBuddy BI',
        'MediBuddy BI'[is_test_set] = 1
            && NOT(ISBLANK('MediBuddy BI'[predicted_charges_inr]))
    ),
    ABS('MediBuddy BI'[charges_inr] - 'MediBuddy BI'[predicted_charges_inr])
)

Test MSE (INR^2) =
AVERAGEX(
    FILTER(
        'MediBuddy BI',
        'MediBuddy BI'[is_test_set] = 1
            && NOT(ISBLANK('MediBuddy BI'[predicted_charges_inr]))
    ),
    POWER('MediBuddy BI'[charges_inr] - 'MediBuddy BI'[predicted_charges_inr], 2)
)

Test RMSE (INR) =
SQRT([Test MSE (INR^2)])

Test R-squared =
VAR TestRows =
    FILTER(
        'MediBuddy BI',
        'MediBuddy BI'[is_test_set] = 1
            && NOT(ISBLANK('MediBuddy BI'[predicted_charges_inr]))
    )
VAR TestCount = COUNTROWS(TestRows)
VAR MeanActual = AVERAGEX(TestRows, 'MediBuddy BI'[charges_inr])
VAR SSE = SUMX(TestRows, POWER('MediBuddy BI'[residual_inr], 2))
VAR SST = SUMX(TestRows, POWER('MediBuddy BI'[charges_inr] - MeanActual, 2))
RETURN
    IF(TestCount < 2 || SST = 0, BLANK(), 1 - DIVIDE(SSE, SST))
```

## Measure behavior

- Policy, expenditure, age, BMI, and smoker-share measures respond to the report slicers.
- Test error measures calculate only for rows with `is_test_set = 1`; slicers can filter the test subset. They will differ from the overall test metrics when a slicer narrows the population.
- The model comparison and permutation-importance CSVs are global model outputs, not customer-level tables. Keep their slicer interactions disabled and label them as overall evaluation/importance results.
- The source calls the target `charges in INR` but does not define whether it means premiums, claims, or another expenditure amount.
