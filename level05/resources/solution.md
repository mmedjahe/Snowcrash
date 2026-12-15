# level05 — metaverse

## Cible
Un service systemd exécute un module WebAssembly `metaverse.wasm`
(dans `/opt/snowcrash/level05/`) en tant que flag05. Le service le lance
avec `--dir`, donc le module a un accès au système de fichiers.

## Vulnérabilité
`metaverse.wasm` est écrivable par level05, et il est exécuté avec les droits
de flag05 + un accès fichier (`--dir`). On remplace donc le module par le
nôtre : il lit le secret de flag05 et le recopie dans un fichier lisible par
level05.

## Découverte
    ls -l /opt/snowcrash/level05/     # metaverse.wasm écrivable par level05
    systemctl cat <service>           # le service lance le module en flag05 avec --dir

## Exploitation
Payload (source `metaverse.c`, module `metaverse.wat`) :
open `/home/flag05/.flag` -> read -> open `/tmp/metaverse.txt` (create|append) -> write.

    # la VM n'a pas de compilateur C->wasm, mais elle a wat2wasm :
    wat2wasm metaverse.wat -o /opt/snowcrash/level05/metaverse.wasm

    # le service rejoue le module en flag05, puis :
    cat /tmp/metaverse.txt
