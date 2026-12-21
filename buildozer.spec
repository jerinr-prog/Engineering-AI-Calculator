[app]
title = Engineering AI Calculator
package.name = engineeringaicalculator
package.domain = com.example
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,txt
version = 0.2.1
requirements = python3==3.11.9,hostpython3==3.11.9,kivy==2.3.1,sympy
orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 23
android.ndk = 25b
android.archs = arm64-v8a
android.accept_sdk_license = True
android.skip_update = True

[buildozer]
log_level = 2
warn_on_root = 1
