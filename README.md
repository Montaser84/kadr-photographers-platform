# كادر (Kadr) — منصة المصورين المحترفين

منصة متكاملة لعرض أعمال المصورين المحترفين، قوائم الأسعار، أرقام التواصل، التقييمات، مواعيد التوفر، ولوحات تحكم للمدير والمصور.

## النشر المجاني الفوري على Render (بضغطة واحدة)
[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Montaser84/kadr-photographers-platform)

## المكونات
- **`web-backend/`**: سيرفر **FastAPI + SQLite** مع واجهة ويب عربية (`RTL`) وتطبيق ويب قابل للتثبيت (`PWA`).
- **`mobile-flutter/`**: تطبيق موبايل مستقل بـ **Flutter** لنظامي Android وiOS.

## ربط تطبيق الأندرويد بالموقع
1. بعد نشر السيرفر على Render ستحصل على رابط مثل: `https://kadr-photographers.onrender.com`
2. افتح تطبيق **كادر** على الموبايل ← تبويب **الهوية والعملة** ← ضع الرابط واضغط **فحص وربط بالموقع الآن**.
3. أو لبناء نسخة APK مربوطة مسبقاً بالرابط:
```bash
cd mobile-flutter
flutter build apk --release --target-platform android-arm64 --dart-define=KADR_API_URL=https://YOUR-SITE.onrender.com
```

## التشغيل المحلي (مجاناً)
### 1. السيرفر والموقع
```bash
cd web-backend
pip install -r requirements.txt
python3 server.py
```
ثم افتح المتصفح على `http://localhost:4173`.

اختبارات الـAPI:
```bash
cd web-backend
pip install -r requirements-dev.txt
python -m pytest test_server.py -q
```
ملحوظة أمان: تعديل إعدادات المنصة (الاسم/العملة/الألوان) متاح لحساب المدير فقط، وسعر الحجز واسم الباقة يؤخذان دائماً من قاعدة البيانات لا من طلب العميل.

### 2. تطبيق الموبايل (Flutter)
```bash
cd mobile-flutter
flutter pub get
flutter run
```

## حسابات التجربة الجاهزة
- **مدير المنصة**: `admin@kadr.demo` / `admin123`
- **مصور (يوسف المنصوري)**: `youssef@kadr.demo` / `123456`
- **عميل (أحمد)**: `client@kadr.demo` / `123456`
