# COST.md: monthly cost of this deployment on AKS

**Scope.** The same stack that runs on minikube: `churn-api` (2 to 6 pods, HPA), Argo CD, Envoy Gateway, Prometheus + Grafana.
**Prices checked:** 12 Dec 2026, pay-as-you-go list prices, Linux, East US, 730 hours per month. These are estimates; confirm with the Azure Pricing Calculator before spending money.

## Sizing assumption
- `churn-api` asks for 100m CPU / 128Mi per pod and is limited to 500m / 512Mi, so even 6 pods fit on one small node.
- The monitoring stack and Argo CD are the heavier part (Prometheus alone requests about 400Mi).
- Choice: **2 nodes of Standard_D2s_v5** (2 vCPU, 8 GB each). Two nodes keep the service up when one node is drained or fails. At peak load the cluster autoscaler can add a third node.

## Monthly estimate

| Item | Unit price | Quantity | Monthly |
|---|---|---|---|
| Worker nodes: Standard_D2s_v5 | $0.096 / hour ($70.08 / month) | 2 nodes | **$140.16** |
| Extra node at peak (autoscaler) | $70.08 / month if kept all month | +1 node | up to **$70.08** |
| Control plane, Free tier | $0 | 1 cluster | **$0** |
| Control plane, Standard tier (uptime SLA) | $0.10 / cluster / hour | 730 h | **$73.00** |

**Baseline with Free tier: about $140 per month.**
**Baseline with Standard tier (SLA): about $213 per month** ($140.16 + $73.00).
**Worst case** (3 nodes all month + Standard tier): about $283 per month ($210.24 + $73.00).

## Not included in the total (price them in the Azure Pricing Calculator)
Load balancer and public IP, OS and persistent disks (Prometheus keeps 2 days of data), container registry (we use GHCR for free), outbound traffic, and Log Analytics if Container Insights is turned on.

## Free tier or Standard tier?
- **Free tier**: no SLA on the API server. Fine for a course project or a test cluster.
- **Standard tier**: financially backed uptime SLA. Worth it for production, because the API server is what the HPA and Argo CD talk to.
- Trade-off: about $73 per month more for a guarantee that matters only when the control plane fails.

## Ways to reduce the cost
1. Use the Free tier for dev and test clusters.
2. Reserved instances: Microsoft advertises up to 72% off pay-as-you-go for Linux VMs with a 3-year commitment.
3. Spot VMs for a non-critical node pool (deep discounts, but a VM can be taken away at any time, so not for the only replicas).
4. Right-size: the HPA already scales pods; the cluster autoscaler should remove the third node when load drops.
5. Shut down the dev cluster at night.

## Compared with minikube
Minikube on a laptop costs $0 in cloud fees, but it has no SLA, one node, and no real load balancer (we needed `minikube tunnel`). AKS adds multiple nodes, a real load balancer, and a managed control plane. That is what the extra money buys.

## Sources
- Azure VM Standard_D2s_v5 price, $0.096 per hour (azurespeed.com, calculator.holori.com).
- AKS Standard tier $0.10 per cluster per hour (Microsoft announcement, Azure Tech Community blog); Free tier has no cluster management fee (Azure AKS pricing page).
- Up to 72% savings with 3-year reserved Linux VMs (Azure reservations page).
