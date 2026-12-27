# IBM_DOC_NEWS — catalogue public Doc IBM i
Ce dépôt ne contient que les fiches techniques publiques, leur index et le suivi des sources IBM et Volubis. Aucun code de l'application privée, profil, note personnelle ou historique de consultation.
L'application lit sans authentification `index.json` et télécharge uniquement les entrées JSON nouvelles ou révisées ; les fichiers Markdown sont lisibles sur GitHub.

## Publication
1. Examiner les suggestions dans `review/candidates.json` (non publiées), vérifier les exemples, les versions et les PTF dans les sources IBM.
2. Ajouter un fichier `entries/<id>.json` en utilisant une fiche existante comme modèle. Conserver l'identifiant sur les corrections, incrémenter `revision`, actualiser `updatedAt`. `date` et `publishedAt` ont une précision mensuelle ; `period` est le libellé de la saison. `updatedAt` est la date de révision.
3. Exécuter `python3 scripts/publish.py` puis `python3 scripts/publish.py --check`. Le script génère les Markdown et le manifeste versionné (SHA-256).
4. Publier les entrées et l'index dans le même commit sur main, après revue. Ne pas supprimer d'identifiants (catalogue additif en 1.7).

## Veille
Le workflow GitHub Actions quotidien détecte les changements et liens des quatre sources IBM et de [Pause-café (Volubis)](https://volubis.fr/pausecafe.html), conserve les empreintes antérieures en cas d'erreur et prépare des candidats JSON à relire. Il ne traduit ni n'invente les exemples ou les prérequis, et ne modifie jamais le catalogue publié. L'heure du planificateur est 05 h 15 UTC, susceptible de décalage. Le premier passage établit une référence. Les variantes de contenu HTML peuvent créer des candidats à écarter. La publication éditoriale reste manuelle. Les six éditions de Pause-café les plus récentes liées depuis la page d’index sont également surveillées, même si l’index ne change pas. Les articles Volubis servent de piste technique : croiser les informations avec IBM, éviter les doublons, rédiger des exemples originaux et citer Volubis dans le champ facultatif `references`. La source principale IBM reste requise pour la compatibilité avec l’APK 1.7 ; les références complémentaires sont rendues dans les fiches Markdown publiques.
