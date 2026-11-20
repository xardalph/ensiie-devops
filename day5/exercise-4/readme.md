# Apprentissages

## 


### Problème rencontré et pourquoi il est survenu

### Solution appliquée et pourquoi cette solution fonctionne

```
docker build -t guestbook:v1.1.0 guestbook/
minikube -p security image load guestbook:v1.1.0
# update the values.yaml file to use the new image, and re deploy with helm : 
helm upgrade guestbook deploy/guestbook -n guestbook
```

analyse de l'image guestbook:v1.1.0 avec trivy: 

```
docker run -v './trivy_cache_dir:/root/.cache/' -v '/var/run/docker.sock:/var/run/docker.sock' aquasec/trivy image guestbook:v1.1.0

Report Summary

┌─────────┬──────────┬─────────────────┬─────────┐
│ Target  │   Type   │ Vulnerabilities │ Secrets │
├─────────┼──────────┼─────────────────┼─────────┤
│ app/app │ gobinary │        7        │    -    │
└─────────┴──────────┴─────────────────┴─────────┘
Legend:
- '-': Not scanned
- '0': Clean (no security findings detected)


app/app (gobinary)
==================
Total: 7 (UNKNOWN: 0, LOW: 0, MEDIUM: 5, HIGH: 2, CRITICAL: 0)

┌──────────────────┬────────────────┬──────────┬────────┬───────────────────┬───────────────┬────────────────────────────────────────────────────────────┐
│     Library      │ Vulnerability  │ Severity │ Status │ Installed Version │ Fixed Version │                           Title                            │
├──────────────────┼────────────────┼──────────┼────────┼───────────────────┼───────────────┼────────────────────────────────────────────────────────────┤
│ golang.org/x/net │ CVE-2026-78661 │ HIGH     │ fixed  │ v0.59.0           │ 0.62.0        │ golang.org/x/net/html: golang.org/x/net/html: Denial of    │
│                  │                │          │        │                   │               │ Service via crafted HTML input                             │
│                  │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2026-78661                 │
│                  ├────────────────┤          │        │                   ├───────────────┼────────────────────────────────────────────────────────────┤
│                  │ CVE-2026-78669 │          │        │                   │ 0.60.0        │ net/http: net/http/internal/http2: golang.org/x/net/http2: │
│                  │                │          │        │                   │               │ net/http: Denial of Service via excessive HTTP/2 SETTINGS  │
│                  │                │          │        │                   │               │ frames...                                                  │
│                  │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2026-78669                 │
│                  ├────────────────┼──────────┤        │                   │               ├────────────────────────────────────────────────────────────┤
│                  │ CVE-2026-78659 │ MEDIUM   │        │                   │               │ net/http: golang.org/x/net/http2: golang: net/http: Denial │
│                  │                │          │        │                   │               │ of Service via HTTP/2 trailer header memory...             │
│                  │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2026-78659                 │
│                  ├────────────────┤          │        │                   │               ├────────────────────────────────────────────────────────────┤
│                  │ CVE-2026-78660 │          │        │                   │               │ net/http: golang: golang.org/x/net/http2: net/http: HTTP   │
│                  │                │          │        │                   │               │ response smuggling via malformed HTTP/2 framing headers... │
│                  │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2026-78660                 │
│                  ├────────────────┤          │        │                   │               ├────────────────────────────────────────────────────────────┤
│                  │ CVE-2026-78663 │          │        │                   │               │ net/http: net/http/internal/http2: golang:                 │
│                  │                │          │        │                   │               │ golang.org/x/net/http2: golang: flow control limit bypass  │
│                  │                │          │        │                   │               │ via double refund...                                       │
│                  │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2026-78663                 │
│                  ├────────────────┤          │        │                   │               ├────────────────────────────────────────────────────────────┤
│                  │ CVE-2026-97032 │          │        │                   │               │ net/http: net/http/internal/http2: golang:                 │
│                  │                │          │        │                   │               │ golang.org/x/net/http2: net/http: Denial of Service via    │
│                  │                │          │        │                   │               │ concurrent HPACK encoder...                                │
│                  │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2026-97032                 │
│                  ├────────────────┤          │        │                   ├───────────────┼────────────────────────────────────────────────────────────┤
│                  │ CVE-2026-97045 │          │        │                   │ 0.62.0        │ golang.org/x/net/html: golang.org/x/net/html: Cross-Site   │
│                  │                │          │        │                   │               │ Scripting via improper namespace handling during HTML      │
│                  │                │          │        │                   │               │ rendering                                                  │
│                  │                │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2026-97045                 │
└──────────────────┴────────────────┴──────────┴────────┴───────────────────┴───────────────┴────────────────────────────────────────────────────────────┘
```

