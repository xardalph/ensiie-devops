# Runbook : GuestbookErrorBudgetBurnFast / Slow (et GuestbookDown, GuestbookRedisDown)

## Ce que dit l'alerte

SLO du guestbook : 99% des requêtes sans 5xx sur 30 jours (budget d'erreur 1%). `/healthz` et `/metrics` ne comptent pas.

| Alerte | Condition | Sévérité | Ce que ça veut dire |
|---|---|---|---|
| `GuestbookErrorBudgetBurnFast` | > 14.4% d'erreurs sur 1h **et** 5m, pendant 2m | critical | 2% du budget du mois part en 1h, le budget est vide en ~2 jours |
| `GuestbookErrorBudgetBurnSlow` | > 6% d'erreurs sur 6h **et** 30m, pendant 15m | warning | 5% du budget part en 6h |
| `GuestbookDown` | aucune target guestbook `up`, ou plus aucune target | critical | plus d'instance qui répond |
| `GuestbookRedisDown` | `guestbook_redis_up` = 0 sur tous les pods | warning | cause probable : redis injoignable |

Impact utilisateur : une partie des visiteurs reçoit une erreur 500 (liste des messages vide, impossible d'écrire un message).

## Premiers diagnostics

1. Dashboard Grafana **Guestbook** (RED) : quel handler est en erreur (`/lrange/{key}`, `/rpush/{key}/{value}`, tous ?), depuis quand, est-ce que la latence a bougé aussi.
2. Taux d'erreur par handler et par code :
   ```
   sum by (handler, code) (rate(http_requests_total{namespace="guestbook", code=~"5.."}[5m]))
   guestbook:sli_errors:ratio_rate5m
   ```
3. État de redis vu par le guestbook : `guestbook_redis_up` (mis à jour par `/healthz` toutes les 5s)
4. Pods et événements :
   ```
   kubectl get pods -n guestbook -o wide
   kubectl get pods -n data -o wide
   kubectl get events -n guestbook --sort-by=.lastTimestamp | tail
   kubectl get events -n data --sort-by=.lastTimestamp | tail
   ```
5. Logs d'erreur du guestbook (le champ `error` donne le message redis) :
   ```
   kubectl logs -n guestbook -l app.kubernetes.io/name=guestbook --tail=200 | grep '"level":"ERROR"'
   ```
6. Redis lui-même :
   ```
   kubectl exec -n data deploy/redis -- redis-cli ping
   kubectl exec -n data deploy/redis -- redis-cli type guestbook     # doit être "list"
   ```
7. Dernier déploiement : `helm history guestbook -n guestbook` (le champ `version` des logs indique la version qui produit les erreurs)

## Mitigation

| Cause trouvée | Action |
|---|---|
| `WRONGTYPE` dans les logs, `type guestbook` != `list` | la clé a été écrasée : `redis-cli del guestbook` (perte des messages) ou la restaurer depuis une sauvegarde |
| redis à 0 replica / pod en erreur | `kubectl scale -n data deploy/redis --replicas=1`, regarder `kubectl describe pod` (PVC, noeud, image) |
| erreurs depuis un `helm upgrade` | `helm rollback guestbook <revision> -n guestbook` |
| pods guestbook en CrashLoop / OOMKilled | `kubectl describe pod`, augmenter `resources.limits.memory` dans `values.yaml` |
| saturation CPU (latence qui monte avec les erreurs) | vérifier le HPA (`kubectl get hpa -n guestbook`), augmenter `maxReplicas` |

Après mitigation : vérifier sur le dashboard que le taux d'erreur retombe à 0. L'alerte rapide se résout quelques minutes après (fenêtre 5m), la lente plus tard.

Si l'incident a consommé une partie notable du budget : post-mortem (voir `postmortem.md`).
