# Apprentissages

## 5. Signer l’image avec Cosign


### Problème rencontré et pourquoi il est survenu

### Solution appliquée et pourquoi cette solution fonctionne

```
docker image inspect guestbook:v1.2.0 --format='{{.Id}}'
sha256:15b2a98460612f91bb522f689994ff264649ccd965738178ab67b606b06d956c
minikube -p security addons enable registry
kubectl port-forward -n kube-system svc/registry 5000:80 # a faire dans un autre terminal pour permettre d'accéder au registry
mkdir cosign
docker run --rm -it -v "$(pwd)/cosign:/workspace" -w /workspace ghcr.io/sigstore/cosign/cosign generate-key-pair
docker tag guestbook:v1.2.0 localhost:5000/guestbook:v1.2.0
docker push localhost:5000/guestbook:v1.2.0

# generate SBOM for the image
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v $PWD/guestbook/cosign:/out aquasec/trivy image --format cyclonedx --output /out/sbom.cdx.json guestbook:v1.2.0

# attest the image with the sbom attached

docker run --rm -it --network host -v "$(pwd)/cosign:/workspace" -w /workspace ghcr.io/sigstore/cosign/cosign attest --predicate sbom.cdx.json --key cosign.key --allow-http-registry localhost:5000/guestbook@sha256:55aaaaaa1beb347d69271d73e3105a4acfa463b9213d0da95bd98d9ae09d3dcb

docker run --rm -it --network host -v "$(pwd)/cosign:/workspace" -w /workspace ghcr.io/sigstore/cosign/cosign sign --key cosign.key --allow-http-registry localhost:5000/guestbook@sha256:55aaaaaa1beb347d69271d73e3105a4acfa463b9213d0da95bd98d9ae09d3dcb

docker run --rm -it --network host -v "$(pwd)/cosign:/workspace" -w /workspace ghcr.io/sigstore/cosign/cosign verify --key cosign.pub --allow-http-registry --insecure-ignore-tlog=true localhost:5000/guestbook@sha256:55aaaaaa1beb347d69271d73e3105a4acfa463b9213d0da95bd98d9ae09d3dcb
```

la dernière commande nous montre les informations qui ont été signé : 

```
WARNING: Skipping tlog verification is an insecure practice that lacks transparency and auditability verification for the signature.

Verification for localhost:5000/guestbook@sha256:55aaaaaa1beb347d69271d73e3105a4acfa463b9213d0da95bd98d9ae09d3dcb --
The following checks were performed on each of these signatures:
  - The cosign claims were validated
  - Existence of the claims in the transparency log was verified offline
  - The signatures were verified against the specified public key

[{"critical":{"identity":{"docker-reference":"localhost:5000/guestbook@sha256:55aaaaaa1beb347d69271d73e3105a4acfa463b9213d0da95bd98d9ae09d3dcb"},"image":{"docker-manifest-digest":"sha256:55aaaaaa1beb347d69271d73e3105a4acfa463b9213d0da95bd98d9ae09d3dcb"},"type":"https://sigstore.dev/cosign/sign/v1"},"optional":{}},{"critical":{"identity":{"docker-reference":"localhost:5000/guestbook@sha256:55aaaaaa1beb347d69271d73e3105a4acfa463b9213d0da95bd98d9ae09d3dcb"},"image":{"docker-manifest-digest":"sha256:55aaaaaa1beb347d69271d73e3105a4acfa463b9213d0da95bd98d9ae09d3dcb"},"type":"https://sigstore.dev/cosign/sign/v1"},"optional":{}},{"critical":{"identity":{"docker-reference":"localhost:5000/guestbook@sha256:55aaaaaa1beb347d69271d73e3105a4acfa463b9213d0da95bd98d9ae09d3dcb"},"image":{"docker-manifest-digest":"sha256:55aaaaaa1beb347d69271d73e3105a4acfa463b9213d0da95bd98d9ae09d3dcb"},"type":"https://cosign.sigstore.dev/attestation/v1"},"optional":{}}]
```

on peux maintenant essayer de rebuild l'image pour voir si la vérification fonctionne vraiment : 
```
docker build -t guestbook:v1.2.0 .

[+] Building 0.4s (14/14) FINISHED                                                                                                                                       docker:default
 => [internal] load build definition from Dockerfile                                                                                                                               0.0s
 => => transferring dockerfile: 455B                                                                                                                                               0.0s
 => [internal] load metadata for docker.io/library/golang:1.27-alpine                                                                                                              0.2s
 => [internal] load .dockerignore                                                                                                                                                  0.0s
 => => transferring context: 2B                                                                                                                                                    0.0s
 => [builder 1/6] FROM docker.io/library/golang:1.27-alpine@sha256:70bd7ddea8b6cbe5d6943cde279d6b67feb10cc924fb9100d1d8757c1575b280                                                0.0s
 => => resolve docker.io/library/golang:1.27-alpine@sha256:70bd7ddea8b6cbe5d6943cde279d6b67feb10cc924fb9100d1d8757c1575b280                                                        0.0s
 => [internal] load build context                                                                                                                                                  0.1s
 => => transferring context: 26.26kB                                                                                                                                               0.1s
 => [stage-1 1/3] WORKDIR /app                                                                                                                                                     0.0s
 => CACHED [builder 2/6] WORKDIR /app                                                                                                                                              0.0s
 => CACHED [builder 3/6] COPY go.mod go.sum ./                                                                                                                                     0.0s
 => CACHED [builder 4/6] RUN go mod download                                                                                                                                       0.0s
 => CACHED [builder 5/6] COPY *.go ./                                                                                                                                              0.0s
 => CACHED [builder 6/6] RUN CGO_ENABLED=0 GOOS=linux go build -o app .                                                                                                            0.0s
 => CACHED [stage-1 2/3] COPY --from=builder /app/app .                                                                                                                            0.0s
 => CACHED [stage-1 3/3] COPY public/ ./public/                                                                                                                                    0.0s
 => exporting to image                                                                                                                                                             0.0s
 => => exporting layers                                                                                                                                                            0.0s
 => => writing image sha256:9f8294bcd7d5fef3fbfa233c9a250578d1fbc723bfdb84a4535a4fcb460cadc9                                                                                       0.0s
 => => naming to docker.io/library/guestbook:v1.2.0                                                                                                                                0.0s

$ docker push localhost:5000/guestbook:v1.2.0
The push refers to repository [localhost:5000/guestbook]
4a581d15bec1: Layer already exists 
6a563e35e3aa: Layer already exists 
915913c0b355: Layer already exists 
v1.2.0: digest: sha256:55aaaaaa1beb347d69271d73e3105a4acfa463b9213d0da95bd98d9ae09d3dcb size: 943
```
On voit que reconstruire la même image donne les même couche, donc la signature est toujours la même.
Si maintenant j'ajoute une ligne vide dans l'un des fichiers de code, l'image est bien considéré comme différente : 

```
docker run --rm -it --network host -v "$(pwd)/cosign:/workspace" -w /workspace ghcr.io/sigstore/cosign/cosign verify --key cosign.pub --allow-http-registry --insecure-ignore-tlog=true localhost:5000/guestbook:v1.2.0

WARNING: Skipping tlog verification is an insecure practice that lacks transparency and auditability verification for the signature.
Error: no signatures found
error during command execution: no signatures found
```

### Ce que j'ai appris
