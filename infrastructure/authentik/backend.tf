terraform {
  backend "s3" {
    key = "onodera/infrastructure/authentik/terraform.tfstate"
  }
}
