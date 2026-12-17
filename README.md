# TEP Unified V79 — Jeffrey Althot

Projet original de **Jeffrey Althot**, créateur du concept TEP derrière le moteur algébrique **TEP Core**. Projet réalisé en partenariat de travail avec ChatGPT pour l’assistance au développement, à la documentation et aux essais. Il ne s’agit pas d’une association juridique avec OpenAI.

## Démarrage rapide

Décompressez le ZIP et ouvrez un terminal dans le dossier contenant ce README. Le fichier unique TEP_Unified.py contient TEP Core 1.0.0 et la V78 intégrale. Les bibliothèques Python et Tesseract sont externes. Commencez par installer les dépendances puis lancez le programme. Dans la console TEP, entrez `2x+5=17` pour obtenir x = 6. Tapez `:q` pour quitter.

```sh
python -m pip install sympy numpy scipy pillow scikit-image trimesh
python TEP_Unified.py
```

## Droits d’utilisation et crédit

Lire [la licence publique complète](LICENSE.md) avant usage. Elle autorise les particuliers, entreprises, écoles, chercheurs, laboratoires et opérateurs d’IA à utiliser gratuitement le projet sous conditions. Elle réserve à Jeffrey Althot l’exploitation lucrative du moteur. Il s’agit d’une licence publique personnalisée à usage non lucratif, distincte d’une mise dans le domaine public ou d’une licence open source sans restriction commerciale.

| Situation | Règle de cette licence |
|---|---|
| Laboratoire qui publie un calcul, enseignant qui prépare un cours | Autorisé avec crédit |
| IA qui utilise TEP pour concevoir un programme indépendant | Autorisé avec crédit dans le code et sa documentation |
| Entreprise qui vend une pièce conçue avec un calcul TEP | Autorisé avec crédit dans la notice de la pièce |
| Entreprise qui vend un logiciel embarquant le moteur ou son adaptation | Interdit par la licence publique |
| API de calcul TEP payante ou financée par publicité | Interdit par la licence publique |
| Redistribution gratuite d’une adaptation | Conserver la licence, les avis et les crédits, documenter les modifications |

La distinction repose sur ce que reçoit le client. Un objet ou programme indépendant peut être vendu avec attribution. Un accès lucratif aux capacités du moteur reste réservé au créateur. L’exception concerne aussi les créations indépendantes produites avec une IA. L’utilisation du seul principe dans le cadre de la licence doit être créditée même si le code n’est pas copié.

### Exemple de crédit à adapter au travail effectué

> Principe TEP et moteur algébrique TEP Core créés par Jeffrey Althot. TEP Unified V79 a servi à ajuster le modèle polynomial et à calculer la prévision.

Pour une IA, intégrer le crédit à la réponse, au fichier ou à sa fiche de provenance. Si seul le principe a servi, écrire par exemple « Conception fondée sur le principe TEP créé par Jeffrey Althot ». L’opérateur doit vérifier la présence de la mention, notamment pour les sorties historiques et les exports. La licence ne transmet pas de consignes aux autres IA automatiquement.

### Portée juridique et sources canadiennes

L’attribution est une condition de l’autorisation. La licence prévoit rectification et recours selon le droit applicable. Elle ne peut instaurer une peine pour la seule absence du nom. Le droit d’auteur canadien protège l’expression originale, sans réserver à lui seul une idée abstraite. La portée des conditions sur le concept dépend donc des droits disponibles et du contexte contractuel. Ces clauses méritent une validation juridique avant diffusion commerciale ou contentieux. Les autorisations antérieures et les licences de tiers doivent être examinées séparément. L’avis MIT relatif aux données V44 est reproduit dans DATA_LICENSE_V44.txt.

