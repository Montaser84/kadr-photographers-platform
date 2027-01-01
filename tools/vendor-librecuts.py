#!/usr/bin/env python3
"""Vendor LibreCuts as an Android library module inside the Kadr app.

LibreCuts (MIT) is a standalone Android app, not a library, and its
resources include binary previews/icons that cannot travel through the
text-only snapshot push used for this repo. So the editor source is
fetched at build time from a pinned upstream commit, patched to the
LGPL + hardware-encoding configuration proven in stage 0, transformed
from application to library, and copied into
mobile-flutter/android/librecuts-editor/src/main (git-ignored).

Run before any Android build that includes the editor:
    python3 tools/vendor-librecuts.py
CI must run this before `flutter build apk`.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

UPSTREAM = "https://github.com/tharunbirla/LibreCuts.git"
PINNED_COMMIT = "a510390371fae96f0b44b833c941213bba8f3570"

ROOT = Path(__file__).resolve().parent.parent
MODULE = ROOT / "mobile-flutter" / "android" / "librecuts-editor"
PATCH = ROOT / "tools" / "librecuts-stage0.patch"

LIBRARY_MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<!-- LibreCuts editor as a Kadr library module: no launcher entry, no
     application label/icon/theme of its own. The editor home is opened
     from Kadr's «🎬 مونتاج فيديو» button via the kadr/librecuts channel. -->
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <uses-permission android:name="android.permission.READ_MEDIA_VIDEO" />
    <uses-permission android:name="android.permission.READ_MEDIA_IMAGES" />
    <uses-permission android:name="android.permission.READ_MEDIA_AUDIO" />
    <uses-permission android:name="android.permission.READ_MEDIA_VISUAL_USER_SELECTED" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE"
        android:maxSdkVersion="32" />
    <uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE"
        android:maxSdkVersion="28" />
    <uses-permission android:name="android.permission.RECORD_AUDIO" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PROCESSING" />

    <application>
        <activity
            android:name="com.tharunbirla.librecuts.MainActivity"
            android:exported="false"
            android:theme="@style/AppTheme"
            android:configChanges="orientation|screenSize|screenLayout|keyboardHidden|smallestScreenSize|locale|layoutDirection" />

        <activity
            android:name="com.tharunbirla.librecuts.VideoEditingActivity"
            android:exported="false"
            android:theme="@style/Editor"
            android:configChanges="orientation|screenSize|screenLayout|keyboardHidden|smallestScreenSize"
            android:windowSoftInputMode="adjustResize" />

        <activity
            android:name="com.tharunbirla.librecuts.ProjectImportActivity"
            android:exported="false"
            android:theme="@style/AppTheme" />

        <activity
            android:name="com.tharunbirla.librecuts.ErrorDisplayActivity"
            android:exported="false"
            android:theme="@style/Editor" />

        <service
            android:name="com.tharunbirla.librecuts.services.ExportService"
            android:foregroundServiceType="mediaProcessing"
            android:exported="false" />

        <service
            android:name="com.tharunbirla.librecuts.services.ProxyGenerationService"
            android:foregroundServiceType="mediaProcessing"
            android:exported="false" />
    </application>
</manifest>
"""


def run(*args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True)


def patch_text(path: Path, transform):
    text = path.read_text(encoding="utf-8")
    new = transform(text)
    if new != text:
        path.write_text(new, encoding="utf-8")


def main():
    local_source = None
    if "--source" in sys.argv:
        local_source = Path(sys.argv[sys.argv.index("--source") + 1])
    with tempfile.TemporaryDirectory(prefix="librecuts-vendor-") as tmp:
        clone = Path(tmp) / "LibreCuts"
        if local_source is not None:
            # Dev shortcut: copy a local checkout (its HEAD must be the
            # pinned commit or the stage-0 branch built on it).
            shutil.copytree(local_source, clone, ignore=shutil.ignore_patterns(".git"))
            already_patched = True
        else:
            run("git", "clone", "--quiet", UPSTREAM, str(clone))
            run("git", "-C", str(clone), "checkout", "--quiet", PINNED_COMMIT)
            # Stage-0 proven changes: LGPL hardware-only encoding.
            run("git", "-C", str(clone), "apply", str(PATCH))
            already_patched = False

        src = clone / "app" / "src" / "main"
        dest = MODULE / "src" / "main"
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(src, dest)

        # Attribution: keep the upstream MIT license beside the module.
        license_src = clone / "LICENSE"
        if license_src.exists():
            shutil.copyfile(license_src, MODULE / "LICENSE-LibreCuts")

    # Drop standalone-app artefacts: launcher icons and store graphic.
    (dest / "ic_launcher-playstore.png").unlink(missing_ok=True)
    for mipmap in dest.glob("res/mipmap-*"):
        shutil.rmtree(mipmap)
    # Scratch/test file that is not part of the editor.
    scratch = dest / "java/com/tharunbirla/librecuts/ScratchTest.kt"
    scratch.unlink(missing_ok=True)

    # Library manifest (no launcher, mediaProcessing foreground services).
    (dest / "AndroidManifest.xml").write_text(LIBRARY_MANIFEST, encoding="utf-8")

    main_activity = dest / "java/com/tharunbirla/librecuts/MainActivity.kt"

    def fix_home(text):
        # aboutlibraries needs its Gradle plugin (not in the Flutter
        # build); show the attribution in a toast instead.
        text = re.sub(
            r"com\.mikepenz\.aboutlibraries\.LibsBuilder\(\)"
            r".*?\.start\(this\)",
            'showToast("LibreCuts — محرر مفتوح المصدر (MIT)")',
            text,
            flags=re.DOTALL,
        )
        # Inside Kadr there is no separate LibreCuts update check.
        text = text.replace(
            "checkForUpdates()",
            'showToast("المونتاج جزء من تطبيق كادر وبيتحدث معاه")',
            1,
        )
        return text

    patch_text(main_activity, fix_home)

    # Editor title inside Kadr, keeping upstream attribution in About.
    strings = dest / "res/values/strings.xml"
    patch_text(
        strings,
        lambda t: t.replace(
            '<string name="app_name">LibreCuts</string>',
            '<string name="app_name">كادر — مونتاج فيديو</string>',
        ),
    )

    # Kadr has no round launcher icon; point the editor at Kadr's icon.
    for layout in (dest / "res/layout").glob("*.xml"):
        patch_text(layout, lambda t: t.replace(
            "@mipmap/ic_launcher_round", "@mipmap/ic_launcher"))

    files = sum(1 for _ in dest.rglob("*") if _.is_file())
    print(f"LibreCuts vendored into {dest} ({files} files, commit {PINNED_COMMIT[:7]})")


if __name__ == "__main__":
    sys.exit(main())
