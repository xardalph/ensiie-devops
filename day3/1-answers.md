# Apprentissages

## mise en place pod simple

installation des outils nécessaires pour tester kubernetes et setup d'un pod simple

### Problème rencontré et pourquoi il est survenu

### Solution appliquée et pourquoi cette solution fonctionne

```
$ kubectl create namespace guestbook
namespace/guestbook created
$ kubectl create namespace data
namespace/data created

$ kubens guestbook
$ kubectl apply -f pod.yaml
$ kubectl get pods
NAME   READY   STATUS    RESTARTS   AGE
guestbook   1/1     Running   0          8m28s
```

J'ai aussi mis en place du port forward pour tester le pod, qui répond bien mais n'a pas encore de redis

```
$ kubectl port-forward guestbook 3000:3000
Forwarding from 127.0.0.1:3000 -> 3000
Forwarding from [::1]:3000 -> 3000
Handling connection for 3000
Handling connection for 3000

```

### Ce que j'ai appris

