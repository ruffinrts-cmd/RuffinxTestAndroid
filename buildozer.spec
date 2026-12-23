[app]
p4a.local_recipes = ./p4a-recipes
title = RuffinxFormation Test
package.name = ruffinxtest
package.domain = org.ruffinx
source.dir = .
source.include_exts = py
version = 1.0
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
