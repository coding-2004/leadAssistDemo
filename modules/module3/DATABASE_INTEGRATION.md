# Database integration status

**PostgreSQL integration is pending team agreement.** This handover does not
connect to, migrate, alter, or create a PostgreSQL database.

The development fallback loads sample leads from
`leadassist_module3_dummy_dataset.csv` at application runtime. The file is
synthetic demo data; it is not a production source of customer records. The
API explicitly labels the source as `synthetic_demo` and provides a notice with
sample leads and metrics.

Before implementing a shared PostgreSQL integration, agree with the team on:

1. The authoritative database/schema and ownership of lead and client records.
2. The canonical field names, units, score ranges, and how Module 3 receives
   current input factors.
3. Whether Module 3 reads data directly or receives leads over an agreed
   service/API contract.
4. The persistence and audit requirements for model version, AI output,
   recommendations, and separate manager decisions.
5. Authentication, authorization, connection-secret storage, migrations, and
   deployment environment.

After agreement, implement a repository/service boundary that preserves the
CSV demo fallback for local development. Use parameterized database access,
least-privilege credentials, explicit migrations, and safe connection
handling. Never use the demo data or synthetic metrics as production business
records or real-world model validation.
