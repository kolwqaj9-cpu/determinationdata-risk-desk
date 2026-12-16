# Statutory Data Desk — row schema and field dictionary (v0.2.4)

One row per cell reconciliation. Columns shared by all eight volumes:

| field | type | description |
|---|---|---|
| `sku_code` | string | Publication code: SD-01, SD-02, SD-03, SD-04, SD-05, SD-06, SD-07 or SD-08 |
| `volume` | string | Plain-English name of the reconciliation published under that code |
| `primary_axis_a` | string | Public business name of the first filing class in the volume's primary cell |
| `primary_axis_b` | string | Public business name of the second filing class in that cell |
| `axis_a_records` | integer | Distinct statutory filing entities on axis A |
| `axis_b_records` | integer | Distinct statutory filing entities on axis B |
| `exact_intersection` | integer | Entities present on both axes of the primary cell |
| `verified_union` | integer | Distinct entities across all cells of the volume |
| `overlap_of_smaller_pool_pct` | float | exact_intersection divided by the smaller axis, in percent |
| `tier1_entities` | integer | Distinct entities across all core cells of the volume whose cross-source identity is verified to tier 1 |
| `publication_url` | string | Canonical page for the volume |
| `short_url` | string | Short link that redirects to the canonical page |
| `cell` | string | Long-tail catalogue cell number |
| `axis_a` | string | Axis A label as published (sd_cells.csv, sd_matrix60.csv) |
| `axis_b` | string | Axis B label as published |
| `intersection` | integer | Exact intersection for the row (sd_cells.csv, sd_matrix60.csv) |
| `union` | integer | Union for the row |
| `overlap_pct` | float | Intersection divided by the smaller axis, in percent |
| `kind` | string | core when the cell belongs to the volume's core reconciliation bundle (contributing to tier1_entities), addon for supplemental cross-checks |
| `identifier_masked` | string | Filing identifier masked to the last four digits |
| `entity_name` | string | Entity name as filed with the statutory source |
| `records_file` | string | Underlying filing family the row was drawn from |

Source: https://determinationdata.com/statutory-desk/ · JSON-LD: https://determinationdata.com/statutory-desk/catalog.jsonld
Ordering statement: Asynchronous Written Desk Only.
