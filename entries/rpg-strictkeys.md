# EXPROPTS(*STRICTKEYS)

Détecter à la compilation certaines incompatibilités de longueur des clés de recherche.

**Printemps 2021** · IBM i 7.3, 7.4, 7.5, 7.6

## Avant

~~~rpg
chain (codeArticle : agence) ARTICLES;
~~~

## Maintenant

~~~rpg
ctl-opt expropts(*strictkeys);
// ... déclarations ...
chain (codeArticle : agence) ARTICLES;
~~~

## Prérequis

- Compilateur 7.3 : SI76100
- Compilateur 7.4 : SI76101
- Compilation 7.4 vers 7.3 : SI76109
- 7.5 et 7.6 : fonctionnalité héritée.

[Source IBM](https://www.ibm.com/support/pages/rpg-cafe-option-stricter-rules-keys)
