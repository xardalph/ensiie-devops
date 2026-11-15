# Apprentissages

## 1. Répartir les pods (Topology Spread Constraints)

Répartir les replicas du guestbook sur les noeuds pour survivre à la perte d'un noeud.

### Problème rencontré et pourquoi il est survenu

- Au départ les 3 pods (et redis, et l'ingress) étaient tous sur le noeud `observability`.
- `ErrImageNeverPull` sur `m03` : l'image avait été chargée avec `minikube image load` avant l'ajout du noeud, et `pullPolicy: Never`.
- Après le premier `helm upgrade`, 2 pods sur `m02` et 0 sur `observability` : pendant le rolling update, les anciens pods (mêmes labels) étaient encore comptés dans le skew.

### Solution appliquée et pourquoi cette solution fonctionne

Ajout dans le chart (`templates/deployment.yaml` + `values.yaml`) :

```yaml
topologySpreadConstraints:
  - maxSkew: 1
    topologyKey: kubernetes.io/hostname
    whenUnsatisfiable: DoNotSchedule
    nodeTaintsPolicy: Honor          # ignore les noeuds cordonnés
    matchLabelKeys: [pod-template-hash]  # ne compte que le ReplicaSet courant
    labelSelector:
      matchLabels: {app.kubernetes.io/name: guestbook, app.kubernetes.io/instance: guestbook}
```

```
minikube -p observability image load guestbook:v1.0.0
helm upgrade guestbook deploy/guestbook -n guestbook
kubectl get pods -n guestbook -o wide     # 1 pod par noeud

kubectl drain observability --ignore-daemonsets --delete-emptydir-data --pod-selector='integration-test!=storage-provisioner'
kubectl uncordon observability
```

Flags du drain (vérifié avec `kubectl drain <noeud> --dry-run=server`, qui ne cordonne pas) :
- sans `--ignore-daemonsets` : refusé sur tous les noeuds (`kindnet`, `kube-proxy`, `node-exporter`), un pod de DaemonSet serait recréé tout de suite sur le noeud, il ne peut pas être évincé
- sans `--delete-emptydir-data` : refusé seulement si un pod du noeud a un `emptyDir` (perdu à l'éviction). Pas le cas sur `observability` au moment du drain, mais sur `m03` maintenant (metrics-server, prometheus, alertmanager)
- sans `--pod-selector` : refusé sur `observability` à cause de `storage-provisioner` (pod sans controller). `--force` l'aurait supprimé sans qu'il soit recréé

Avec `nodeTaintsPolicy: Honor`, un drain de `m02` replace directement le pod sur un autre noeud (2 sur m03) au lieu de rester Pending. Après `uncordon`, rien ne bouge : les TSC ne s'appliquent qu'au scheduling, il faut un `kubectl rollout restart` (ou un descheduler) pour rééquilibrer.

`DoNotSchedule` = contrainte dure, le pod reste Pending si elle n'est pas respectée. `ScheduleAnyway` = le scheduler essaie de minimiser le skew mais place le pod quand même.

### Ce que j'ai appris
