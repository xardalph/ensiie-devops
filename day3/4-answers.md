# Apprentissages

## mise en place de helm chart

helm permet de créer un dossier template avec un nginx d'exemple. J'ai modifié les valeurs des variables, sans modifier les templates, pour héberger mes pods et mon services

### Problème rencontré et pourquoi il est survenu

helm ne peux pas re installer un chart, il faut "upgrade" à la place, le message d'erreur n'est pas très clair

ils y à beaucoup de variables disponibles, bien quelles soit documenté c'est long à comprendre. la commande `helm template mon-guestbook ./` permet de voir ou chaque variable est utilisé plus facilement

### Solution appliquée et pourquoi cette solution fonctionne

```
helm create guestbook
cd guestbook
vim ./values.yaml
helm install helm-guestbook ./ -n guestbook
kubectl get pods
# let's update the helm chart on our cluster
vim ./values.yaml
helm upgrade helm-guestbook ./ -n guestbook

# deleting a pod manually, it's recreated automatically
kubectl get pods ; echo "" ; kubectl delete pod $(kubectl get pods | tail -n1 | cut -d' ' -f1) ; echo "" ; kubectl get pods

# as in 3/, we don't have load balancer or public ip, so let's use port forward.
kubectl port-forward service/helm-guestbook 9090:3000
```

### Ce que j'ai appris

utilisation de helm, avec son stockage d'état, notamment `helm history helm-guestbook` et `helm status helm-guestbook`, pour voir ce qui est stocké dans k8s.

