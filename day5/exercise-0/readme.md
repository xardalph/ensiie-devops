
# Apprentissages

## 0.

configuration de l'environnement de test

### Problème rencontré et pourquoi il est survenu

### Solution appliquée et pourquoi cette solution fonctionne

```
minikube --driver=kvm2 start -p security --cni=kindnet --cpus 4 --memory 6144
minikube -p security addons enable metrics-server
minikube -p security addons enable ingress
docker build -t guestbook:v1.0.0 guestbook/
minikube -p security image load guestbook:v1.0.0
kubectl apply -f deploy/namespaces.yaml
kubectl apply -n data -f deploy/redis/
helm install guestbook deploy/guestbook -n guestbook
minikube -p security ip
curl  -H "Host: guestbook.local" http://192.168.61.31/
```

### Ce que j'ai appris

