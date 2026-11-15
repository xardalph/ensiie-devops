# Apprentissages

## 7. Écrire un runbook et un post-mortem

Runbook pour les alertes du guestbook (cible des `runbook_url` de l'exercice 5) et post-mortem de l'incident redis de l'exercice 5.

### Problème rencontré et pourquoi il est survenu

### Solution appliquée et pourquoi cette solution fonctionne

- `guestbook-error-budget-burn.md` : signification des 4 alertes, diagnostics (dashboard, PromQL, kubectl, logs, redis-cli), actions de mitigation par cause
- `postmortem.md` : incident `set guestbook oops` du 15/11, construit à partir des relevés de l'exercice 5 (timeline des alertes, `increase(http_requests_total[11m])` pour le nombre d'erreurs)

### Ce que j'ai appris

