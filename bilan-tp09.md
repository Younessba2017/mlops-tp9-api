# TP09 - Bilan

## Mesures de performance

| Configuration | Requetes/s | Latence mediane | P95 |
|---|---:|---:|---:|
| Modele charge une seule fois, 1 client | 20,2 | 50,8 ms | 65,6 ms |
| Modele recharge a chaque appel, 1 client | 3,4 | 296,0 ms | 360,2 ms |
| 1 processus, 20 clients | 16,1 | 1 227,3 ms | 1 716,0 ms |
| 2 processus, 20 clients | 34,8 | 562,0 ms | 916,5 ms |

Le rechargement du modele multiplie la latence mediane par environ 5,8.
Avec deux processus, le debit est multiplie par 2,16.

## Controles de securite

| Pratique | Controle realise | Brouillon decrit dans le sujet | Resultat observe sur la version protegee |
|---|---|---|---|
| HTTPS | Verification du certificat local | HTTP sans chiffrement | Certificat refuse avec la confiance par defaut, puis TLS 1.3 avec l'autorite du TP |
| Cle d'API | Cle absente, invalide, puis valide | Cle faible codee en dur | HTTP 401, 401, puis 200 avec une probabilite de 0.8899 |
| Secrets | Verification de l'image Docker | Cle inscrite dans le Dockerfile de reference | Quatre controles negatifs : historique, variable API_KEY, fichier .env et dossier certs |
| Validation | Six transactions hors schema | Entrees incoherentes transmises au modele | Six reponses HTTP 422 indiquant le champ concerne |
| Limite de debit | Trois requetes en memoire avec une limite de deux par minute | Limite absente | HTTP 200, 200, puis 429 |
| Erreurs discretes | Panne du modele simulee en memoire | Trace detaillee en mode debug | HTTP 500 avec le seul message Internal Server Error |
| Conteneur sans privileges | Verification de l'utilisateur et des droits d'ecriture | Service lance en root | Utilisateur app, ecriture interdite sur models et model.pkl, prediction HTTP 200 a 0.8899 |
| Journalisation | Recherche de l'identifiant de la prediction Docker | Cle et transaction journalisees | ID 3ca371c5, version 1.0.0, probabilite 0.8899 et duree 21,0 ms |

## Verification fonctionnelle

Les cinq tests automatiques ont reussi. Pour la transaction de Mme Benali,
la probabilite reste a 0.8899 dans l'API locale, en HTTPS et dans Docker.
