ROOT="$(jj root)"

set -a
source <(sops -d "$ROOT/.github/garage-secrets.enc.env")
set +a

export TF_CLI_ARGS_init="-backend-config=$ROOT/shared-backend.hcl"
