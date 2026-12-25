#!/bin/bash
# lance Blender dans un profil isole, 2 fils, priorite basse, sans execution automatique
export BLENDER_USER_RESOURCES=work_human/blender_user
exec nice -n 10 ./blender-5.3.1-linux-x64/blender --background --disable-autoexec --offline-mode -t 2 "$@"
