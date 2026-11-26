[app]

title = CostLite Launcher
package.name = costlitelauncher
package.domain = org.costlite

source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,atlas,json,ttf,otf
source.exclude_dirs = .git,.github,__pycache__,bin,.buildozer

version = 1.0.0

requirements = python3,kivy

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 35
android.minapi = 23
android.archs = arm64-v8a
android.accept_sdk_license = True
android.debug_artifact = apk

p4a.bootstrap = sdl2
p4a.branch = master

[buildozer]

log_level = 2
warn_on_root = 1
