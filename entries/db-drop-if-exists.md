# DROP IF EXISTS

Simplifier les scripts rejouables en évitant une erreur si l’objet à supprimer est absent.

**IBM i 7.3 TR9 / 7.4 TR3 · 2020** · IBM i 7.3, 7.4, 7.5, 7.6

## Avant

~~~sql
DROP TABLE QTEMP.TEST;
-- Gérer explicitement SQL0204 si absente.
~~~

## Maintenant

~~~sql
DROP TABLE IF EXISTS QTEMP.TEST;
~~~

## Prérequis

- 7.3 : groupe Db2 SF99703 niveau 22 (livraison TR9).
- 7.4 : groupe Db2 SF99704 niveau 10 (livraison TR3).
- 7.5 et 7.6 : fonctionnalité héritée.
- Exemple destructif : utiliser uniquement une table de test.

[Source IBM](https://www.ibm.com/support/pages/node/6250925)

[Volubis – Pause-café n° 86](https://www.volubis.fr/Pausecaf/PAUSECAF86.html)
