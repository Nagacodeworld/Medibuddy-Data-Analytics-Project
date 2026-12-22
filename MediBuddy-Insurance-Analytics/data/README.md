# MediBuddy insurance analytics data

## Raw source files

The original Excel workbooks are copied unchanged to this directory for reproducible local analysis. Keep these files private and do not commit or publish them. The source workbooks remain in the parent workspace as supplied.

- `Medibuddy_personal_details.xlsx`: `Policy no.`, `children`, `smoker`, `region`
- `Medibuddy_insurance_prices.xlsx`: `Policy no.`, `age`, `sex`, `bmi`, `charges in INR`

Initial inspection found 1,338 records in each workbook, one unique policy number per record, and complete key overlap. The appropriate merge key is `Policy no.`. The charge field's label specifies INR but does not establish whether the amount represents a premium, claim, or another expenditure measure; retain the source wording until clarified.

See the project README for the current scope and phase status. Cleaning and processed exports have not yet been performed.
