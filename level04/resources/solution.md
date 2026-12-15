# level04 — babel

## Cible
Le service babel (script bash) regénère une config en passant un template m4
par `m4` :
`/var/lib/babel/templates/template.m4` -> `m4` -> `/var/lib/babel/output.conf`.
Le script est exécuté en tant que flag04.

## Vulnérabilité
m4 n'est pas un simple chercher-remplacer : il peut exécuter des commandes
shell via le builtin `esyscmd`, dont la sortie est **substituée dans la sortie
de m4**. Le template traité par `m4` est modifiable par level04, et `m4` est
lancé par le service en tant que flag04. En injectant un `esyscmd` dans le
template, la commande s'exécute avec les droits de flag04, et son résultat
atterrit dans `output.conf`.

## Découverte
    cat /var/lib/babel/templates/template.m4   # template m4 traite par le service
    cat <script_babel>                         # etape clef : m4 "$TEMPLATE" > output.conf
    # le service lance m4 en tant que flag04

## Exploitation
Injecter un `esyscmd` qui lit le secret de flag04 dans le template : sa sortie
est inseree dans `output.conf`. Puis lire `output.conf` apres passage du service.

    # dans template.m4 :
    esyscmd(`cat /home/flag04/.flag')

    # apres regeneration par le service :
    cat /var/lib/babel/output.conf
