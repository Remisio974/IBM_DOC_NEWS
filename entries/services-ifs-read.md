# QSYS2.IFS_READ : lire un fichier IFS en SQL

Lire les lignes d’un fichier stream de l’IFS directement dans une requête SQL, sans devoir passer par une commande QShell ou une API de lecture.

**IBM i 7.3 TR9 / 7.4 TR3 · 2020** · IBM i 7.3, 7.4, 7.5, 7.6

## Avant

~~~sql
-- Dans QShell, en dehors de SQL :
-- cat /tmp/docibmi-test.txt
~~~

## Maintenant

~~~sql
SELECT LINE_NUMBER, LINE
  FROM TABLE(QSYS2.IFS_READ(
    PATH_NAME => '/tmp/docibmi-test.txt')) AS T
  ORDER BY LINE_NUMBER;
~~~

## Prérequis

- 7.3 : groupe Db2 SF99703 niveau 22 (TR9).
- 7.4 : groupe Db2 SF99704 niveau 10 (TR3).
- 7.5 et 7.6 : fonction incluse dans la version de base.
- Le fichier doit exister ; vérifier les droits de lecture du fichier et d’accès au chemin IFS. Exemple à exécuter sur un fichier de test.

[Source IBM](https://www.ibm.com/support/pages/ibm-i-services-sql)
