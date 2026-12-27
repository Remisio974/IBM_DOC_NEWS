# Initialiser un tableau avec INZ(*LIST)

Déclarer les valeurs et déduire le nombre d’éléments sans affectations successives.

**Automne 2026** · IBM i 7.5, 7.6

## Avant

~~~rpg
dcl-s ag char(3) dim(2);
ag(1) = 'MTB';
ag(2) = 'BOB';
~~~

## Maintenant

~~~rpg
dcl-s ag char(3) dim(*inz)
      inz(*list : 'MTB' : 'BOB');
~~~

## Prérequis

- Compilateur 7.5 : 5770WDS SJ12272
- Compilateur 7.6 : 5770WDS SJ12324
- Compilation en 7.6 avec TGTRLS(V7R5M0) : SJ12341
- Exécution : aucun PTF distinct indiqué dans cette fiche IBM.

[Source IBM](https://www.ibm.com/support/pages/fall-2026-initialize-array-list-values)
