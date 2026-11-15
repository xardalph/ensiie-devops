# Apprentissages

## 4. Construire un dashboard RED

Dashboard Grafana Rate / Errors / Duration du guestbook, observé pendant le test de charge k6.

### Problème rencontré et pourquoi il est survenu

- Pendant le test, p50 / p95 / p99 restent fixes à 2.5 ms / 4.75 ms / 4.95 ms alors que la moyenne est à 0.14 ms : toutes les requêtes tombent dans le premier bucket (`le="0.005"`), `histogram_quantile()` interpole linéairement dans ce bucket, ce qui donne juste 50%, 95% et 99% de 5 ms. Avec mes buckets (pensés pour le SLO à 400 ms) le dashboard ne peut pas montrer une latence plus fine que 5 ms.
- Le HPA passe de 3 à 5 pods à 22:56, mais les 2 nouveaux pods ne reçoivent **aucune** requête (à 23:05 : 112, 112 et 176 req/s sur les 3 anciens pods, rien sur les nouveaux, CPU ~0.0001). k6 garde ses connexions HTTP en keep-alive, et kube-proxy répartit par connexion, pas par requête : les connexions ouvertes avant le scale-up restent sur les 3 premiers pods.

### Solution appliquée et pourquoi cette solution fonctionne

Le dashboard est versionné en JSON (`guestbook-dashboard.json`) et chargé par le sidecar Grafana via une ConfigMap avec le label `grafana_dashboard=1` (`dashboard-configmap.yaml`) :

```
kubectl apply -f exercise-4/dashboard-configmap.yaml
kubectl create configmap k6-script -n guestbook --from-file=deploy/k6/load-test.js
kubectl apply -f deploy/k6/k6-job.yaml
```

Requêtes des panels (scrape 15s, donc fenêtre de 1m ; `/healthz` et `/metrics` exclus car ce ne sont pas des utilisateurs) :

```
# Rate
sum by (handler) (rate(http_requests_total{namespace="guestbook", handler!~"/healthz|/metrics"}[1m]))

# Errors (%) : "or vector(0)" sinon pas de série 5xx = "No data" au lieu de 0
100 * (sum(rate(http_requests_total{namespace="guestbook", handler!~"/healthz|/metrics", code=~"5.."}[1m])) or vector(0))
  / sum(rate(http_requests_total{namespace="guestbook", handler!~"/healthz|/metrics"}[1m]))

# Duration (0.5, 0.95, 0.99)
histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{namespace="guestbook", handler!~"/healthz|/metrics"}[1m])))
# moyenne, pour comparer
sum(rate(http_request_duration_seconds_sum{...}[1m])) / sum(rate(http_request_duration_seconds_count{...}[1m]))

# Pods / CPU
kube_horizontalpodautoscaler_status_current_replicas{namespace="guestbook"}
sum(rate(container_cpu_usage_seconds_total{namespace="guestbook", pod=~"guestbook-.*", container!=""}[1m]))
```

Capture du dashboard pendant le test (22:53 → 23:11) :

![dashboard pendant le test k6](dashboard-k6.png)

Relevés pendant le test :

| heure | req/s | 5xx | p95 | moyenne | replicas | CPU max d'un pod / request |
|---|---|---|---|---|---|---|
| 22:53 | 30 | 0% | 4.75 ms | 0.16 ms | 3 | 0% |
| 22:55 | 400 | 0% | 4.75 ms | 0.14 ms | 3 | 91% |
| 22:56 | 400 | 0% | 4.75 ms | 0.14 ms | 5 | 94% |
| 23:05 | 400 | 0% | 4.75 ms | 0.14 ms | 5 | 96% |
| 23:10 | 165 | 0% | 4.75 ms | 0.15 ms | 5 | 80% |

Résultat k6 : 384598 requêtes, 0 erreur, p95 = 0.76 ms côté client, tous les thresholds OK.

Analyse : la première ressource à saturer est le CPU des pods guestbook par rapport à leur request (50m) : ~45m par pod une minute après la montée à 400 req/s, ce qui déclenche le HPA (cible 50%) à 22:56. Les noeuds restent sous 10% de CPU, redis à 0.014 core, la mémoire des pods ~10 Mo : rien ne sature réellement et la latence ne bouge pas. Le scale-up ne sert à rien ici car les nouveaux pods ne reçoivent pas de trafic (keep-alive).

### Ce que j'ai appris

