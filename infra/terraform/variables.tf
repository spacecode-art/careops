variable "region" {
  type    = string
  default = "eu-west-1"
}

variable "aws_profile" {
  type    = string
  default = "careops"
}

variable "vpc_cidr" {
  type    = string
  default = "10.20.0.0/16"
}

variable "instance_type" {
  type    = string
  default = "t3.small"
}

variable "admin_cidr" {
  description = "Single public IP allowed to SSH in, as x.x.x.x/32"
  type        = string

  validation {
    condition     = can(regex("^\\d{1,3}(\\.\\d{1,3}){3}/32$", var.admin_cidr))
    error_message = "admin_cidr must be a single IPv4 address ending in /32."
  }
}

variable "ssh_public_key" {
  description = "Contents of the public key file (never the private key)"
  type        = string
}

variable "github_repo" {
  description = "Repository allowed to deploy, as it appears in the OIDC subject claim: owner@owner_id/name@repo_id"
  type        = string

  validation {
    condition     = can(regex("^[A-Za-z0-9-]+@[0-9]+/[A-Za-z0-9._-]+@[0-9]+$", var.github_repo))
    error_message = "github_repo must look like owner@123/name@456 (use the gh api command in the README)."
  }
}
