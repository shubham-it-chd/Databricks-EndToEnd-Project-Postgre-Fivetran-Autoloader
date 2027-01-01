# Databricks End-to-End Project (PostgreSQL, Fivetran & Auto Loader)

End-to-end data engineering project demonstrating ingestion from PostgreSQL into Databricks via Fivetran and Auto Loader using sample relational datasets.

## Repository Structure

- `Databricks ETE Project.dbc` — Exported Databricks notebook archive.
- `parquet_to_postgres.py` — Python helper script to load sample Parquet files into PostgreSQL.
- `all_tables.sql` — Combined SQL schema definitions.
- Sample datasets (`.parquet` and matching `.sql` DDL):
  - `customer_first` / `customers_second`
  - `orders_first` / `orders_second`
  - `products_first` / `products_second`
  - `regions`

## Workflow

1. Create target tables in PostgreSQL using `all_tables.sql` (or the individual `*.sql` files).
2. Run `parquet_to_postgres.py` to seed the PostgreSQL tables with the `*_first.parquet` and `*_second.parquet` incremental batches.
3. Connect Fivetran or Databricks Auto Loader to replicate incoming changes into Delta tables.
4. Import `Databricks ETE Project.dbc` into your Databricks workspace to execute the transformation pipeline.

## License

Licensed under the [MIT License](LICENSE).
