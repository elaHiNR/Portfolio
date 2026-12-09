# Terraform Variables for Databricks Platform Foundation
# Author: Dr. Helia Niroomand Rad <helia.n.rad@gmail.com>

variable "environment" {
  description = "Deployment environment (dev, test, prod)"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "test", "prod"], var.environment)
    error_message = "Environment must be one of: dev, test, prod."
  }
}

variable "domain_name" {
  description = "Business domain name for the Unity Catalog data product"
  type        = string
  default     = "credit_esg"
}

variable "storage_root_base" {
  description = "Base ADLS Gen2 container URI for managed Unity Catalog storage"
  type        = string
  default     = "abfss://unity-catalog@stplatformdatalake.dfs.core.windows.net"
}

variable "owner_email" {
  description = "Technical platform owner contact"
  type        = string
  default     = "helia.n.rad@gmail.com"
}
