# LibreCuts editor inside Kadr

The «🎬 مونتاج فيديو» button in «أعمالي» opens the LibreCuts video
editor as an Android library **inside the Kadr app** — not a separate
app and not the website editor. Android 7 and iOS keep the site editor
as fallback (the editor needs Android 8+).

## How it is integrated

- `tools/vendor-librecuts.py` fetches LibreCuts at a pinned upstream
  commit, applies `tools/librecuts-stage0.patch` (LGPL FFmpeg,
  hardware-only `h264_mediacodec` encoding — never the GPL variant),
  transforms it from application to library (no launcher entry, no
  own label/icon, `mediaProcessing` foreground services), and copies
  it into `src/main` here. That tree is git-ignored because it carries
  binary previews/icons; only `build.gradle`, the manifest, this file
  and the upstream MIT license are tracked.
- **Every Android build must run the vendor script first:**
  `python3 tools/vendor-librecuts.py` then `flutter build apk`.
  CI (`build-apk.yml`) needs that step added before the Flutter build.
- Dart opens it through the `kadr/librecuts` MethodChannel
  (`openEditor`) in Kadr's `MainActivity`. No login token is passed.
- Export currently saves through the editor's own flow; the user then
  uploads the result with «رفع فيديو» (50 MB portfolio limit). Returning
  the exported file straight into the portfolio upload is the next step.
- Arabic drawtext still needs a bundled Arabic font (Tajawal) and a
  real-phone test before release; upstream ships Roboto only.
- Ship split-per-ABI APKs (`flutter build apk --split-per-abi`):
  a universal APK with FFmpeg would be far too large. The site
  download must offer the right ABI (arm64 default).

LibreCuts is MIT-licensed (see `LICENSE-LibreCuts`); FFmpegKit full is
LGPL-3.0. Keep the attribution in the editor About tab.
