# Apprentissages

## deployement et services

configuration d'un premier service pour faire du HA sur k8s

### Problème rencontré et pourquoi il est survenu

### Solution appliquée et pourquoi cette solution fonctionne

Afin d'éviter de configurer un loadbalancer, j'ai utilisé un port forward pour accéder à mon service

```
kubectl apply -f deployment.yaml
kubectl port-forward svc/guestbook-service 9090:9090
```

on peux ensuite tester de supprimer un pod manuellement, et voir qu'il est recrée instantanément : 
```
kubectl get pods ; echo "" ; kubectl delete pod $(kubectl get pods | tail -n1 | cut -d' ' -f1) ; echo "" ; kubectl get pods
```

### Ce que j'ai appris

