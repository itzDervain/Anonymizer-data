# DataAnonymizer

## 1. Présentation générale du projet
### 1.1. Description

DataAnonymizer est un projet Python conçu pour la pseudonymisation et la restauration de données sensibles contenues dans des fichiers structurés.

Son objectif initial est de permettre à un utilisateur de protéger des données avant de les transmettre à un outil d'intelligence artificielle, puis de retrouver les valeurs originales après traitement.

Le projet repose sur un mécanisme de pseudonymisation par tokens, associé à des techniques cryptographiques permettant de sécuriser les correspondances entre les données originales et leurs substituts.

DataAnonymizer n'a pas vocation à communiquer directement avec une intelligence artificielle. Il intervient uniquement avant et après son utilisation :

L'utilisateur importe un fichier contenant des données sensibles.
Le programme détecte les informations à protéger.
Les valeurs concernées sont remplacées par des tokens.
Les correspondances sont conservées dans un espace sécurisé.
L'utilisateur transmet lui-même le fichier pseudonymisé à l'IA de son choix.
Après traitement, il importe le fichier obtenu dans DataAnonymizer.
Le programme retrouve la session correspondante et restaure les valeurs originales.

### 1.2. Formats pris en charge

Le périmètre initial du projet concerne exclusivement les données structurées.

Les formats prévus sont :

CSV : fichiers de données tabulaires.
Excel : fichiers .xlsx et .xls.
JSON : fichiers contenant des données structurées.
DataFrame : traitement direct de tableaux avec Pandas.

Les documents Word et PDF ne font pas partie du périmètre du projet.

### 1.3. Principe de pseudonymisation

La pseudonymisation repose sur la substitution des données sensibles par des identifiants artificiels appelés tokens.

Par exemple :

<table>
  <thead>
    <tr>
       <th> Donnée originale   </th>
       <th> Donnée pseudonymisée </th>
    </tr>
  </thead>
  <tbody>
    <tr>
       <td>Alice Martin</td>
       <td>[PERSON_001]</td>
    </tr>
    <tr>
       <td>alice@example.com</td>
       <td>[EMAIL_001]</td>
    </tr>
    <tr>
       <td>0612345678</td>
       <td>[PHONE_001]</td>
    </tr>
  </tbody>
</table>

Les correspondances entre les valeurs originales et les tokens sont conservées dans un coffre sécurisé, associé à une session.

Ce mécanisme permet notamment de traiter plusieurs fichiers indépendamment et de les restaurer dans un ordre différent, à condition de retrouver leurs identifiants de session respectifs.

La pseudonymisation ne constitue toutefois pas une anonymisation irréversible : les données restent réidentifiables par toute personne disposant des correspondances et des clés nécessaires.

## 2. Présentation des différents dossiers et leur utilité

L'architecture de DataAnonymizer a été organisée en plusieurs modules afin de séparer les responsabilités et de faciliter la maintenance du code.

### 2.1. core/

Contient les éléments centraux du fonctionnement de l'application.

