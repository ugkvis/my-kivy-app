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

# Зависимости
requirements = python3,kivy==2.3.0,kivymd==1.2.0,pillow

# --- ВЕРСИЯ PYTHON ДЛЯ ANDROID-СБОРКИ ---
# Без этой строки p4a собирает свежий CPython (3.14),
# против которого не компилируется Kivy 2.3.0.
# 3.11 — стабильная версия для связки Kivy 2.3.0 + KivyMD 1.2.0.
p4a.python_version = 3.11

# --- НАСТРОЙКИ ANDROID ---
orientation = portrait
fullscreen = 0
android.permissions = INTERNET

# API и NDK (проверенная связка)
android.api = 33
android.minapi = 21
android.ndk = 25b
android.ndk_api = 21

# Архитектуры (одна, чтобы ускорить сборку)
android.archs = arm64-v8a

# Автоматически принимать лицензии
android.accept_sdk_license = True

# Не обновлять SDK/NDK самостоятельно: всё ставится заранее в workflow
android.skip_update = True

[buildozer]
log_level = 2
warn_on_root = 1
pypi_mirror = https://pypi.tuna.tsinghua.edu.cn/simple
