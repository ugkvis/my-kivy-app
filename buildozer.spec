[app]

# Название и домен пакета
title = LoginApp
package.name = loginapp
package.domain = org.test

# Исходники
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf
source.exclude_exts = spec,txt
source.exclude_dirs = tests, bin, .git, __pycache__

# Версия
version = 1.0

# Зависимости — пины Python обязательны, иначе p4a тянет свежий
# CPython 3.14, с которым Kivy 2.3.0 не компилируется
requirements = python3==3.11.13,hostpython3==3.11.13,kivy==2.3.0,kivymd==1.2.0,pillow

# Все опции p4a.* ОБЯЗАНЫ быть в [app], а не в [buildozer]
p4a.python_version = 3.11
p4a.branch = master

# --- НАСТРОЙКИ ANDROID ---
orientation = portrait
fullscreen = 0

android.permissions = INTERNET

android.api = 33
android.minapi = 24
android.ndk = 25c
android.ndk_api = 24

android.archs = arm64-v8a

android.accept_sdk_license = True
android.skip_update = True

[buildozer]
log_level = 2
warn_on_root = 1
pypi_mirror = https://pypi.tuna.tsinghua.edu.cn/simple