pipeline.py` : orchestre les différentes étapes de pseudonymisation et de restauration.
config.py` : centralise les paramètres de configuration.
constants.py` : regroupe les constantes utilisées dans le projet.
exceptions.py` : définit les exceptions personnalisées.
__init__.py` : permet l'organisation du package.

### 2.2. data_handlers/

Regroupe les modules responsables de la lecture, de la manipulation et de l'écriture des données.

dataframe_handler.py : gère les DataFrames Pandas.
csv_handler.py : traite les fichiers CSV.
excel_handler.py : traite les fichiers Excel.
json_handler.py : traite les fichiers JSON.
format_detector.py : identifie le format des données.
data_validator.py : vérifie la validité des données.
metadata_handler.py : gère les métadonnées nécessaires à l'identification des sessions.

### 2.3. detection/

Contient les mécanismes de détection et de classification des données sensibles.

`sensitive_detector.py` : coordonne la détection des informations sensibles.
`data_classifier.py` : classe les données selon leur nature.
`column_analyzer.py` : analyse les colonnes des tableaux.
`pattern_detector.py` : recherche des motifs sensibles tels que les emails et numéros de téléphone.
`risk_analyzer.py` : évalue le niveau de risque associé aux données détectées.

### 2.4. protection/

Regroupe les différentes méthodes de protection des données.

`tokenizer.py` : remplace les valeurs sensibles par des tokens.
`masking.py` : masque partiellement certaines informations.
`generalization.py` : réduit la précision de certaines données.
`suppression.py` : permet de supprimer des informations sensibles.
`protection_policy.py` : définit les règles et les méthodes de protection à appliquer.

### 2.5. security/

Regroupe les mécanismes destinés à sécuriser les correspondances et les informations sensibles.

`encryption.py` : chiffre les données sensibles.
`decryption.py` : déchiffre les données autorisées.
`key_manager.py` : gère les clés cryptographiques.
`token_vault.py` : conserve les correspondances entre les données originales et les tokens.
`integrity.py` : vérifie l'intégrité des données.
`access_control.py` : encadre l'accès aux ressources sensibles.

### 2.6. sessions/

Permet de gérer les sessions de pseudonymisation.

`session_manager.py` : coordonne la création et la récupération des sessions.
`session_registry.py` : conserve les informations relatives aux sessions.
`session_identifier.py` : génère et valide les identifiants de session.
`session_validator.py` : vérifie les informations des sessions.
`session_metadata.py` : gère les métadonnées associées aux sessions.

Chaque session doit permettre de retrouver les correspondances nécessaires à la restauration des fichiers qui lui sont associés.

### 2.7. restoration/

Regroupe les modules chargés de retrouver les valeurs originales.

`deanonymizer.py` : remplace les tokens par leurs valeurs originales.
`token_validator.py` : vérifie les tokens présents dans les données.
`token_matcher.py` : recherche les correspondances entre les tokens et le coffre.
`integrity_checker.py` : contrôle la cohérence des données restaurées.
`restoration_engine.py` : orchestre le processus de restauration.

### 2.8. validation/

Contient les mécanismes de contrôle avant et après les traitements.

`file_recognizer.py` : reconnaît les fichiers pris en charge.
`metadata_validator.py` : vérifie les métadonnées.
`token_consistency.py` : contrôle la cohérence des tokens.
`restoration_validator.py` : vérifie les conditions nécessaires à la restauration.

### 2.9. storage/

Contient les espaces de stockage locaux du projet.

sessions/ : conserve les informations et données associées aux sessions.
keys/ : accueille les éléments nécessaires à la gestion des clés.
temporary/ : accueille les fichiers temporaires générés pendant les traitements.

Ces espaces doivent être protégés et exclus du dépôt Git lorsqu'ils contiennent des données sensibles.

### 2.10. tests/

Regroupe les tests unitaires et fonctionnels destinés à vérifier le comportement des différents modules.

Les tests couvrent notamment :

La manipulation des DataFrames.
La lecture et l'écriture des fichiers.
La détection des informations sensibles.
La tokenisation et les méthodes de protection.
Le chiffrement et l'intégrité.
La gestion des sessions.
La reconnaissance des fichiers.
La restauration des données.

## 3. Utilisation du projet
### 3.1. Prérequis

Pour utiliser le projet, les éléments suivants sont nécessaires :

Python 3.10 ou supérieur.
pip pour l'installation des dépendances.
Windows, Linux ou macOS.
Un terminal permettant d'exécuter des commandes Python.

Les dépendances Python sont regroupées dans le fichier requirements.txt.

### 3.2. Installation

Cloner le dépôt :

bash
`git clone https://github.com/VOTRE-UTILISATEUR/DataAnonymizer.git`


Accéder au dossier :

bash
`cd DataAnonymizer`


Créer un environnement virtuel :

bash
`python -m venv venv`


Activer l'environnement virtuel sous Windows PowerShell :

powershell
`.\venv\Scripts\Activate.ps1`


