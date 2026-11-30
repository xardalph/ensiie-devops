
utilisation du script bench.py pour estimer la vitesse de production de token. Ce fichier n'utilise pas de RAG, les données seront donc fausse, mais cette analyse permet tout de même d'estimer la vitesse de génération des réponse, et de les comparer avec mon container docker ayant accès à une carte graphique :

```

    Avec 1 worker(s) et 16 requêtes : 

Durée totale de toutes les requêtes :    21.46 s
nb de token généré par secondes :   102.34 tokens/s
nb token généré (total)  :     2196
total p50 : 1.085/s p95: 2.642/s
ttft p50  : 0.085/s p95: 0.092/s
ITL moyen (s/token) :   0.0092/s



    Avec 4 worker(s) et 16 requêtes : 

Durée totale de toutes les requêtes :    21.47 s
nb de token généré par secondes :   105.62 tokens/s
nb token généré (total)  :     2268
total p50 : 5.336/s p95: 5.484/s
ttft p50  : 4.179/s p95: 4.697/s
ITL moyen (s/token) :   0.0093/s

```

Avec une carte graphique les performances sont effectivement meilleurs : 

```
Avec 1 worker(s) et 16 requêtes : 

Durée totale de toutes les requêtes :    13.73 s
nb de token généré par secondes :   252.76 tokens/s
nb token généré (total)  :     3471
total p50 : 0.777/s p95: 1.531/s
ttft p50  : 0.119/s p95: 0.128/s
ITL moyen (s/token) :   0.0034/s

Avec 4 worker(s) et 16 requêtes : 

Durée totale de toutes les requêtes :    11.84 s
nb de token généré par secondes :   286.72 tokens/s
nb token généré (total)  :     3395
total p50 : 2.383/s p95: 3.444/s
ttft p50  : 1.995/s p95: 3.305/s
ITL moyen (s/token) :   0.0034/s

```

On remarque aussi qu'avec une carte graphique, le nombre de token par seconde est meilleurs avec plusieurs clients, alors que sur CPU le nombre de token généré par seconde est plutôt constant (j'ai reproduit l'expérience plusieurs fois).
après quelques tests suplémentaire l'optimal est ateint à partir de 2 clients, augmenter le nombre de client n'améliore pas les performances.
