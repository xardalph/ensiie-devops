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



### Ce que j'ai appris

golang posède un bon systeme de librairie, qui peuvent être mise à jour facilement via le binaire go.

trivy est un un bon outil
