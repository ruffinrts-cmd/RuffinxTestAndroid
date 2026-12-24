[app]
p4a.local_recipes = ./p4a-recipes
title = Ruffinx Academie Culinaire
icon.filename = assets/icon.png
package.name = ruffinxformation
package.domain = org.ruffinx
source.dir = .
source.exclude_dirs = .git,.buildozer,bin,__pycache__,sauvegardes,sauvegarde_apk,apk_recup,apk_ruffinx,RuffinxFormation-APK,backups
source.include_exts = py,db,sqlite,png,jpg,jpeg,webp,bmp,ttf,otf,wav,ogg,mp3,json,txt,csv
version = 1.1
android.numeric_version = 1024101
requirements = python3,pygame
orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 24
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
