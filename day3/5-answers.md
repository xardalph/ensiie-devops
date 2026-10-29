# Apprentissages

## configuration de redis

mise en place d'un serveur redis dans k8s

### Problème rencontré et pourquoi il est survenu

les pods ne peuvent pas accéder à un pod d'un autre namespace via le nom court du pod

### Solution appliquée et pourquoi cette solution fonctionne

Il faut utiliser le domaine complet svc.cluster.local qui semble être un nom de domaine particulier de kube permettant de retrouver tous les les pods et services existant sur un cluster. Dans un premier temps je n'ai pas mis de rbac entre les différents namespaces.


```
# deploy redis in the data namespace, namespace name is hard set in the configs files
kubectl apply -f redis-pvc.yaml -f redis-deployment.yaml -f redis-service.yaml
kubectl get all -n data

kubectl exec -n data -it deploy/redis -- redis-cli ping


# upgrade the helm chart the configmap to find redis address
helm upgrade helm-guestbook ./guestbook -n guestbook
kubectl get configmap helm-guestbook -n guestbook -o yaml
```


```
# the app see redis, let's test the app
kubectl port-forward -n guestbook service/helm-guestbook 9090:3000 &
curl localhost:9090/env
curl localhost:9090/healthz

kubectl delete pod -n data -l app=redis
```

### Ce que j'ai appris

stockage dans kube, utilisations des namespaces pour séparer les différentes briques d'une application.
