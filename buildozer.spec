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

# Зависимости.
# Пины python3 и hostpython3 ОБЯЗАТЕЛЬНЫ: без них p4a тянет свежий
# CPython 3.14, против которого не компилируется Kivy.
# KivyMD 1.0.2: версии 1.1.1+ крашатся (segfault) на части телефонов
# Samsung/One UI из-за изменений OpenGL/SDL — белый экран при старте.
requirements = python3==3.11.13,hostpython3==3.11.13,kivy==2.3.0,kivymd==1.0.2,pillow

# Все опции p4a.* держим в секции [app] — в [buildozer] они игнорируются.
p4a.python_version = 3.11
p4a.branch = master

# --- НАСТРОЙКИ ANDROID ---
orientation = portrait
fullscreen = 0

android.permissions = INTERNET

# API и NDK (проверенная связка)
android.api = 33
android.minapi = 24
android.ndk = 25c
android.ndk_api = 24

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