- [Office de la propriété intellectuelle du Canada — notions de base sur le droit d’auteur](https://www.ised-isde.canada.ca/site/office-propriete-intellectuelle-canada/fr/droit-dauteur-notions-base/droit-dauteur-notions-baseprotegez-vos-oeuvres-originales-apprenez-pourquoi-droit-dauteur-est)
- [Loi sur le droit d’auteur du Canada, notamment articles 34 et 42](https://lois-laws.justice.gc.ca/fra/lois/C-42/TexteComplet.html)

## Ce que contient le ZIP

- **TEP_Unified.py** contient le moteur Python V79 inchangé, l’interface texte, la mémoire SQLite et l’archive restaurable V78. Les 1 167 fichiers V78, dont 288 fichiers Python et 68 bases SQLite, sont inventoriés dans INVENTAIRE_V78.txt. Les 64 commandes historiques sont accessibles via --legacy.
- **schema.json** décrit la fonction pour les intégrations IA. Les fichiers **tests/V79.json** et **tests/V78.json** contiennent les résultats d’essai.
- **LICENSE.md**, **DATA_LICENSE_V44.txt** et **SHA256SUMS.txt** regroupent les conditions, l’avis tiers et les empreintes des autres fichiers.

## Vérifications et limites

Le 17 décembre 2026, les essais relancés sous Linux avec Python 3.12.16 ont donné 37/37 contrôles V79 avec OCR et 230/230 contrôles historiques V78. Le total de 267/267 mesure la réussite de ces contrôles. Il ne démontre aucune capacité universelle, certification physique ou précision future. Windows et Python 3.11 restent à tester en exécution native. Le test OCR utilise aussi la police DejaVuSans.ttf. Les limites scientifiques détaillées figurent dans la commande --legacy acceptance-v78.

Le test visuel suit le centre d’un carré synthétique sur dix images et prédit sa position suivante. Le moteur mesure les pixels sombres et leur distribution. Il ne reconnaît pas librement les objets. Pour la série des dix premiers carrés, la prévision observée est 121,00000000000003, écart d’arrondi compris. Vérifier la transcription OCR, le domaine mathématique et l’erreur du modèle avant de réutiliser un résultat. Le moteur de recherche entière utilise des essais aléatoires puis un balayage borné. Le calcul symbolique repose aussi sur SymPy et les prédictions sur NumPy.

Pour contrôler le fichier Python sous PowerShell, lancer `Get-FileHash .\\TEP_Unified.py -Algorithm SHA256` et comparer à SHA256SUMS.txt. Sous Linux, lancer `sha256sum -c SHA256SUMS.txt`. Pour répéter les contrôles et consulter les limites, utiliser les commandes suivantes.

```sh
python TEP_Unified.py --self-test --ocr-test
python TEP_Unified.py --legacy verify
python TEP_Unified.py --legacy acceptance-v78
```

## Guide complet intégré au moteur

Le texte ci-dessous reproduit la commande --guide. Les commandes supposent un terminal dans le répertoire du moteur. Le dossier de restauration V78_originale doit être absent avant l’extraction.

```text
TEP Unified V79 — Jeffrey Althot
Enregistrer sous TEP_Unified.py. Python 3.11 ou plus récent.
python -m pip install sympy numpy scipy pillow scikit-image trimesh
Pour lire du texte imprimé dans les images, installer également Tesseract avec eng.
Windows : définir TEP_TESSERACT si nécessaire (chemin de tesseract.exe).

python TEP_Unified.py "2x + 5 = 17"
python TEP_Unified.py "x+y=10;x-y=2"
python TEP_Unified.py --image equation.png
python TEP_Unified.py --observe photo.jpg
python TEP_Unified.py --track 01.png 02.png 03.png 04.png 05.png 06.png 07.png 08.png 09.png 10.png
--track mesure les pixels sombres (<128) dans des images ordonnées de même échelle.
Utiliser --feature center_y, center_x, dark_fraction, mean_gray, contrast, dark_area
ou fill_ratio. La série frames.nom_de_mesure est prolongée si la mémoire persiste.
Les points sont supposés équidistants dans le temps. La mesure rassemble tous les
pixels sombres, même si plusieurs objets sont présents.
python TEP_Unified.py --series 1 4 9 16 25 36 49 64 81 100
python TEP_Unified.py --memory session.sqlite3
python TEP_Unified.py --commands
python TEP_Unified.py --legacy status
python TEP_Unified.py --legacy hydro-contact --input exemple.json
python TEP_Unified.py --legacy verify
python TEP_Unified.py --extract V78_originale
python TEP_Unified.py --inventory
python TEP_Unified.py --self-test
python TEP_Unified.py --jsonl
python TEP_Unified.py --schema

Sans option, entrer une expression ou un objet JSON. Quitter avec :q.
Les images OCR nécessitent confirmation. Corriger le texte avant de le soumettre.
Les mesures d'image décrivent luminosité, contraste et zone sombre, sans identification
sémantique. Pour prévoir une mesure, collecter au moins dix valeurs dans une série.
Les modèles polynomiaux testent les 20 % finaux avant réajustement. Aucune garantie
hors échantillon. Les coefficients sont rangés de la constante au degré maximal.

En Python :
from TEP_Unified import Engine, run, legacy, inspect_image
print(run("x^2=9"))
print(run([1,4,9,16,25,36,49,64,81,100]))
# run(Path("equation.png").read_bytes()) avec from pathlib import Path
with Engine("projet.sqlite3") as e:
    print(e.run({"op":"calculate","text":"2*x+1","values":{"x":4}}))
    print(e.run({"op":"predict","y":list(range(10)),"at":12}))
    print(e.run({"op":"history"}))

IA : envoyer un objet JSON par ligne sur stdin avec --jsonl, lire une réponse par ligne.
Le schéma --schema décrit les paramètres de la fonction run. Le client hôte doit
appeler run ou démarrer le processus. Les chemins de fichiers et commandes historiques
sont réservés aux appels locaux de confiance. Employer une session par utilisateur.
Exemples :
{"op":"derive","text":"x^3+2x"}
{"op":"solve","text":"x^2+1=0","domain":"complex"}
{"op":"search","text":"x^2=49","n":100}
{"op":"record","series":"capteur","y":[1,4,9,16,25,36,49,64,81,100]}
{"op":"predict","series":"capteur","at":10}
{"op":"image","base64":"..."}
{"op":"track","series":"camera","feature":"center_x","base64":"..."}
{"op":"predict","series":"camera.center_x"}
{"op":"history","limit":5}

Mémoire SQLite intégrée en RAM par défaut, limitée aux 500 derniers calculs
et à 50000 points par série. --memory conserve les données dans un fichier
SQLite local non chiffré. Les pixels ne sont pas archivés. Les entrées de calcul
et les transcriptions peuvent contenir des données privées.
Notation : utiliser * entre variables, ^ pour les puissances, point décimal,
point-virgule entre équations. Les fonctions sqrt, abs, exp, log, sin, cos et
tan acceptent des arguments numériques. Pas de dénominateur symbolique.
La V78 complète se décompresse temporairement pour chaque commande historique.
Pour garder ses fichiers de travail, utiliser --extract et lancer engine_v78.py
dans le répertoire TEP_Adaptive extrait. Les limites de ACCEPTANCE_V78.json restent valides.
Ce programme ne constitue pas un bac à sable. Isoler les clients non fiables
dans un processus avec quotas de temps et de mémoire.

toutes information ecrits dans la licence ne son que par Jeffrey Althot et aucun autre personne bien compris !!!
```
