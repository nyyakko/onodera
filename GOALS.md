# Goals

Here lies ~~everything~~ some of the things I want to accomplish with this homelab, in order of whatever I find most interesting.

> [!NOTE]
> Non exhaustive list, things might get added/removed in the future as I gain
> more experience.

## Stage 1

1. [x] Deploying the homelab as a single-node minikube cluster
3. [x] Put every deployed application behind an SSO, using Discord as a federation provider
4. [x] Make every deployed app accessible outside my LAN with a VPN
5. [x] Configure everything with IaC using Terraform
6. [ ] Use GitOps to automatically deploy changes to the cluster

## Stage 2

1. [ ] Back up every stateful app on a schedule
2. [ ] Restore from a backup, rebuilding the whole lab from Git + backups after `minikube delete`
3. [ ] Serve every app over HTTPS with cert-manager
4. [ ] Collect metrics (Prometetheus) and logs (Loki), with Grafana dashboards
5. [ ] Send alerts to Discord
6. [ ] Validate every change with CI (helm lint, kubeconform, terraform validate/plan, etc)
7. [ ] Keep charts and images up to date automatically with Renovate

## Stage 3

1. [ ] Restrict workload traffic with NetworkPolicies
2. [ ] Enforce cluster rules with PaC (e.g. resource limits, no latest tags, etc)
3. [ ] Make it so adding a new app (deployment, ingress, DNS, SSO, secrets) takes a single PR
4. [ ] Use a service mesh for mutual TLS between workloads

## Stage 4

1. [ ] Place everything on real hardware, moving from minikube to k3s or Talos
2. [ ] Run a multi-node cluster and practice node failures and cluster upgrades
3. [ ] Expose non-critical apps to the outside world with a zero-trust setup
