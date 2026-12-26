# Bonus05 — `rife`

## Cible
Binaire `/opt/snowcrash/bonus05/rife` qui porte la capability **`cap_sys_module=ep`** (= charger un module
noyau). `load_rife.sh` montre qu'il prend le **chemin du `.ko` en argument** : `exec rife "$1"` (via `finit_module`).

## Vulnérabilité
`rife` charge un module noyau **dont tu choisis le chemin** — donc **ton** `.ko**. Toi (bonus05) tu n'as pas
`cap_sys_module`, mais `rife` l'a : tu **empruntes sa clearance**. Ton code tourne alors en **ring 0**, et tu
peux lire le flag en contournant les permissions. → Faille : un binaire capable de charger un module depuis
un chemin **fourni par l'appelant**.

## Découverte
- `getcap -r /` (déjà vu en bonus02) → `/opt/snowcrash/bonus05/rife cap_sys_module=ep`.
- `rife_template.c` fourni (squelette de module) + `load_rife.sh` → `rife <module.ko>`.
- Le binaire `rife` lui-même n'a pas besoin d'être reversé : il suffit de savoir qu'il **charge le `.ko`
  qu'on lui passe**.

## Exploitation
Écrire un **module minimal** dont la fonction `init` lit le flag et le recopie vers un fichier world-readable,
puis le faire charger par `rife`.

Compiler **contre le noyau courant** (vermagic), charger via `rife`, lire :
```bash
make -C /lib/modules/$(uname -r)/build M=$(pwd) modules
/opt/snowcrash/bonus05/rife ./rife.ko        # ou ./load_rife.sh ./rife.ko
cat /tmp/brr.txt
```

## Pièges rencontrés (les leçons)
- **Ring 0 ≠ bypass des permissions.** Le VFS vérifie le DAC avec les creds de `current` (= le process rife,
  uid bonus05). Sans `override_creds`, `filp_open` du flag → EACCES. D'où `override_creds(prepare_kernel_cred(...))`.
- **`prepare_kernel_cred(NULL)` renvoie `NULL` sur noyau 6.8** → `override_creds(NULL)` plantait (« Killed »).
  Fix : `prepare_kernel_cred(&init_task)` (copie les creds root de la tâche init).
- **Nom de module unique** : un module déjà chargé du même nom → `finit_module: File exists` (EEXIST), et pas
  de `rmmod` possible (pas la cap). Renommer le `.ko`. (Astuce : faire renvoyer une erreur à `init` pour que le
  module ne reste pas résident → rejouable.)
- **Pas de gros buffer sur la pile noyau** (elle fait ~16 Ko). `buf[4096]` → warning « frame size » + risque de
  stack overflow → `Killed`. Un petit `buf[128]` suffit (le flag est minuscule).
- Sortie via **fichier** (`/tmp/brr.txt`, 0644), pas via stdout : un module n'a pas de terminal (`printk`→`dmesg`,
  souvent restreint).

## Flag
```
7oa2eihe3ohohzee5gob2aing
```