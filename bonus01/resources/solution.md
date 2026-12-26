# Bonus01 — `ng`

## Cible
Daemon `ng` lancé par systemd en tant que **flagbonus01**
(`/etc/systemd/system/ng.service`, `ExecStart=/opt/snowcrash/bonus01/ng`, `UMask=0000`).
Il crée un canal en mémoire partagée **world-writable** : `/dev/shm/ng_channel` (64 octets, `0666`).

## Vulnérabilité
Daemon à mémoire partagée qui **fait confiance à une constante magique** au lieu d'authentifier le pair.
Il scrute le canal ; dès qu'il y trouve la bonne valeur de déclenchement, il **recopie son secret**
(lisible uniquement par flagbonus01) **dans le canal world-readable** → fuite de secret via une IPC publique.

## Découverte
- `find / -user flagbonus01` / `-group flagbonus01` → service, `ng_channel`, binaire.
- `systemctl cat ng` → Type=forking, User=flagbonus01, UMask=0000, aucun argument.
- Binaire `0750 flagbonus01` → illisible/inexécutable en bonus01.
- Observation : le daemon **dort** (State S), ne réagit à aucune écriture d'octets au hasard, ne broadcast rien de lui-même.
- La **valeur de déclenchement** ne vit que dans le binaire → il faut le **reverser**.

### Récupérer le binaire (il est illisible en VM)
Le binaire étant `0750 flagbonus01` (`others ---`), on ne peut ni le lire ni l'exécuter en bonus01.
On le sort **en contournant la sécurité du guest** — les permissions Unix ne sont appliquées que par le
noyau **qui tourne** ; lues depuis l'extérieur, les métadonnées d'inode ne bloquent plus. Deux voies :

- **Image disque (VDI)** : VM éteinte, côté hôte
  `VBoxManage clonemedium disk snowcrash.vdi ng.raw --format RAW`, puis monter la raw
  (loop-mount / `guestmount`, ou via WSL sur un hôte Windows) et copier `/opt/snowcrash/bonus01/ng`.
- **Shell root via GRUB** : au boot, éditer l'entrée noyau (`e`), ajouter `init=/bin/bash`,
  copier le binaire vers un endroit lisible (`cp … /home/bonus01/ng.bin; chmod 644`), rebooter.

Puis `objdump -d` / `strings` **sur la copie** → on trouve la constante magique `0x13370042`.

> **Discipline :** la VDI/le root servent **uniquement à lire le binaire** (matériel du challenge).
> Le **flag**, lui, doit sortir du **daemon vivant** via l'exploit — pas lu directement sur le disque,
> sinon le niveau ne veut plus rien dire.

## Exploitation
Écrire le **uint32 `0x13370042`** à l'**offset 0** du canal, puis lire le secret recopié (vers l'offset 12).
Ouverture **sans `O_CREAT`** (sinon `fs.protected_regular` bloque l'écriture d'un fichier d'autrui dans `/dev/shm` sticky).

Puis surveiller / lire le canal :
```bash
xxd /dev/shm/ng_channel        # le secret apparait en ASCII a partir de l'offset 12
```