# Apprentissages

## 1. Reconnaissance


### Problème rencontré et pourquoi il est survenu

### Solution appliquée et pourquoi cette solution fonctionne

```
IP=$(minikube -p security ip)
REDIS_IP=$(kubectl get svc -n data redis -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
echo $IP $REDIS_IP
192.168.61.31 10.102.209.124
```
on récupère bien 2 adresses ip.

```
nmap -p- $IP
Starting Nmap 7.94SVN ( https://nmap.org ) at 2026-11-18 14:42 CET
Nmap scan report for 192.168.61.31
Host is up (0.000080s latency).
Not shown: 65515 closed tcp ports (conn-refused)
PORT      STATE SERVICE
22/tcp    open  ssh
80/tcp    open  http
111/tcp   open  rpcbind
443/tcp   open  https
2049/tcp  open  nfs
2379/tcp  open  etcd-client
2380/tcp  open  etcd-server
5355/tcp  open  llmnr
8443/tcp  open  https-alt
10249/tcp open  unknown
10250/tcp open  unknown
10256/tcp open  unknown
30460/tcp open  unknown
31819/tcp open  unknown
32750/tcp open  unknown
33795/tcp open  unknown
40867/tcp open  unknown
45227/tcp open  unknown
57611/tcp open  unknown
58967/tcp open  unknown

Nmap done: 1 IP address (1 host up) scanned in 1.31 seconds

```
nmap -sV -p '22,80,111,443,2049,2379,2380,5355,8443,10249,10250,10256,30460,31819,32750,33795,40867,45227,57611,58967' $IP

PORT      STATE SERVICE          VERSION
22/tcp    open  ssh              OpenSSH 9.9 (protocol 2.0)
80/tcp    open  http             nginx (reverse proxy)
111/tcp   open  rpcbind          2-4 (RPC #100000)
443/tcp   open  ssl/http         nginx (reverse proxy)
2049/tcp  open  nfs              3-4 (RPC #100003)
2379/tcp  open  ssl/etcd-client?
2380/tcp  open  ssl/etcd-server?
5355/tcp  open  llmnr?
8443/tcp  open  ssl/https-alt
10249/tcp open  http             Golang net/http server (Go-IPFS json-rpc or InfluxDB API)
10250/tcp open  ssl/http         Golang net/http server (Go-IPFS json-rpc or InfluxDB API)
10256/tcp open  http             Golang net/http server (Go-IPFS json-rpc or InfluxDB API)
30460/tcp open  redis            Redis key-value store
31819/tcp open  ssl/http         nginx
32750/tcp open  http             nginx (reverse proxy)
33795/tcp open  mountd           1-3 (RPC #100005)
40867/tcp open  status           1 (RPC #100024)
45227/tcp open  nlockmgr         1-4 (RPC #100021)
57611/tcp open  mountd           1-3 (RPC #100005)
58967/tcp open  mountd           1-3 (RPC #100005)

```

while read path; do
  curl -s -o /dev/null -w "%{http_code} $path\n" -H "Host: guestbook.local" "http://$IP$path"
done < attack/paths.txt
200 /
404 /.env
404 /.git/config
404 /wp-login.php
404 /admin
404 /actuator/env
404 /actuator/health
404 /server-status
404 /phpinfo.php
404 /debug
200 /env
200 /info
200 /metrics
200 /healthz
200 /lrange/guestbook
404 /backup.zip
404 /config.json
```

| endpoint | info disponible | impact |
|--|---|--|
| /env | liste toutes les variables d'environment disponible au serveur web, dont des token d'authentification | 10/10, faille de sécurité majeure |
| /info | metrics sur l'état du serveur dans un format non prometheus. | 5/10 donne des informations sur la version de redis et de l'OS, des compteurs interne pour connaitre la charge de l'application |
| /metrics | metrics promtheus de l'application | 3/10, cette page ne devrait pas être publique mais elle ne donne pas de secret interne à l'application, et ne permet pas d'envoyer des ordres de modifications. |
| /healthz | page vide indiquant juste si la connexion redis fonctionne par le code http | 2/10 cela ne devrait pas être publique |
| lrange/guestbook | permet d'ajouter des données dans redis | pas d'authentification sur cette application : n'importe quel attaquant peux envoyer toutes les données qu'il veux, on peux au minimum DOS le serveur en remplissant la mémoire de redis sans authentification. |


### Ce que j'ai appris



