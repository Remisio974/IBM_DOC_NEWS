# %SPLIT, %LOWER et %UPPER

Découper un texte et convertir sa casse avec des fonctions intégrées.

**Printemps 2021** · IBM i 7.3, 7.4, 7.5, 7.6

## Avant

~~~rpg
maj = %xlate('abcdefghijklmnopqrstuvwxyz' :
             'ABCDEFGHIJKLMNOPQRSTUVWXYZ' : texte);
~~~

## Maintenant

~~~rpg
maj = %upper(texte);
min = %lower(texte);
mots = %split(texte : ',');
~~~

## Prérequis

- 7.3 : compilateur SI76100 ; runtime SI76098
- 7.4 : compilateur SI76101 ; runtime SI76099
- Compilation 7.4 vers 7.3 : SI76109
- Les PTF runtime s’appliquent à chaque partition d’exécution 7.3/7.4.

[Source IBM](https://www.ibm.com/support/pages/rpg-cafe-new-built-ins-lower-upper-and-split)
