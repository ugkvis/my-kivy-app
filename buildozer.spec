[app]
title = LoginApp
package.name = loginapp
package.domain = org.test
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0

# Обязательно: kivy 2.3.0 + kivymd 1.2.0 + pillow
requirements = python3,kivy==2.3.0,kivymd==1.2.0,pillow

orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 24          # Рекомендуется поднять до 24
android.ndk = 25b
android.ndk_api = 24         # Должен соответствовать minapi
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.build_tools_version = 37.0.0
android.skip_update = True

[buildozer]
log_level = 2
warn_on_root = 1
pypi_mirror = https://pypi.tuna.tsinghua.edu.cn/simple