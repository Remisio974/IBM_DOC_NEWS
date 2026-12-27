# Type BOOLEAN en SQL

Enregistrer et interroger des valeurs logiques sans convention O/N.

**Base 7.5 · 2022** · IBM i 7.5, 7.6

## Avant

~~~sql
CREATE TABLE TEST_FLAG (ACTIF CHAR(1));
SELECT * FROM TEST_FLAG WHERE ACTIF = 'O';
~~~

## Maintenant

~~~sql
CREATE TABLE TEST_FLAG (ACTIF BOOLEAN);
SELECT * FROM TEST_FLAG WHERE ACTIF IS TRUE;
~~~

## Prérequis

- IBM i 7.5 : groupe Db2 SF99950 niveau 1 pour la livraison initiale.
- IBM i 7.6 : fonction incluse dans la version ; vérifier les correctifs en vigueur.

[Source IBM](https://www.ibm.com/support/pages/ibm-i-75-base-enhancements)