Mise a jour des dépendances de golang puis second test : 

```
docker run -it -v './:/go' golang go get -u ./...

docker run -v './trivy_cache_dir:/root/.cache/' -v '/var/run/docker.sock:/var/run/docker.sock' aquasec/trivy image guestbook:v1.2.0

Report Summary

┌─────────┬──────────┬─────────────────┬─────────┐
│ Target  │   Type   │ Vulnerabilities │ Secrets │
├─────────┼──────────┼─────────────────┼─────────┤
│ app/app │ gobinary │        0        │    -    │
└─────────┴──────────┴─────────────────┴─────────┘
Legend:
- '-': Not scanned
- '0': Clean (no security findings detected)
```

Analysons maintenant Redis: 

```
docker run -v './trivy_cache_dir:/root/.cache/' -v '/var/run/docker.sock:/var/run/docker.sock' aquasec/trivy image redis:7

┌────────────────────────┬────────┬─────────────────┐
│         Target         │  Type  │ Vulnerabilities │
├────────────────────────┼────────┼─────────────────┤
│ redis:7 (debian 12.15) │ debian │       252       │
└────────────────────────┴────────┴─────────────────┘
Legend:
- '-': Not scanned
- '0': Clean (no security findings detected)


redis:7 (debian 12.15)
======================
Total: 252 (UNKNOWN: 10, LOW: 89, MEDIUM: 112, HIGH: 40, CRITICAL: 1)
```

Le problème semble venir du fait que debian l'image debian sur laquel est basé l'image redis n'est pas à jour. en regardant sur docker hub je ne vois presque aucun tag qui n'ont aucune faille. la moins pire est redis:7.4.12-alpine3.22 : 

```
docker run -v './trivy_cache_dir:/root/.cache/' -v '/var/run/docker.sock:/var/run/docker.sock' aquasec/trivy image redis:7.4.12-alpine3.22

redis:7.4.12-alpine3.22 (alpine 3.22.8)
=======================================
Total: 1 (UNKNOWN: 0, LOW: 0, MEDIUM: 1, HIGH: 0, CRITICAL: 0)

┌─────────┬───────────────┬──────────┬────────┬───────────────────┬───────────────┬───────────────────────────────────────────────────────────┐
│ Library │ Vulnerability │ Severity │ Status │ Installed Version │ Fixed Version │                           Title                           │
├─────────┼───────────────┼──────────┼────────┼───────────────────┼───────────────┼───────────────────────────────────────────────────────────┤
│ zlib    │ CVE-2026-4738 │ MEDIUM   │ fixed  │ 1.3.2-r1          │ 1.4-r0        │ Improper Restriction of Operations within the Bounds of a │
│         │               │          │        │                   │               │ Memory Buffe ......                                       │
│         │               │          │        │                   │               │ https://avd.aquasec.com/nvd/cve-2026-4738                 │
└─────────┴───────────────┴──────────┴────────┴───────────────────┴───────────────┴───────────────────────────────────────────────────────────┘
```

En regardant rapidement memcached, qui est l'un des concurrent de redis, je vois que le problème est le même.


### Ce que j'ai appris

golang posède un bon systeme de librairie, qui peuvent être mise à jour facilement via le binaire go.

trivy est un un bon outil pour analyser des images, docker publie maintenant la liste des cve présente dans une image docker ce qui est un peu doublon.

Je remarque que certaines images officiels ont des failles de sécurité, notamment debian, qui n'a pas été mis à jour depuis le 5 novembre, il reste à l'heure actuelle 8 failles de sécurité majeures (entre 7.5 et 8.3 cvss). je n'ai pas trouvé de communication de la part de docker sur le sujet

Je vois que Trivy permet de tester la configuration helm, qui me remonte encore plusieurs problèmes :

```
docker run -v '/var/run/docker.sock:/var/run/docker.sock' -v './trivy_cache_dir:/root/.cache/' -v $PWD/deploy:/myapp aquasec/trivy config /myapp --severity HIGH,CRITICAL
┌─────────────────────────────────────┬────────────┬───────────────────┐
│               Target                │    Type    │ Misconfigurations │
├─────────────────────────────────────┼────────────┼───────────────────┤
│ guestbook/templates/configmap.yaml  │    helm    │         1         │
├─────────────────────────────────────┼────────────┼───────────────────┤
│ guestbook/templates/deployment.yaml │    helm    │         3         │
├─────────────────────────────────────┼────────────┼───────────────────┤
│ redis/redis-deployment.yaml         │ kubernetes │         3         │
└─────────────────────────────────────┴────────────┴───────────────────┘
```

si j'ai bien compris le TP nous corrigerons ces problèmes dans les prochaines exercices.
