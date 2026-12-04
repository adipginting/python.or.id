# PostgreSQL sample database

Use this example to explore the Python Indonesia catalog with fictional data.
You need PostgreSQL, the `createdb` and `psql` commands, and a database role
that can create the example database. Run these commands from the repository root.

## Create and seed the example

```sh
createdb pythonid_sql_demo
psql -X -v ON_ERROR_STOP=1 -d pythonid_sql_demo -f k8s/database/Python-ID-schema.sql
psql -X -v ON_ERROR_STOP=1 -d pythonid_sql_demo -f k8s/database/Python-ID-seed.sql
```

Apply the [schema](Python-ID-schema.sql) once to an empty database. You can
rerun the [sample seed](Python-ID-seed.sql). It preserves existing rows with
matching keys and finishes by listing scheduled events. On a fresh database,
the result includes **Kopdar Python Contoh**.

These scripts run manually. Argo CD watches `k8s/manifests/`.
For the Django application, use the migrations and `seed_demo` command
documented in the [project README](../../README.md).
