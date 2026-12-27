# %MAXARR et %MINARR : indice des extrêmes

Trouver directement l’indice de la première valeur minimale ou maximale.

**Automne 2021** · IBM i 7.3, 7.4, 7.5, 7.6

## Avant

~~~rpg
idx = 1;
for i = 2 to %elem(qte);
  if qte(i) > qte(idx);
    idx = i;
  endif;
endfor;
~~~

## Maintenant

~~~rpg
idx = %maxarr(qte);
maxQte = qte(idx);
~~~

## Prérequis

- Compilateur 7.3 : SI77165
- Compilateur 7.4 : SI77166
- Compilation 7.4 vers 7.3 : SI77167
- 7.5 et 7.6 : fonctionnalité héritée ; vérifier les correctifs en vigueur.

[Source IBM](https://www.ibm.com/support/pages/rpg-cafe-fall-2021-new-built-functions-maxarr-and-minarr)
