
[app]

title = Physics Quest
package.name = physicsquest
package.domain = org.physicsquest

source.dir = .
source.include_exts = py,kv,png,jpg,atlas

version = 1.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.api = 35 
android.minapi = 23
android.ndk = 28c
android.archs = arm64-v8a


android.sdk_path = /usr/local/lib/android/sdk
android.skip_update = True
android.accept_sdk_license = True

[buildozer]

log_level = 2
warn_on_root = 1
