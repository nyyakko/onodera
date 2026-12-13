terraform {
  backend "s3" {
    key = "onodera/infrastructure/authentik/configuration/oauth/terraform.tfstate"
  }
}
