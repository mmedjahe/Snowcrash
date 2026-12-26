# Bonus04 — `juanita`

## Cible
Script `/opt/snowcrash/bonus04/juanita.py`, exécuté par un **timer systemd** (`juanita.timer`,
`OnUnitActiveSec=60s` → toutes les 60 s) via `juanita.service` en **User=flagbonus04**.
Le script lit `/etc/juanita/config.yaml`, le valide, puis exécute la commande `services.executor.command`.

## Vulnérabilité
Injection de commande : `_run_with_retry` fait **`subprocess.run(command, shell=True)`** avec
`command` **venu de la config**. Et `/etc/juanita/config.yaml` est **écrivable par bonus04**.
→ Tu mets ta propre commande shell dans `executor.command`, et le timer l'exécute **en flagbonus04**.
(`yaml.safe_load` ferme la voie « injection d'objet YAML » : la faille est la commande, pas le parsing.)

**Leurres** du niveau :
- le commentaire « *Group bonus04 may update this section* » sur `zone_policy` → te pousse à ne toucher
  qu'une section **jamais lue** par le script. Ignore-le, édite directement `executor.command`.
- le log `/var/log/juanita/` est **illisible** pour toi → ne compte pas dessus pour récupérer la sortie.

## Découverte
- `cat juanita.py` (lisible, pas d'extraction) → voit `subprocess.run(command, shell=True)`.
- `systemctl cat juanita.timer` / `juanita.service` → oneshot, User=flagbonus04, relance toutes les 60 s.
- `ls -la /etc/juanita/config.yaml` → **écrivable par bonus04**.
- `_validate_config` exige à la racine `metadata`, `services`, `defaults`, et `services.executor.command`
  non vide → la config fournie **passe déjà tous les tests**, donc il suffit de **remplacer la ligne `command`**.

## Exploitation
Dans `/etc/juanita/config.yaml`, remplacer la valeur de `services.executor.command` par une commande qui
recopie le flag vers un endroit **que tu peux lire** (la sortie ne revient pas dans le shell) :
```yaml
  executor:
    command: "cat /home/flagbonus04/.flag > /tmp/out.txt"
```
Puis attendre le prochain tick (≤ 60 s) et lire :
```bash
cat /tmp/out.txt
