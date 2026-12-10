\# Day 24 – AI Use Log (Level L2)



\## AI Tool Used



ChatGPT was used as a development assistant throughout the implementation.



\## 1. Project Planning and Architecture



\*\*What I asked:\*\* Help me break down the privacy-governance assignment into manageable implementation steps and explain the purpose of each component.



\*\*What I accepted:\*\* Guidance on structuring the project into CSV validation, PII protection, audit logging, retention, PostgreSQL ingestion, and automated tests.



\*\*What I checked:\*\* I implemented the components locally and verified their behaviour through terminal commands and tests.



\## 2. CSV Validation and Database Ingestion



\*\*What I asked:\*\* Help with CSV validation rules, duplicate detection, PostgreSQL insertion, and repeatable imports.



\*\*What I accepted:\*\* Suggestions for validation functions, parameterized SQL, conflict handling, and configurable rejection thresholds.



\*\*What I checked:\*\* I ran the loader against 400 synthetic rows, checked the printed counts, inspected database row counts, and tested repeated imports.



\## 3. Privacy Protection and Audit Logging



\*\*What I asked:\*\* Help implement PII detection and masking, privacy-safe audit records, and retention cleanup.



\*\*What I accepted:\*\* Suggestions for using Presidio, regular expressions, masking rejected-row values, and recording audit metadata without original personal information.



\*\*What I checked:\*\* I inspected audit samples and rejected records. A field-aware scan confirmed that no full email addresses or phone numbers remained in rejected-row fields.



\## 4. Automated Testing and Debugging



\*\*What I asked:\*\* Help create tests for CSV validation, duplicate handling, rejection thresholds, and data-quality reporting. I also asked for help interpreting pytest and Ruff errors.



\*\*What I accepted:\*\* Test scenarios and targeted code corrections after reviewing the suggestions.



\*\*What I rejected or changed:\*\* I did not accept Ruff's automatic unsafe duplicate-key fix. I inspected the dictionary and manually removed the repeated entries to preserve the intended report structure.



\*\*What I checked:\*\* The final full test suite reported 43 passed, and `python -m ruff check .` reported all checks passed.



\## 5. Documentation



\*\*What I asked:\*\* Help structure the business case, plan, project note, blocker log, and privacy documentation.



\*\*What I accepted:\*\* Draft structures and explanations that I reviewed and adapted to reflect the actual project implementation.



\*\*What I checked:\*\* I compared the documentation with the implemented features and recorded limitations, including manual retention execution and the absence of a live external model integration.



\## 6. Human Review and Responsibility



I used ChatGPT to accelerate implementation and understand errors, but I reviewed the suggested code and ran the commands locally.



I used synthetic data only. I verified the results using pytest, Ruff, PostgreSQL queries, generated reports, and privacy scans.



The final implementation and verification decisions remained under my control.

