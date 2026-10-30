# Apprentissages

## ingress et accès publique à l'application

mise en place d'un ingress afin d'accéder à l'application sans port forward

### Problème rencontré et pourquoi il est survenu

### Solution appliquée et pourquoi cette solution fonctionne

l'installation de nginx fonctionne très bien, un premier commit montre le code nécessaire dans values.yaml

### Ce que j'ai appris

kube à mis en place une api pour que différents reverse proxy puissent être utilisé de manière transparente.
l'installation dans minikube est simple pour nginx, et demande d'ajouter un helm chart a gérer moi-même pour traefik.
