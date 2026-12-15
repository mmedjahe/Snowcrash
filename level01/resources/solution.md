# level01 — gargoyle

## Cible
Un daemon `gargoyle` tourne en tant que flag01, lancé par un service systemd
`gargoyle.service` (`/opt/snowcrash/level01/gargoyle`, root:root, non setuid).

## Vulnérabilité
Le secret est passé en **argument de ligne de commande** au daemon. Or les
arguments d'un process sont lisibles par n'importe quel utilisateur (via
`ps`, `/proc/<pid>/cmdline`, `systemctl status`, le fichier d'unité).
→ fuite de credential par argv.

## Découverte
    find / -user flag01 2>/dev/null        # -> /proc/727 + cgroup gargoyle.service
    systemctl status gargoyle.service      # -> ExecStart=.../gargoyle kooda7puivaav1idi4f57q8iq0

Le `systemctl status` révèle l'argument passé au daemon :
`ExecStart=/opt/snowcrash/level01/gargoyle kooda7puivaav1idi4f57q8iq0`
(le process se renomme `kworker/0:1H` pour se camoufler, mais l'argument reste
visible).

