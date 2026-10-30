# Apprentissages

## health probe

Mise en place de probe pour vérifier que les containers de chacun des pods sont fonctionnel avant de leurs envoyer des requêtes.

### Problème rencontré et pourquoi il est survenu

lorsque je désactive redis, les readiness probes devrait considérer l'intégralité des pods comme un healthy, et donc renvoyer une erreur, mais la page principale s'affiche par défaut.


### Solution appliquée et pourquoi cette solution fonctionne

des probes sont déjà définies dans values.yaml du helm chart par défaut, j'ai juste eu à changer les valeurs pour mettre le bon port et la bonne url.
 

### Ce que j'ai appris

Si aucun pod n'est ready, alors le trafic est quand même envoyé sur les probes plutôt que d'être refusé.
je suppose que si seulement l'un des 3 probes parvenait à accéder à redis, seul ceului-ci serai utilisé, mais je n'ai pas trouvé comment tester ce cas facilement.

Lorsque j'ai modifié le livenessProbe vers un port non utilisé, k8s à créé un seul pod, et à attendu que ce pod fonctionne avant d'en créer plus. cette situation, avec 4 pod (le replicatSet est configuré à 3) montre bien que par défaut kubernetes fait du rolling release, en changeant un pod à la fois.

