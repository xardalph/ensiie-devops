# Apprentissages

## 0. Préparer l'environnement

Cluster minikube multi-noeuds, build du guestbook v1.0.0 qui expose ses métriques, déploiement de redis et du chart.

### Problème rencontré et pourquoi il est survenu

J'ai ajouté dans le cluster 3 noeuds en tout après le déploiement, donc les pods sont restés sur le premier noeud (le scheduler ne déplace pas des pods déjà lancés). Ça sera corrigé à l'exercice 1.

### Solution appliquée et pourquoi cette solution fonctionne

```
minikube start -p observability --nodes 2 --cpus 3 --memory 4096
minikube -p observability addons enable metrics-server
minikube -p observability addons enable ingress

docker build -t guestbook:v1.0.0 guestbook/
minikube -p observability image load guestbook:v1.0.0

kubectl apply -f deploy/namespaces.yaml
kubectl apply -n data -f deploy/redis/
helm install guestbook deploy/guestbook -n guestbook
```

```
$ kubectl get nodes
NAME                STATUS   ROLES           AGE     VERSION
observability       Ready    control-plane   3d7h    v1.37.0
observability-m02   Ready    <none>          6m50s   v1.37.0
observability-m03   Ready    <none>          6m33s   v1.37.0

```

Contenu de `metrics.go` :
- `http_requests_total` (counter) avec les labels `handler` (template de la route, `static` sinon), `method`, `code`
- `guestbook_redis_up` (gauge), mise à jour uniquement par `/healthz`
- un log JSON par requête : `version`, `method`, `handler`, `path`, `code`, `duration_ms`, `error`, `trace_id`

### Ce que j'ai appris

Minikube peux faire du multinoeud sur une seule machine via des vm kvm

