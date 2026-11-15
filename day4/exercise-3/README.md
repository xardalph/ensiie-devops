# Apprentissages

## 3. Instrumenter le guestbook

Ajouter la latence (histogramme) au guestbook et le faire scraper par Prometheus avec un ServiceMonitor.

### Problème rencontré et pourquoi il est survenu

Rien de bloquant. Go n'est pas installé sur le poste : le build passe par le stage `golang` du Dockerfile, les dépendances (`client_golang`) étaient déjà dans `go.mod`.

### Solution appliquée et pourquoi cette solution fonctionne

Lecture de `metrics.go` : `http_requests_total` est un `CounterVec` (handler, method, code) incrémenté dans le `defer` du middleware. Le `recover()` est là parce que les handlers font `panic` quand redis répond en erreur (`HandleError`) : sans lui la requête ne serait ni comptée ni loggée en 500.

Modification de `guestbook/metrics.go` : un `HistogramVec` `http_request_duration_seconds` (labels `handler`, `method`) observé dans le même `defer`, avec le `handler` déjà calculé (template de route, pas l'URL, pour la cardinalité).

```go
Buckets: []float64{0.005, 0.01, 0.025, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1, 2.5, 5},
...
httpRequestDuration.WithLabelValues(handler, req.Method).Observe(duration.Seconds())
```

`0.4` est une borne exacte pour pouvoir calculer le SLO de latence (`le="0.4"`) sans interpolation, et il y a plus de buckets autour.

`deploy/guestbook/values.yaml` : `image.tag: v1.1.0`.

```
docker build -t guestbook:v1.1.0 guestbook/
minikube -p observability image load guestbook:v1.1.0
helm upgrade guestbook deploy/guestbook -n guestbook
kubectl apply -f exercise-3/servicemonitor.yaml
```

Le ServiceMonitor sélectionne le Service par ses labels et le port par son nom (`http`). Il est pris par Prometheus grâce à `serviceMonitorSelectorNilUsesHelmValues: false` (ex 2). Le label `job` vaut le nom du Service : `guestbook`, ce qu'attendent les recording rules de l'exercice 5.

```
up guestbook guestbook guestbook-79697f6bd4-rmcrv http://10.244.0.14:3000/metrics
up guestbook guestbook guestbook-79697f6bd4-lq26z http://10.244.1.17:3000/metrics
up guestbook guestbook guestbook-79697f6bd4-twqzg http://10.244.2.14:3000/metrics

$ curl localhost:3001/metrics | grep duration_seconds_bucket
http_request_duration_seconds_bucket{handler="/healthz",method="GET",le="0.005"} 16
...
http_request_duration_seconds_bucket{handler="/healthz",method="GET",le="0.4"} 16
```

- counter : ne fait que monter (remis à 0 au redémarrage), on l'utilise avec `rate()`
- gauge : valeur qui monte et descend (`guestbook_redis_up`, mémoire...)
- histogramme : compte les observations par bucket cumulatif (`_bucket{le=...}`, `_sum`, `_count`), permet de calculer des percentiles côté Prometheus avec `histogram_quantile()`

### Ce que j'ai appris

