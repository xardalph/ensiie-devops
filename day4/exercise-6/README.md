# Apprentissages

## 6. Provoquer des pannes avec Chaos Mesh

Vérifier par l'expérience que le guestbook survit à la perte d'un pod, puis observer l'effet d'une latence réseau sur redis.

Hypothèse : *si un pod du guestbook est tué, le taux d'erreur reste sous 1% et aucune alerte ne se déclenche.*

### Problème rencontré et pourquoi il est survenu

- Le chart suppose Docker, les noeuds minikube tournent avec containerd (`kubectl get nodes -o wide`) : `chaosDaemon.runtime` et `socketPath` à changer.
- Les erreurs du pod-kill ne se voient **pas** sur le dashboard RED : k6 a eu 5 échecs (`connect: connection refused` sur l'IP du Service, juste au moment des kills de 22:44 et 22:52 UTC), le guestbook n'a jamais reçu ces requêtes, donc 0% d'erreurs dans `http_requests_total`. On voit juste des petits creux du rate (375 et 353 req/s au lieu de 400).
- NetworkChaos : la latence affichée n'est pas 500 ms (voir plus bas).

### Solution appliquée et pourquoi cette solution fonctionne

```
helm repo add chaos-mesh https://charts.chaos-mesh.org
helm install chaos-mesh chaos-mesh/chaos-mesh -n chaos-mesh --create-namespace --version 2.8.8 -f exercise-6/chaos-mesh.yaml

kubectl apply -f exercise-6/pod-kill.yaml           # test unitaire, un pod tué
kubectl apply -f deploy/k6/k6-job.yaml              # 23:42:48
kubectl apply -f exercise-6/schedule-pod-kill.yaml  # 23:43:48, cron */2
...
kubectl delete -f exercise-6/schedule-pod-kill.yaml
```

Blast radius : `mode: one`, seulement le namespace `guestbook` et le label `app.kubernetes.io/name: guestbook`.

Pods tués (événements `Killing`) : 23:44, 23:46, 23:48, 23:50, 23:52, 23:54. Résultat k6 :

```
http_req_failed....: 0.00%  5 out of 384598
✓ 'rate<0.01' rate=0.00%
✓ 'p(95)<500' p(95)=924.05µs
```

Hypothèse vérifiée : 0.0013% d'erreurs, aucune alerte guestbook (le seul changement dans `ALERTS` pendant le test est la fin de l'alerte lente de l'exercice 5). Les quelques erreurs viennent du délai entre la mort du pod et sa sortie des endpoints du Service. Pas besoin de corriger ici (3+ replicas répartis, readiness probe), on pourrait ajouter un `preStop` avec un `sleep` pour laisser le temps aux endpoints de se mettre à jour.

#### NetworkChaos : 500 ms sur redis

`network-delay-redis.yaml` : `delay` de 500 ms sur le pod redis (`direction: to`, les paquets envoyés par redis donc ses réponses), 4 min, appliqué à 00:02:06 pendant un nouveau test k6.
Côté redis et pas côté guestbook : le guestbook parle à l'IP du Service, un filtre sur l'IP du pod redis ne matcherait jamais.

Mesures à 00:04 (fenêtre 1m) :

| | valeur |
|---|---|
| durée moyenne réelle `/lrange` (`_sum / _count`) | **0.5003 s** |
| p50 / p95 / p99 `/lrange` (histogramme) | 0.625 / 0.7375 / 0.7475 s |
| p50 global (`/lrange` + UI) | oscille entre 0.005 et 0.5 s |
| requêtes `/lrange` sous 400 ms (SLO latence) | 0% |
| erreurs | 0% |

La latence affichée ne correspond pas aux 500 ms :
- toutes les requêtes `/lrange` tombent dans le bucket `0.5 < le <= 0.75`, `histogram_quantile` interpole linéairement dedans : p50 = milieu du bucket = 0.625, p95 = 0.7375... la précision d'un percentile est limitée par les buckets. La moyenne, elle, donne la vraie valeur ici.
- les requêtes UI (static) ne passent pas par redis et font exactement 50% du trafic : le p50 global tombe pile sur la frontière et saute entre les deux populations.
- seules les réponses de redis sont retardées (pas la requête), donc 500 ms et pas 1 s par commande.

Le SLO de latence est complètement violé (0% sous 400 ms) mais aucune alerte ne se déclenche : il n'y a pas d'erreur, et il n'y a pas d'alerte sur la latence. `/healthz` fait aussi 500 ms mais reste sous le timeout de la readiness probe (1s), les pods restent Ready.

### Ce que j'ai appris

