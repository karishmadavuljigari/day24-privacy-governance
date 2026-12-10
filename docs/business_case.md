\# Business Case – Privacy Governance and CSV Data Quality



\## 1. Business Problem



Businesses regularly receive order data through CSV exports from different systems. These files can contain missing fields, invalid email addresses, incorrect dates, invalid amounts, unsupported order statuses, and duplicate order IDs.



The files may also contain personal information such as customer email addresses and phone numbers. Loading poor-quality data directly into a database can create unreliable records and expose personal information unnecessarily.



Manual checking is time-consuming and difficult to repeat consistently.



\## 2. Proposed Solution



This project implements a Python-based privacy-governance and CSV data-quality pipeline.



The solution:



\- Validates incoming CSV records before database insertion.

\- Detects missing and invalid values.

\- Identifies duplicate order IDs, including differences in case and spacing.

\- Masks email addresses and phone numbers in rejected records.

\- Stores valid orders and rejected rows in separate PostgreSQL tables.

\- Blocks imports when the rejected-row percentage exceeds a configurable threshold.

\- Produces a data-quality report with empty-value shares, duplicate rate, and orders per day.

\- Records privacy-safe audit metadata.

\- Provides a retention cleanup utility for expired local conversation records.



\## 3. Business Benefits



\### Better data quality

Invalid records are identified before they enter the orders table. This reduces the risk of unreliable reporting and downstream processing errors.



\### Improved privacy protection

Rejected records have email addresses and phone numbers masked before they are written to rejection outputs. Audit records contain metadata rather than original personal information.



\### Controlled data ingestion

A configurable rejection threshold allows an import to be blocked when data quality falls below an acceptable level.



\### Easier monitoring

The generated report provides aggregate information about rejected records, empty values, duplicate IDs, and order dates.



\### Repeatability

Automated tests verify validation rules, duplicate handling, repeated imports, privacy protections, and rejection-threshold behaviour.



\## 4. Technology



\- Python 3.12

\- PostgreSQL 16 with pgvector image

\- psycopg

\- Microsoft Presidio and spaCy

\- pytest

\- Ruff



\## 5. Success Criteria



The project is considered successful when:



\- Valid records can be inserted into PostgreSQL.

\- Invalid records are rejected with a recorded reason.

\- Rejected-row outputs do not contain full email addresses or phone numbers.

\- Repeated imports do not create duplicate database records.

\- Imports are blocked when the configured rejection threshold is exceeded.

\- The data-quality report includes empty-value shares, duplicate rate, and orders per day.

\- Automated tests and code-quality checks pass.



\## 6. Limitations and Future Improvements



This is a demonstration using synthetic order data. It does not establish production readiness or guarantee detection of every possible form of personal information.



Future improvements could include scheduled retention execution, broader PII detection tests, monitoring dashboards, role-based database access, and integration with a production data-ingestion workflow.



\## 7. Conclusion



The project demonstrates how privacy checks, data validation, controlled ingestion, audit logging, and automated testing can work together in a repeatable CSV processing pipeline. It provides a foundation for safer and more reliable handling of business order data.

