# Privacy and Data Handling Note

## 1. Data collected

The application processes a synthetic orders CSV containing:

- Customer names
- Email addresses
- Phone numbers
- Country
- Order dates
- Order amounts
- Order status
- Notes

Only synthetic data should be used for this demonstration.

## 2. Data processing

- CSV data is validated locally before database insertion.
- Email addresses and phone numbers in rejected-row records and reports are masked.
- Valid order records are stored in the local PostgreSQL database. Customer email addresses and phone numbers in accepted records are retained as provided.
- Duplicate order IDs are detected after trimming whitespace and normalizing case.
- Amounts and dates are parsed before database insertion.
- Aggregate import counts are printed; customer data is not printed.

## 3. PII protection

The application uses Microsoft Presidio and custom regular expressions to detect and mask selected personal information.

Reusable input and output protection helpers are provided. They are not currently connected to a live model pipeline.

The audit log stores:

- Event ID
- Timestamp
- Sanitized event type
- Sanitized user reference
- Whether PII was detected
- Detected entity types

The audit log does not store the original text or detected PII values.

## 4. Storage and access

- PostgreSQL runs locally in Docker for this demonstration.
- Database credentials are stored in `.env`.
- `.env` and customer data files are excluded from Git.
- Customer data should not be committed to source control.
- Generated reports and privacy audit logs are local files.

## 5. Retention

The conversation cleanup utility removes local conversation records older than the configured retention period (30 days by default).

This cleanup does not delete PostgreSQL order records, generated reports, audit logs, or data held by external providers.

A separate retention policy is required for those data stores.

## 6. External providers

No external model provider integration is currently configured in this demonstration.

Therefore, no claim is made about external provider data retention or deletion policies.

If a provider is integrated later, its data handling and retention terms must be reviewed and documented before deployment.

## 7. Limitations

This is a local demonstration, not a production privacy certification.

PII detection may produce false positives or miss some sensitive data. Detection and masking must be tested against the actual data types and use cases before production deployment.