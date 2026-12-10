\# Day 24 - Privacy Governance and CSV Data Quality



\## Overview



A Python privacy-governance demonstration featuring PII detection,

privacy-safe audit logging, conversation retention cleanup,

CSV validation, and PostgreSQL ingestion.



\## Technology



\- Python 3.12

\- Microsoft Presidio

\- spaCy

\- PostgreSQL 16 with pgvector image

\- psycopg 3

\- pytest



\## Features



\- Detect and mask email addresses and phone numbers.

\- Record privacy-safe audit metadata.

\- Remove expired local conversation records.

\- Validate CSV fields and detect duplicate order IDs.

\- Parse supported dates and currency amounts.

\- Mask personal information in rejected-row reports.

\- Load accepted orders into PostgreSQL.

\- Support idempotent imports.

\- Generate data quality reports.

\- Block imports when the rejection share exceeds a configured threshold.



\## Setup



Create and activate a virtual environment:



```cmd

python -m venv .venv

.venv\\Scripts\\activate



```markdown

```



Install dependencies:



```cmd

pip install -r requirements.txt

```



Install the English spaCy model:



```cmd

python -m spacy download en\_core\_web\_sm

```



\## Database



For a fresh setup, start PostgreSQL:



```cmd

docker run --name day24\_postgres -e POSTGRES\_DB=day24\_privacy -e POSTGRES\_USER=day24\_user -e POSTGRES\_PASSWORD=day24\_local\_password -p 5437:5432 -d pgvector/pgvector:pg16

```



If the container already exists, do not run this command again.



Create `.env` in the project root:



```text

DATABASE\_URL=postgresql://day24\_user:day24\_local\_password@localhost:5437/day24\_privacy

```



Apply the schema:



```cmd

docker exec -i day24\_postgres psql -U day24\_user -d day24\_privacy < sql\\schema.sql

```



\## CSV ingestion



Place the source CSV at:



```text

data/orders\_export.csv

```



Run:



```cmd

python -c "from app.csv\_loader import load\_orders; print(load\_orders())"

```



The default rejection threshold is 35%.



\## Tests



Run the complete test suite:



```cmd

python -m pytest -q

```



\## Privacy documentation



See \[docs/privacy\_note.md](docs/privacy\_note.md).



\## Important



This project is a local demonstration. Do not commit `.env`, customer CSV files, or generated privacy logs and reports.