Installer les dépendances :

bash
`pip install -r requirements.txt`

### 3.3. Lancement de l'application

Le fichier main.py constitue le point d'entrée prévu pour l'utilisation du programme.

Lancement :

bash
`python main.py`


Il est prévu que l'application propose une interface CLI permettant d'accéder aux différentes fonctionnalités :

Pseudonymisation d'un fichier.
Restauration d'un fichier.
Analyse des données.
Consultation des formats pris en charge.
Gestion des sessions.
Vérifications de sécurité.

### 3.4. Processus de pseudonymisation

Le processus prévu est le suivant :

Sélectionner un fichier CSV, Excel ou JSON.
Identifier automatiquement son format.
Charger les données.
Détecter les informations sensibles.
Déterminer les méthodes de protection adaptées.
Remplacer les valeurs concernées par des tokens.
Enregistrer les correspondances dans le coffre sécurisé.
Associer le traitement à une session.
Exporter le fichier pseudonymisé.

Le fichier obtenu peut ensuite être transmis manuellement à un outil d'intelligence artificielle.

### 3.5. Processus de restauration

Après traitement du fichier par une intelligence artificielle :

Récupérer le fichier traité.
Le charger dans DataAnonymizer.
Identifier la session à partir des métadonnées intégrées.
Vérifier la cohérence des tokens.
Récupérer les correspondances dans le coffre sécurisé.
Restaurer les valeurs originales.
Vérifier l'intégrité du résultat.
Exporter le fichier restauré.

Le système est conçu pour permettre la restauration de plusieurs fichiers dans un ordre différent de celui de leur pseudonymisation, sous réserve de la conservation des sessions et de leurs correspondances.

### 3.6. Lancement des tests

Pour exécuter les tests :

bash
`pytest -v`


Pour obtenir un rapport de couverture :

bash
`pytest --cov=. --cov-report=term-missing`


Remarque importante : les fonctionnalités et commandes décrites dans cette section correspondent aux objectifs et au fonctionnement prévus du projet. Elles ne doivent pas être considérées comme toutes opérationnelles ou validées à ce stade.

## 4. Conclusion : requis, état du projet et perspectives
### 4.1. Éléments nécessaires au fonctionnement

Le fonctionnement complet de DataAnonymizer nécessite :

Une installation Python compatible.
L'installation des dépendances de requirements.txt.
Une initialisation sécurisée des clés cryptographiques.
Un accès fonctionnel aux espaces de stockage.
Une implémentation cohérente des différents modules.
Une validation complète des opérations de pseudonymisation et de restauration.

### 4.2. État du développement

DataAnonymizer est un projet personnel dont le développement a permis de concevoir une architecture modulaire consacrée à la pseudonymisation et à la restauration de données structurées.

L'ensemble des modules et des fonctionnalités envisagés a été organisé dans une architecture Python, avec une attention particulière portée à la gestion des tokens, au chiffrement, à l'intégrité et aux sessions.

Cependant, le projet n'a pas atteint un stade de finalisation permettant de garantir le fonctionnement complet de l'ensemble de ses composants.

Il doit donc être considéré comme un projet inachevé, mis à disposition à des fins de consultation, d'étude et de reprise éventuelle.

### 4.3. Mot de fin

Ce projet ne fera pas l'objet de développements supplémentaires de ma part.

Sa réalisation complète demanderait un investissement conséquent en temps, en recherches et en heures de développement, dépassant le cadre que je souhaitais consacrer à ce projet personnel. Au-delà de son intérêt technique et pédagogique initial, DataAnonymizer représente également un travail qui nécessiterait une véritable démarche de développement professionnel et une perspective commerciale pour justifier un tel investissement.

J'ai donc choisi de m'arrêter à cette étape et de partager le travail réalisé sur GitHub, sans poursuivre son évolution.

DataAnonymizer reste ainsi une base de travail inachevée, que d'autres pourront consulter, étudier ou éventuellement reprendre pour aller plus loin.