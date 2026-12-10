\# Day 24 – Blockers and Resolution Log



\## 1. CSV Validation and Test Issues



\*\*Blocker:\*\* During development, a Ruff check identified a useless expression in the CSV validation test file.



\*\*Resolution:\*\* Removed the unnecessary expression and reran the code-quality checks.



\## 2. Privacy Masking Verification



\*\*Blocker:\*\* An initial broad scan of rejected-row JSONL data produced false positives because numbers, dates, and identifiers could match the phone-number pattern.



\*\*Resolution:\*\* Changed the verification to inspect only the email and phone fields in rejected records. The field-aware scan passed without finding full email addresses or phone numbers.



\## 3. Data-Quality Report Metrics



\*\*Blocker:\*\* The original report did not include empty-value shares, duplicate rate, and orders per day.



\*\*Resolution:\*\* Added the calculations to the CSV loader and included the metrics in both accepted and blocked reports. Added regression tests to verify the results.



\## 4. Duplicate Dictionary Keys



\*\*Blocker:\*\* Ruff detected four repeated dictionary keys in the blocked-report dictionary.



\*\*Resolution:\*\* Inspected the report dictionary, removed the repeated entries, and reran the full test suite and Ruff successfully.



\## 5. Time Tracking



Exact minutes spent on individual blockers were not recorded during the implementation. The durations are therefore not reported rather than estimated.

