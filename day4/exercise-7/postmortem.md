# Post-mortem : guestbook en erreur 500 sur la lecture des messages (15/11/2026)

## Résumé

Le 15/11 de 23:13:40 à 23:23:07, la clé redis `guestbook` qui contient la liste des messages a été remplacée par une chaîne (`set guestbook oops`). Toutes les lectures (`/lrange/{key}`) ont répondu 500 (`WRONGTYPE Operation against a key holding the wrong kind of value`). L'alerte `GuestbookErrorBudgetBurnFast` s'est déclenchée à 23:22:53. Le service est revenu après suppression de la clé, les messages existants ont été perdus.

## Impact

- durée : 9 min 27 s (23:13:40 -> 23:23:07), taux d'erreur à 0 à 23:24
- 50% des requêtes en erreur : toutes les lectures de messages, la page (fichiers statiques) restait en 200. Les utilisateurs voyaient la page sans aucun message et ne pouvaient pas en écrire.
- 113 679 requêtes en 500 sur 261 882 entre 23:13:30 et 23:24:30 (`increase(http_requests_total[11m])`)
- budget d'erreur : avec un trafic constant de 400 req/s sur 30 jours (~1,04 milliard de requêtes, budget 1% = ~10,4 millions d'erreurs), l'incident a consommé **~1,1% du budget du mois** en moins de 10 min
- données : liste des messages perdue (la clé a été écrasée puis supprimée)

## Timeline

| heure | événement |
|---|---|
| 23:12:06 | début du trafic (test k6, 400 req/s) |
| 23:13:40 | `set guestbook oops` : la clé devient une chaîne, `/lrange` en 500 |
| 23:14:37 | 48% d'erreurs sur le dashboard RED (fenêtre 1m) |
| 23:16:10 | le HPA monte au max (10 pods), `KubeHpaMaxedOut` pending : les erreurs coûtent du CPU (panic + logs) |
| 23:16:27 | `GuestbookErrorBudgetBurnSlow` pending |
| 23:21:01 | `GuestbookErrorBudgetBurnFast` pending (ratio 1h > 14.4%) |
| 23:22:53 | `GuestbookErrorBudgetBurnFast` firing, reçue par le webhook avec le lien du runbook |
| 23:23:07 | mitigation : `redis-cli del guestbook` (logs : `WRONGTYPE`, `redis-cli type guestbook` = string) |
| 23:24:04 | 0% d'erreurs |
| 23:26:57 | `GuestbookErrorBudgetBurnFast` résolue, notification "resolved" reçue |

## Cause racine

N'importe quel client qui a accès à redis peut écrire n'importe quelle clé : rien n'empêche de changer le type de la clé `guestbook`. Le guestbook ne gère pas ce cas : `HandleError` fait un `panic` sur toute erreur redis, transformée en 500 par le middleware.

## Détection

L'alerte est arrivée 9 min 13 s après le début, alors que 50% d'erreurs auraient dû déclencher l'alerte rapide en ~2 min + le `for: 2m`. La fenêtre 1h contenait encore ~380 000 requêtes OK d'un test précédent, qui ont dilué le ratio. Le dashboard RED montrait le problème dès 23:14.

## Ce qui a bien marché

- le dashboard RED montre tout de suite quel handler est en erreur
- le log JSON contient le message d'erreur redis (`error: WRONGTYPE...`), le diagnostic est immédiat
- l'alerte est arrivée au bon receiver avec son `runbook_url`, et la résolution aussi
- les pages statiques n'ont pas été impactées

## Ce qui a moins bien marché

- détection lente (voir plus haut)
- pas de sauvegarde de redis, la mitigation a supprimé les messages
- le HPA a scalé à 10 pods pour rien : plus de pods ne corrige pas une erreur de données

## Actions correctives

| action | responsable | priorité |
|---|---|---|
| ACL redis : un utilisateur dédié au guestbook, limité aux commandes `LRANGE`/`RPUSH`/`PING` sur la clé `guestbook` | ops | haute |
| NetworkPolicy sur le namespace `data` : seul le namespace `guestbook` peut joindre redis | ops | haute |
| activer la persistance redis (AOF) + sauvegarde régulière, et un PV qui suit le noeud (le PV hostPath actuel perd les données si redis change de noeud, vu à l'exercice 1) | ops | moyenne |
| gérer les erreurs redis dans les handlers (retourner 500/503 avec un message, sans `panic`) | dev guestbook | moyenne |
| ajouter une alerte sur l'erreur `WRONGTYPE` (compteur dédié ou LogQL) pour pointer directement la cause | dev guestbook | basse |
