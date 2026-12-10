\# Day 24 – Project Note



\## What I Did



I built a privacy-governance and CSV data-quality pipeline using Python and PostgreSQL.



I implemented CSV validation, duplicate detection, PII masking for rejected records, privacy-safe audit logging, conversation retention cleanup, and configurable rejection thresholds.



I added a data-quality report containing empty-value shares, duplicate rate, and orders per day. I also created automated tests for validation rules, repeated imports, duplicate IDs, and rejection thresholds.



The synthetic CSV contained 400 rows. The first database import loaded 39 records, identified 299 existing duplicates, and rejected 62 rows. A subsequent import loaded 0 new records and identified 338 duplicates, with 62 rejected rows.



The rejection threshold test blocked an import at 0.10 with exit code 1 and accepted it at 0.25 with exit code 0.



\## What I Learned



I learned how to validate CSV data before database insertion, use PostgreSQL conflict handling to make imports repeatable, and separate invalid records from accepted records.



I also learned how to mask personal information before writing rejected records, record privacy-safe audit metadata, and generate aggregate data-quality metrics.



Writing automated tests helped me verify edge cases and catch duplicate dictionary keys during code-quality checks.



\## What Is Still Unclear



The retention cleanup currently runs manually; automatic scheduling has not been configured.



The model input/output protection wrapper was tested with a fake model callable. A live external model provider has not been integrated.



The project uses synthetic data and local PostgreSQL. Production deployment, access controls, and provider-specific retention policies would need further evaluation.

