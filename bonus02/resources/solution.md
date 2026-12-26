# Bonus02 — `mafia`

## Cible
Binaire `/opt/snowcrash/bonus02/mafia`, owner **flagbonus02**, groupe **bonus02_grp**, perms `-rwxr-x---`.
**Pas setuid.** Mais il porte une **file capability** : `cap_dac_read_search=ep`.

## Vulnérabilité
`mafia` est un `cat` sans aucun contrôle de chemin : il ouvre le fichier donné en `argv[1]` et en
recrache le contenu. La capability **`cap_dac_read_search`** lui fait **sauter les vérifications DAC de
lecture et de traversée** → il peut lire **n'importe quel fichier**, même ceux interdits à l'appelant.
`=ep` = capability **e**ffective + **p**ermitted (active dès le lancement).
→ Donner `cap_dac_*` à un outil qui ouvre un **chemin fourni par l'appelant** = lecture arbitraire pour
quiconque peut l'exécuter. (Le process garde l'euid bonus02, mais la *capability* suffit : c'est elle que
le noyau teste, pas l'uid.)

## Découverte
- `ls -la` → `-rwxr-x--- flagbonus02 bonus02_grp`, **pas de `s`** → ce n'est donc pas un simple setuid-cat,
  et le lancer donne par défaut tes propres droits (inutile tel quel).
- On est **dans `bonus02_grp`** → le `r-x` du groupe permet de **lire ET exécuter** `mafia` directement
  (pas besoin d'extraire le binaire, contrairement à bonus01/03).
- `objdump -d mafia` → `main` = `open(argv[1], O_RDONLY)` **sans filtre**, puis boucle
  `read(4096)` / `write(1, …)` jusqu'à EOF → un `cat`.
- `getcap mafia` → **`cap_dac_read_search=ep`** : voilà d'où vient le pouvoir.
- Confirmation : `cat /home/flagbonus02/.flag` → refusé ; `./mafia /home/flagbonus02/.flag` → passe.

## Exploitation
```bash
./mafia /home/flagbonus02/.flag
```
La capability fait sauter le contrôle de permission → le flag s'affiche.
