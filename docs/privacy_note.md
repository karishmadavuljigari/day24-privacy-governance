\# Privacy and Data Handling Note



\## 1. Data collected



The application processes an orders CSV containing:

\- Customer names

\- Email addresses

\- Phone numbers

\- Country

\- Order dates

\- Order amounts

\- Order status

\- Notes



\## 2. Data processing



\- CSV data is validated locally before database insertion.

\- Email addresses and phone numbers in rejected-row reports are masked.

\- Duplicate order IDs are detected after trimming whitespace and normalizing case.

\- Valid order records are stored in the local PostgreSQL database.

\- Amounts and dates are parsed before database insertion.



\## 3. PII protection



The application uses Microsoft Presidio and custom regular expressions

to detect and mask selected personal information.



The audit log stores:

\- Event ID

\- Timestamp

\- Event type

\- Pseudonymous user reference

\- Whether PII was detected

\- Detected entity types



It does not intentionally store the original text.



\## 4. Storage and access



\- PostgreSQL runs locally in Docker for this demonstration.

\- Database credentials are stored in `.env`.

\- `.env` and customer data files are excluded from Git.

\- Customer data should not be committed to source control.



\## 5. Retention



The conversation cleanup utility removes local conversation

records older than the configured retention period (30 days by default).



This cleanup does not delete PostgreSQL order records or

data held by external providers.



\## 6. External providers



No external model provider integration is currently configured

in this demonstration.



Therefore, no claim is made about external provider data retention

or deletion policies.



If a provider is integrated later, its data handling and retention

terms must be reviewed and documented before deployment.



\## 7. Limitations



This is a local demonstration, not a production privacy certification.



PII detection may produce false positives or miss some sensitive data.

Detection and masking must be tested against the actual data types

and use cases before production deployment.

