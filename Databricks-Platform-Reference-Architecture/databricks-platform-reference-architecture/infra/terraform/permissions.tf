# Role-Based Access Control (RBAC) for Medallion Data Products
# Author: Dr. Helia Niroomand Rad <helia.n.rad@gmail.com>

resource "databricks_grants" "catalog_grants" {
  catalog = databricks_catalog.domain_catalog.name

  grant {
    principal  = "grp_data_platform_admins"
    privileges = ["ALL_PRIVILEGES"]
  }

  grant {
    principal  = "grp_${var.domain_name}_producers"
    privileges = ["USE_CATALOG", "CREATE_SCHEMA"]
  }

  grant {
    principal  = "grp_${var.domain_name}_consumers"
    privileges = ["USE_CATALOG"]
  }
}

resource "databricks_grants" "silver_grants" {
  schema = databricks_schema.silver.id

  grant {
    principal  = "grp_${var.domain_name}_producers"
    privileges = ["USE_SCHEMA", "SELECT", "MODIFY", "CREATE_TABLE"]
  }
}

resource "databricks_grants" "gold_grants" {
  schema = databricks_schema.gold.id

  grant {
    principal  = "grp_${var.domain_name}_producers"
    privileges = ["USE_SCHEMA", "SELECT", "MODIFY", "CREATE_TABLE"]
  }

  grant {
    principal  = "grp_${var.domain_name}_consumers"
    privileges = ["USE_SCHEMA", "SELECT"]
  }
}
