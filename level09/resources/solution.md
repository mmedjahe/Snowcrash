# level09 — da5id

## Cible
`da5id` : exécutable **setuid** (tourne en flag09), **PIE**, **non strippé**.
Il prend un unique argument : `./da5id <token>`.

## Analyse
En désassemblant `main`, on voit un long pipeline de contrôles sur l'argument :
- `argc == 2` ; un faux rate-limit (décoratif) ;
- longueur comprise entre 4 et 128 ;
- copie « nettoyée » (suppression des espaces/CR/LF) ;
- vérification que tous les caractères sont imprimables (via la table `ctype`) ;
- comptage de fréquence des octets (`count[256]`) ;
- calcul de l'**entropie de Shannon** (log / ln2) ;
- une **empreinte** type MurmurHash (constantes 0x9e3779b9, 0xc2b2ae35) ;
- contrôles de composition (au moins une lettre/majuscule/minuscule, ≥ 4
  caractères distincts, premier caractère non chiffre) ;
- un **seuil d'entropie** ;
- une transformation **XOR 0x5a** de l'entrée.

**Tout ça est du bruit.** La vraie décision se joue sur une **comparaison de
12 octets** entre l'entrée (après le XOR) et une chaîne **codée en dur**,
le symbole `secret.0` rangé dans `.rodata`. Donc inutile de reproduire
l'entropie ou le hash : il suffit de **lire `secret.0`**.

## Découverte
Le binaire étant non strippé, le désassemblage annote l'accès à `secret.0`
avec son adresse. On dumpe alors la section de données :

    objdump -d da5id              # reverse de main -> comparaison 12 octets vs secret.0
    objdump -s -j .rodata da5id   # dump hexa+ASCII de .rodata
    # l'annotation '# 2138 <secret.0>' donne l'offset -> on lit les 12 octets a cette adresse
    # colonne ASCII -> "Iheartpwnage"

(Comme `secret.0` est référencé en rip-relatif, c'est une donnée statique
présente en clair dans le binaire : le dump la révèle directement.)

## Exploitation
    ./da5id Iheartpwnage

Le programme valide la comparaison 12 octets et, tournant en flag09, délivre le flag.
