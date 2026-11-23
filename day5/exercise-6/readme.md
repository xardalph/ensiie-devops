# Apprentissages

## 6. Pod Security et RBAC


### Problème rencontré et pourquoi il est survenu

### Solution appliquée et pourquoi cette solution fonctionne

```
$ kubectl delete clusterrolebinding data-default-debug
clusterrolebinding.rbac.authorization.k8s.io "data-default-debug" deleted

$ kubectl apply -f deploy/namespaces.yaml && kubectl apply -n data -f deploy/redis
Warning: existing pods in namespace "guestbook" violate the new PodSecurity enforce level "restricted:latest"
Warning: guestbook-59885757fd-kpfdt (and 2 other pods): allowPrivilegeEscalation != false, unrestricted capabilities, runAsNonRoot != true, seccompProfile
namespace/guestbook configured
Warning: existing pods in namespace "data" violate the new PodSecurity enforce level "restricted:latest"
Warning: redis-6984b97b6c-8qvz4: allowPrivilegeEscalation != false, unrestricted capabilities, runAsNonRoot != true, seccompProfile
namespace/data configured
deployment.apps/redis configured
persistentvolumeclaim/redis-data unchanged
service/redis unchanged

$ helm upgrade guestbook deploy/guestbook -n guestbook
Release "guestbook" has been upgraded. Happy Helming!
NAME: guestbook
LAST DEPLOYED: Mon Nov 23 14:53:21 2026
NAMESPACE: guestbook
STATUS: deployed
REVISION: 3
DESCRIPTION: Upgrade complete
TEST SUITE: None
```

les failles de sécurité sont bien corrigé : 

```
kubectl apply --as=system:serviceaccount:data:default -f attack/privileged-pod.yaml
Error from server (Forbidden): error when retrieving current configuration of:
Resource: "/v1, Resource=pods", GroupVersionKind: "/v1, Kind=Pod"
Name: "node-shell", Namespace: "data"
from server for: "attack/privileged-pod.yaml": pods "node-shell" is forbidden: User "system:serviceaccount:data:default" cannot get resource "pods" in API group "" in the namespace "data"
```

### Ce que j'ai appris
