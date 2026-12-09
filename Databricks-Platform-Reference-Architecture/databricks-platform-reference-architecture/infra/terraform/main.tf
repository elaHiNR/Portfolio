# Terraform Reference Configuration for Azure Databricks Unity Catalog & Governance
# Author: Dr. Helia Niroomand Rad <helia.n.rad@gmail.com>

terraform {
  required_version = ">= 1.6.0"

  required_providers {
    databricks = {
      source  = "databricks/databricks"
      version = "~> 1.40.0"
    }
  }
}

locals {
  catalog_name = "${var.environment}_${var.domain_name}_dp"
  common_tags = {
    environment = var.environment
    domain      = var.domain_name
    managed_by  = "terraform"
    owner       = var.owner_email
  }
}

resource "databricks_catalog" "domain_catalog" {
  name          = local.catalog_name
  comment       = "Managed Unity Catalog for ${var.domain_name} data products (${var.environment})"
  storage_root  = "${var.storage_root_base}/${local.catalog_name}"
  force_destroy = var.environment == "dev" ? true : false
  properties    = local.common_tags
}

resource "databricks_schema" "bronze" {
  catalog_name = databricks_catalog.domain_catalog.id
  name         = "bronze"
  comment      = "Raw ingested source tables with audit metadata"
  properties   = merge(local.common_tags, { layer = "bronze" })
}

resource "databricks_schema" "silver" {
  catalog_name = databricks_catalog.domain_catalog.id
  name         = "silver"
  comment      = "Cleansed, standardized, and quality-checked domain entities"
  properties   = merge(local.common_tags, { layer = "silver" })
}

resource "databricks_schema" "gold" {
  catalog_name = databricks_catalog.domain_catalog.id
  name         = "gold"
  comment      = "Curated semantic data products exposed to BI, Apps, and AI/ML"
  properties   = merge(local.common_tags, { layer = "gold" })
}

resource "databricks_cluster_policy" "standard_data_engineering" {
  name = "${var.environment}-${var.domain_name}-de-policy"

  definition = jsonencode({
    "spark_version" : {
      "type" : "unlimited",
      "defaultValue" : "auto:latest-lts"
    },
    "autotermination_minutes" : {
      "type" : "range",
      "minValue" : 10,
      "maxValue" : 60,
      "defaultValue" : 30
    },
    "custom_tags.domain" : {
      "type" : "fixed",
      "value" : var.domain_name
    },
    "custom_tags.environment" : {
      "type" : "fixed",
      "value" : var.environment
    }
  })
}
