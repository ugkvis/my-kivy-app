[app]
title = LoginApp
package.name = loginapp
package.domain = org.test
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,ttf
version = 1.0

# Проверенная связка: Kivy 2.3.0 + KivyMD 1.2.0 + Pillow
requirements = python3,kivy==2.3.0,kivymd==1.2.0,pillow

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 33
android.minapi = 24

# python-for-android требует NDK 25+[reference:2]
android.ndk = 25b
android.ndk_api = 24
android.archs = arm64-v8a

android.accept_sdk_license = True
android.skip_update = True

[buildozer]
log_level = 2
warn_on_root = 1
pypi_mirror = https://pypi.tuna.tsinghua.edu.cn/simple
p4a.branch = master