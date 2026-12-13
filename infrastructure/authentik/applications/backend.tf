terraform {
  backend "s3" {
    key = "onodera/infrastructure/authentik/applications/terraform.tfstate"
  }
}
