# كادر (Kadr) — منصة المصورين المحترفين

منصة متكاملة لعرض أعمال المصورين المحترفين، قوائم الأسعار، أرقام التواصل، التقييمات، مواعيد التوفر، ولوحات تحكم للمدير والمصور.

## المكونات
- **`web-backend/`**: سيرفر **FastAPI + SQLite** مع واجهة ويب عربية (`RTL`) وتطبيق ويب قابل للتثبيت (`PWA`).
- **`mobile-flutter/`**: تطبيق موبايل مستقل بـ **Flutter** لنظامي Android وiOS.

## التشغيل المحلي (مجاناً)
### 1. السيرفر والموقع
```bash
cd web-backend
pip install -r requirements.txt
python3 server.py
```
ثم افتح المتصفح على `http://localhost:4173`.

### 2. تطبيق الموبايل (Flutter)
```bash
cd mobile-flutter
flutter pub get
flutter run
```
أو لبناء ملف أندرويد APK:
```bash
flutter build apk --release --target-platform android-arm64
```

## حسابات التجربة الجاهزة
- **مدير المنصة**: `admin@kadr.demo` / `admin123`
- **مصور (يوسف المنصوري)**: `youssef@kadr.demo` / `123456`
- **عميل (أحمد)**: `client@kadr.demo` / `123456`
