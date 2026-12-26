# Bonus03 — `cic`

## Cible
Daemon `cic` (`cic.service`, Type=forking) lancé en **flagbonus03**, qui surveille le spool
**`/var/spool/cic`** via **inotify**.
Le spool est `drwxrwsr-x flagbonus03 cic_grp` → **setgid** + **écrivable par le groupe** ; et **bonus03 ∈ cic_grp**,
donc tu peux y **déposer des fichiers**.

## Vulnérabilité
Daemon privilégié qui **fait confiance à un fichier déposé dans un répertoire écrivable par ton groupe**.
Sur un évènement inotify, il traite un fichier précis et l'une de ses actions **recopie son propre secret**
(`/home/flagbonus03/.flag`) vers un emplacement **prévisible et world-readable** (`/tmp/cic_report`).

## Découverte
- `find / -user flagbonus03` → service, cgroup, spool `/var/spool/cic`, binaire.
- `systemctl cat cic` → « inotify spool daemon », User=flagbonus03.
- `ls -la /var/spool` → spool `drwxrwsr-x flagbonus03:cic_grp` (setgid, group-writable) ; `id` → tu es dans `cic_grp`.
- Binaire `cic` = `0750 flagbonus03` → **illisible/inexécutable en bonus03** (`others ---`).
  → pour trouver les valeurs magiques, **extraire le binaire** (même méthode que bonus01 : dump VDI
  ou shell root GRUB) puis `strings`/reverse.
- Les 3 valeurs trouvées dans le binaire :
  - nom de fichier attendu : **`delivery.json`** (tout autre nom est ignoré) ;
  - déclencheur : le mot **`report`** dans le contenu (simple match de sous-chaîne) ;
  - sortie : **`/tmp/cic_report`** (pas dans le spool — d'où l'impression que « rien ne se passe » si on surveille le spool).
- Fausse piste : le log `/var/log/juanita`… non — ici c'est `/var/log/cic` illisible, mais la sortie
  utile est `/tmp/cic_report`, pas le log.

## Exploitation
Déposer un `delivery.json` contenant l'action `report`, attendre le traitement, lire la sortie :
```bash
echo '{"action":"report"}' > /var/spool/cic/delivery.json
sleep 2
cat /tmp/cic_report

```
