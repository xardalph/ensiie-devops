# Apprentissages

## 5. Définir un SLO et alerter dessus

SLO du guestbook, alertes burn rate multi-fenêtres, alertes de santé, routage Alertmanager vers un webhook.

SLO :
- disponibilité : 99% des requêtes sans 5xx sur 30 jours (hors `/healthz` et `/metrics`) -> budget d'erreur 1%
- latence : 95% des `/lrange` et `/rpush` en moins de 400 ms, suivi sur le dashboard (bucket `le="0.4"`), pas d'alerte

`14.4` = burn rate : à ce rythme on consomme 14.4 fois le budget "normal", soit 2% du budget du mois en 1h (14.4 * 1h / 720h), budget vide en ~2 jours. L'alerte rapide se déclenche donc à 14.4% d'erreurs, la lente (6x) à 6%.

### Problème rencontré et pourquoi il est survenu

- Après le `helm upgrade`, `amtool config routes` ne montrait pas ma route : le Secret était à jour mais le fichier monté dans le pod Alertmanager est mis à jour avec ~1 min de retard (synchro des volumes par le kubelet).
- Juste après le `set guestbook oops`, les recording rules ne renvoient rien : la série `code=~"5.."` n'existait pas encore, le numérateur est vide donc la division aussi (même raison que le `or vector(0)` du dashboard).
- Le HPA monte à 10 pods (max) pendant les erreurs, à cause du coût CPU des panics + logs d'erreur, d'où `KubeHpaMaxedOut`.
- Quand je coupe redis, le taux d'erreur vu par le guestbook monte à 50% au lieu de disparaître : les pods passent `NotReady`, mais les connexions keep-alive déjà ouvertes par k6 continuent d'aller sur les pods (kube-proxy ne coupe pas les connexions existantes). Une nouvelle connexion, elle, n'arrive plus au guestbook : `000` sur le Service, `503` par l'ingress, et ces requêtes ne sont pas comptées dans `http_requests_total`.
- À la fin de k6, l'alerte rapide passe `firing` (23:32:01) puis se "résout" à 23:34:23 alors que redis était déjà revenu : sans trafic, `ratio_rate5m` vaut `NaN`, la condition est fausse. Résolution pour une mauvaise raison. La lente est restée `firing` tant que la fenêtre 30m contenait les erreurs (ratio 33% sans aucune requête pour le diluer).

### Solution appliquée et pourquoi cette solution fonctionne

Ajouts dans `prometheusrule.yaml` :
- `GuestbookErrorBudgetBurnSlow` : 6h et 30m > 6%, `for: 15m`, warning
- `GuestbookDown` : `sum by (namespace) (up{job="guestbook", namespace="guestbook"}) == 0 or absent(up{job="guestbook", namespace="guestbook"})`. `absent()` garde les labels des matchers `=`, le label `namespace` est donc présent dans les 2 cas :
  ```
  absent(up{job="guestbook", namespace="guestbook", pod="nope"})  ->  {job="guestbook", namespace="guestbook", pod="nope"}
  ```
- `GuestbookRedisDown` : `max by (namespace) (guestbook_redis_up{...}) == 0`, warning (alerte sur la cause, pour le diagnostic)
- `runbook_url` vers `https://github.com/xardalph/ensiie-devops/blob/main/day4/exercise-7/guestbook-error-budget-burn.md`

Alertmanager (`alertmanager.yaml`) : route `namespace="guestbook"` vers un webhook, `Watchdog` vers `null`. Receiver = un pod `echo-server` dans le cluster (`echo-server.yaml`) qui log les requêtes reçues.

```
kubectl apply -f exercise-5/echo-server.yaml
kubectl apply -f exercise-5/prometheusrule.yaml
helm upgrade monitoring prometheus-community/kube-prometheus-stack -n monitoring -f exercise-2/monitoring.yaml -f exercise-5/alertmanager.yaml

kubectl exec -n monitoring alertmanager-monitoring-kube-prometheus-alertmanager-0 -c alertmanager -- \
  amtool config routes test --config.file=/etc/alertmanager/config_out/alertmanager.env.yaml namespace=guestbook alertname=GuestbookErrorBudgetBurnFast
guestbook-webhook
```

Test burn rate (k6 lancé à 23:12:06) :

```
kubectl exec -n data deploy/redis -- redis-cli set guestbook oops    # 23:13:40
kubectl exec -n data deploy/redis -- redis-cli del guestbook         # 23:23:07
```

```
23:13:40  set guestbook oops -> /lrange en 500 (WRONGTYPE), 50% d'erreurs (l'UI "static" reste en 200)
23:16:27  GuestbookErrorBudgetBurnSlow  pending
23:21:01  GuestbookErrorBudgetBurnFast  pending
23:22:53  GuestbookErrorBudgetBurnFast  firing    -> reçue par l'echo-server avec runbook_url
23:23:07  del guestbook, 0% d'erreurs à 23:24
23:26:57  GuestbookErrorBudgetBurnFast  résolue   -> "resolved" reçu par l'echo-server
```

L'alerte rapide met ~9 min à passer `firing` alors qu'il y a 50% d'erreurs dès le début : la fenêtre 1h contenait encore les ~380k requêtes OK du test de l'exercice 4, il a fallu attendre que le ratio sur 1h dépasse 14.4%, + le `for: 2m`.

Redis coupé (`kubectl scale -n data deploy/redis --replicas=0` à 23:27:22) :
- `GuestbookRedisDown` pending 23:28:08, firing 23:29:09, reçue par le webhook
- `KubePodNotReady` sur les 10 pods, `GuestbookDown` ne se déclenche pas : Prometheus scrape les pods directement, même `NotReady` (`sum(up{job="guestbook"}) = 10`)
- en temps normal (sans keep-alive), les utilisateurs ont un `503` de l'ingress / connexion refusée, mais le guestbook ne voit pas ces requêtes : pas de 5xx dans ses métriques, donc pas d'alerte burn rate. Il faut une mesure côté ingress ou une sonde externe (blackbox) pour voir ce symptôme.

On alerte sur le symptôme (ce que voit l'utilisateur, le budget d'erreur) parce qu'une cause peut ne rien casser pour l'utilisateur, et beaucoup de causes différentes donnent le même symptôme : l'alerte sur la cause sert au diagnostic, pas à réveiller quelqu'un.

### Ce que j'ai appris

