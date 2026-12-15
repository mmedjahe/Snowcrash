# level00 — hiro

## Cible
/opt/snowcrash/level00/hiro  (-rwsr-x--- flag00 level00, setuid flag00)

## Analyse
`hiro` est un faux "restricted shell" : il simule des commandes (id, whoami,
uname, help...) via des réponses codées en dur, et `main` ne fait que du
contrôle d'accès (uid/gid/terminal/policy). Aucune vérification de mot de
passe dans le code, aucune transformation du secret.

Le mot de passe est stocké EN CLAIR dans une section custom `flag_data`
(créée via __attribute__((section("flagdata")))). Le code ne la lit jamais
=> donnée morte, non chiffrée => dumpable directement.

## Extraction
    strings hiro            # -> on voit qu'il existe une section "flagdata"
    objdump -s -j flagdata hiro
    -> f2av5il02puano7naaf6adaf3a