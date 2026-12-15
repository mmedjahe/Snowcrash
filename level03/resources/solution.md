# level03 — burbclave (CMake execute_process)

## Cible
Un projet CMake dans `/var/lib/burbclave/staging` est exécuté par un job flag03
(lance `cmake`). Le `CMakeLists.txt` **inclut** un fichier `build.cmake` : c'est
ce fichier qui est évalué à la configuration, et c'est le point d'injection.

## Vulnérabilité
CMake peut lancer des commandes arbitraires via `execute_process(...)`, évalué
dès la configuration. Le `build.cmake` est modifiable par level03 et il est
exécuté par flag03 → la commande injectée s'exécute avec les droits de flag03.

## Découverte
    find / -group burbclave 2>/dev/null    # localise les fichiers du groupe burbclave
    cat /var/lib/burbclave/staging/CMakeLists.txt
    # le CMakeLists inclut build.cmake -> c'est ce fichier qui est reellement traite

## Exploitation
Injecter un `execute_process` dans `build.cmake` qui lit le secret de flag03 et
écrit le résultat dans un fichier lisible par level03