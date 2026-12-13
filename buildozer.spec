[app]
title = Метеориск Саратов
package.name = weathersaratov
package.domain = org.example
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
requirements = python3,kivy,requests
android.permissions = INTERNET
android.api = 33
android.minapi = 24
orientation = portrait
fullscreen = 0
version = 1.0
android.build_tools_version = 35.0.0
android.accept_sdk_license = True

[buildozer]
log_level = 2