# Apprentissages

## 2. Déployer la stack Prometheus

Installer kube-prometheus-stack (Prometheus, Alertmanager, Grafana, operator, node-exporter, kube-state-metrics) et explorer les dashboards par défaut.

### Problème rencontré et pourquoi il est survenu

3 targets restent `DOWN` après l'installation :

```
down kube-controller-manager https://192.168.50.194:10257/metrics  connect: connection refused
down kube-etcd               http://192.168.50.194:2381/metrics    connect: connection refused
down kube-scheduler          https://192.168.50.194:10259/metrics  connect: connection refused
```

Sur minikube (kubeadm), ces composants n'écoutent que sur localhost :

```
$ kubectl get pod -n kube-system -l tier=control-plane -o yaml | grep -E "bind-address|listen-metrics-urls"
      - --listen-metrics-urls=http://127.0.0.1:2381
      - --bind-address=127.0.0.1
      - --bind-address=127.0.0.1
```

Prometheus tourne dans un pod et ne peut pas joindre le 127.0.0.1 du noeud. (kube-proxy était `UP` ici, pas besoin de le désactiver.)

### Solution appliquée et pourquoi cette solution fonctionne

Désactivation de ces 3 targets dans `monitoring.yaml` (on pourrait aussi changer les `bind-address` mais c'est le control plane, pas utile pour le TP).
Les `*SelectorNilUsesHelmValues: false` permettent à Prometheus de prendre tous les ServiceMonitor / PrometheusRule du cluster, pas seulement ceux qui ont le label `release: monitoring` (exercices 3 et 5).

```
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install monitoring prometheus-community/kube-prometheus-stack -n monitoring --create-namespace -f exercise-2/monitoring.yaml
helm upgrade monitoring prometheus-community/kube-prometheus-stack -n monitoring -f exercise-2/monitoring.yaml

kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-prometheus 9090:9090
kubectl port-forward -n monitoring svc/monitoring-kube-prometheus-alertmanager 9093:9093
kubectl port-forward -n monitoring svc/monitoring-grafana 3000:80
# user admin
kubectl get secret -n monitoring monitoring-grafana -o jsonpath='{.data.admin-password}' | base64 -d
```

Chart `kube-prometheus-stack-93.3.0`. Toutes les targets sont UP ensuite (apiserver, coredns, kube-proxy x3, kubelet x9, kube-state-metrics, node-exporter x3, grafana, alertmanager, operator, prometheus). 26 dashboards sont provisionnés dans Grafana via des ConfigMap `grafana_dashboard=1`.

CPU / mémoire des pods du guestbook (dashboard `Kubernetes / Compute Resources / Namespace (Pods)`, namespace guestbook), ou en PromQL :

```
sum by (pod) (rate(container_cpu_usage_seconds_total{namespace="guestbook",container!=""}[5m]))
sum by (pod) (container_memory_working_set_bytes{namespace="guestbook",container!=""})
```

Au repos : ~0.0001 CPU et ~3 Mo par pod.

CRDs installées : `alertmanagerconfigs, alertmanagers, podmonitors, probes, prometheusagents, prometheuses, prometheusrules, scrapeconfigs, servicemonitors, thanosrulers`.

### Ce que j'ai appris

