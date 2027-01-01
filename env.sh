ROOT="$(git rev-parse --show-toplevel)"

set -a
if [[ -n "$GITHUB_WORKSPACE" ]]; then
    source <(sops -d .github/runtime-secrets.enc.env)
else
    source <(SOPS_AGE_KEY_FILE="$HOME/.config/sops/age/keys-secondary.txt" command sops -d .github/runtime-secrets.enc.env)
fi
set +a

export TF_CLI_ARGS_init="-backend-config=$ROOT/shared-backend.hcl"
