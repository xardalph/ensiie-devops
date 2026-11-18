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


### Ce que j'ai appris
