[app]
title = Generateur de these
package.name = generateurthese
package.domain = org.these
source.dir = .
source.include_exts = py,png,jpg,md,json,txt
source.exclude_dirs = tests,sortie,.github,__pycache__
version = 2.0
requirements = python3,kivy==2.3.0,pillow,pypdf,python-docx,lxml==4.9.4,typing_extensions,android,pyjnius,openssl,certifi
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
p4a.branch = v2024.01.21
android.minapi = 24
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.enable_androidx = True

[buildozer]
log_level = 2
warn_on_root = 1
