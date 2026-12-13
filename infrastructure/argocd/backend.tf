terraform {
  backend "s3" {
    key = "onodera/infrastructure/argocd/terraform.tfstate"
  }
}
