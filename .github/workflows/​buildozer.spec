[app]
title = AutoCT Scan
package.name = autoctscan
package.domain = org.autoct

source.dir = .
source.include_exts = py,png,jpg,jpeg,json,kv,ttf

version = 0.1.0

requirements = python3,kivy,opencv,pillow,numpy,requests

orientation = portrait
fullscreen = 0

android.permissions = CAMERA,INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 33
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
