import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:math';
import 'dart:typed_data';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:image_picker/image_picker.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:qr_flutter/qr_flutter.dart';
import 'package:video_player/video_player.dart';

const String kAppVersion = '1.0.52';

/// Download URL for the newest published release. From 1.0.48 the APK
/// file name carries its version (kadr-app-1.0.48.apk); older releases
/// keep the kadr-app-release.apk name. The server also keeps the old
/// /download/kadr-app-release.apk alias working for installed apps.
Uri apkDownloadUrl(String? latest) {
  final version = (latest == null || latest.isEmpty) ? kAppVersion : latest;
  final parts = version.split('.').map((e) => int.tryParse(e) ?? 0).toList();
  final versioned = parts.length >= 3 &&
      (parts[0] > 1 ||
          (parts[0] == 1 && parts[1] > 0) ||
          (parts[0] == 1 && parts[1] == 0 && parts[2] >= 48));
  final filename =
      versioned ? 'kadr-app-$version.apk' : 'kadr-app-release.apk';
  return Uri.parse('$kDefaultServerUrl/download/$filename');
}

/// True when [latest] (from the server: newest published release) is
/// newer than this installed build. The update button must only show
/// then, labelled with the new version — never always, and never with
/// the installed version number.
bool appUpdateAvailable(String? latest) {
  if (latest == null || latest.isEmpty) return false;
  List<int> parts(String v) =>
      v.split('.').map((e) => int.tryParse(e) ?? 0).toList();
  final a = parts(kAppVersion);
  final b = parts(latest);
  for (var i = 0; i < 3; i++) {
    final x = i < a.length ? a[i] : 0;
    final y = i < b.length ? b[i] : 0;
    if (y != x) return y > x;
  }
  return false;
}

const String kDefaultServerUrl = String.fromEnvironment(
  'KADR_API_URL',
  defaultValue: 'https://kadrplatform.pythonanywhere.com',
);

/// Downloads the photographer QR barcode as a PNG image: renders it
/// locally at print size and hands the bytes to the native side
/// ("kadr/share" saveImage), which saves it into the phone Downloads
/// folder on Android (share sheet on iOS) so it can be printed on a
/// card or banner.
Future<void> downloadQrBarcode(
    BuildContext context, String url, Object photographerId) async {
  final messenger = ScaffoldMessenger.of(context);
  try {
    final data = await QrPainter(
      data: url,
      version: QrVersions.auto,
      gapless: true,
    ).toImageData(1024, format: ui.ImageByteFormat.png);
    if (data == null) throw StateError('qr render failed');
    await const MethodChannel('kadr/share').invokeMethod('saveImage', {
      'filename': 'kadr-qr-$photographerId.png',
      'bytes': data.buffer.asUint8List(),
    });
    messenger.showSnackBar(
      const SnackBar(content: Text('تم تنزيل الباركود في التنزيلات')),
    );
  } catch (_) {
    messenger.showSnackBar(
      const SnackBar(content: Text('ما قدرناش ننزّل الباركود، جرّب تاني')),
    );
  }
}

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  // Read the saved appearance before the first frame so a dark-mode user
  // never sees a white flash (or a reset) after closing the app.
  final cfg = await LocalConfigStore.load();
  runApp(KadrApp(initialDarkMode: cfg['dark_mode'] == true));
}

/// Original Kadr brand mark: a golden photography frame with thick
/// viewfinder corners (the "kadr") and a big camera lens dead centre,
/// on the site's dark charcoal tile. Soft rounded shapes only.
/// Mirrors web-backend/assets/kadr-logo.svg.
class KadrLogoMark extends StatelessWidget {
  final double size;
  const KadrLogoMark({super.key, this.size = 34});

  @override
  Widget build(BuildContext context) {
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        color: const Color(0xFF181816),
        borderRadius: BorderRadius.circular(size * 0.25),
        boxShadow: const [BoxShadow(color: Color(0x33181616), blurRadius: 5, offset: Offset(0, 1))],
      ),
      child: CustomPaint(painter: _KadrLogoPainter()),
    );
  }
}

class _KadrLogoPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final u = size.width / 512;
    Offset o(double x, double y) => Offset(x * u, y * u);
    Rect r(double x0, double y0, double x1, double y1) =>
        Rect.fromLTRB(x0 * u, y0 * u, x1 * u, y1 * u);
    final gold = const LinearGradient(
      begin: Alignment.topLeft,
      end: Alignment.bottomRight,
      colors: [
        Color(0xFFF6DCAC),
        Color(0xFFD9A056),
        Color(0xFFB87C32),
        Color(0xFFE9C07A)
      ],
      stops: [0, 0.38, 0.72, 1],
    ).createShader(Offset.zero & size);
    Paint goldStroke(double width, [double opacity = 1]) => Paint()
      ..shader = gold
      ..color = Color.fromRGBO(255, 255, 255, opacity)
      ..style = PaintingStyle.stroke
      ..strokeWidth = width * u
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;
    // Thin golden frame, fully rounded corners.
    canvas.drawRRect(
        RRect.fromRectAndRadius(r(58, 58, 454, 454), Radius.circular(76 * u)),
        goldStroke(13, 0.92));
    // Viewfinder corners: thicker gold, rounded ends, over the frame.
    final corner = goldStroke(27);
    for (final path in [
      Path()
        ..moveTo(58 * u, 182 * u)
        ..lineTo(58 * u, 134 * u)
        ..arcToPoint(o(134, 58), radius: Radius.circular(76 * u))
        ..lineTo(182 * u, 58 * u),
      Path()
        ..moveTo(330 * u, 58 * u)
        ..lineTo(378 * u, 58 * u)
        ..arcToPoint(o(454, 134), radius: Radius.circular(76 * u))
        ..lineTo(454 * u, 182 * u),
      Path()
        ..moveTo(454 * u, 330 * u)
        ..lineTo(454 * u, 378 * u)
        ..arcToPoint(o(378, 454), radius: Radius.circular(76 * u))
        ..lineTo(330 * u, 454 * u),
      Path()
        ..moveTo(182 * u, 454 * u)
        ..lineTo(134 * u, 454 * u)
        ..arcToPoint(o(58, 378), radius: Radius.circular(76 * u))
        ..lineTo(58 * u, 330 * u),
    ]) {
      canvas.drawPath(path, corner);
    }
    // The lens, dead centre: gold ring, dark barrel, gradient glass,
    // aperture, highlight.
    canvas.drawCircle(o(256, 256), 122 * u, Paint()..shader = gold);
    canvas.drawCircle(
        o(256, 256), 106 * u, Paint()..color = const Color(0xFF0D0C0A));
    canvas.drawCircle(
        o(256, 256),
        106 * u,
        Paint()
          ..color = const Color(0x80F6DCAC)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 4 * u);
    final glass = const RadialGradient(
      center: Alignment(-0.24, -0.3),
      colors: [
        Color(0xFFFFE9BE),
        Color(0xFFC98F3D),
        Color(0xFF5C3D16),
        Color(0xFF160E04)
      ],
      stops: [0, 0.3, 0.62, 1],
    ).createShader(Rect.fromCircle(center: o(256, 256), radius: 90 * u));
    canvas.drawCircle(o(256, 256), 90 * u, Paint()..shader = glass);
    final blade = Paint()
      ..color = const Color(0x59FFE9BE)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 6 * u
      ..strokeCap = StrokeCap.round;
    for (final start in [-1.5708, 0.5236, 2.618]) {
      canvas.drawArc(r(196, 196, 316, 316), start, 1.0472, false, blade);
    }
    canvas.drawCircle(
        o(256, 256), 44 * u, Paint()..color = const Color(0xFF070503));
    canvas.drawCircle(
        o(256, 256),
        44 * u,
        Paint()
          ..color = const Color(0xA6E9C07A)
          ..style = PaintingStyle.stroke
          ..strokeWidth = 5 * u);
    canvas.save();
    canvas.translate(222 * u, 216 * u);
    canvas.rotate(-0.56);
    canvas.drawOval(
        Rect.fromCenter(center: Offset.zero, width: 62 * u, height: 34 * u),
        Paint()..color = const Color(0xE0FFFFFF));
    canvas.restore();
    canvas.drawCircle(
        o(292, 302), 9 * u, Paint()..color = const Color(0xD9FFE9BE));
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

class CurrencyOption {
  final String code;
  final String symbol;
  final String label;
  final double rateFromEgp;

  const CurrencyOption({
    required this.code,
    required this.symbol,
    required this.label,
    required this.rateFromEgp,
  });
}

// Approximate display conversions from the EGP base price; mirror of the
// server list (GET /api/countries is canonical).
const Map<String, CurrencyOption> kCurrencies = {
  'EGP': CurrencyOption(code: 'EGP', symbol: 'ج.م', label: 'جنيه مصري', rateFromEgp: 1.0),
  'SAR': CurrencyOption(code: 'SAR', symbol: 'ر.س', label: 'ريال سعودي', rateFromEgp: 0.076),
  'AED': CurrencyOption(code: 'AED', symbol: 'د.إ', label: 'درهم إماراتي', rateFromEgp: 0.074),
  'QAR': CurrencyOption(code: 'QAR', symbol: 'ر.ق', label: 'ريال قطري', rateFromEgp: 0.077),
  'KWD': CurrencyOption(code: 'KWD', symbol: 'د.ك', label: 'دينار كويتي', rateFromEgp: 0.0065),
  'BHD': CurrencyOption(code: 'BHD', symbol: 'د.ب', label: 'دينار بحريني', rateFromEgp: 0.008),
  'OMR': CurrencyOption(code: 'OMR', symbol: 'ر.ع', label: 'ريال عُماني', rateFromEgp: 0.0081),
  'YER': CurrencyOption(code: 'YER', symbol: 'ر.ي', label: 'ريال يمني', rateFromEgp: 5.3),
  'IQD': CurrencyOption(code: 'IQD', symbol: 'د.ع', label: 'دينار عراقي', rateFromEgp: 27.7),
  'SYP': CurrencyOption(code: 'SYP', symbol: 'ل.س', label: 'ليرة سورية', rateFromEgp: 277.0),
  'LBP': CurrencyOption(code: 'LBP', symbol: 'ل.ل', label: 'ليرة لبنانية', rateFromEgp: 1900.0),
  'JOD': CurrencyOption(code: 'JOD', symbol: 'د.أ', label: 'دينار أردني', rateFromEgp: 0.015),
  'ILS': CurrencyOption(code: 'ILS', symbol: 'شيكل', label: 'شيكل إسرائيلي', rateFromEgp: 0.068),
  'LYD': CurrencyOption(code: 'LYD', symbol: 'د.ل', label: 'دينار ليبي', rateFromEgp: 0.11),
  'TND': CurrencyOption(code: 'TND', symbol: 'د.ت', label: 'دينار تونسي', rateFromEgp: 0.066),
  'DZD': CurrencyOption(code: 'DZD', symbol: 'د.ج', label: 'دينار جزائري', rateFromEgp: 2.85),
  'MAD': CurrencyOption(code: 'MAD', symbol: 'د.م', label: 'درهم مغربي', rateFromEgp: 0.21),
  'MRU': CurrencyOption(code: 'MRU', symbol: 'أوقية', label: 'أوقية موريتانية', rateFromEgp: 0.84),
  'SDG': CurrencyOption(code: 'SDG', symbol: 'ج.س', label: 'جنيه سوداني', rateFromEgp: 12.8),
  'SOS': CurrencyOption(code: 'SOS', symbol: 'شلن', label: 'شلن صومالي', rateFromEgp: 12.2),
  'DJF': CurrencyOption(code: 'DJF', symbol: 'فرنك', label: 'فرنك جيبوتي', rateFromEgp: 3.78),
  'KMF': CurrencyOption(code: 'KMF', symbol: 'فرنك', label: 'فرنك قمري', rateFromEgp: 9.6),
  'TRY': CurrencyOption(code: 'TRY', symbol: 'ليرة', label: 'ليرة تركية', rateFromEgp: 0.89),
  'IRR': CurrencyOption(code: 'IRR', symbol: 'ريال', label: 'ريال إيراني', rateFromEgp: 900.0),
  'EUR': CurrencyOption(code: 'EUR', symbol: '€', label: 'يورو', rateFromEgp: 0.018),
};

class CountryOption {
  final String code;
  final String name;
  final String dialCode;
  final String currency;
  final List<String> cities;
  const CountryOption({required this.code, required this.name, required this.dialCode, required this.currency, required this.cities});
}

/// The 22 Arab League states plus Türkiye, Iran and Cyprus.
/// Mirror of the server's canonical list for offline forms/filters.
const List<CountryOption> kCountries = [
  CountryOption(code: 'EG', name: 'مصر', dialCode: '20', currency: 'EGP', cities: ['القاهرة الكبرى', 'القاهرة', 'الجيزة', 'الإسكندرية', 'المنصورة', 'طنطا', 'الزقازيق', 'بنها', 'بورسعيد', 'الإسماعيلية', 'أسيوط', 'الأقصر', 'أسوان', 'الغردقة', 'شرم الشيخ', 'الساحل الشمالي']),
  CountryOption(code: 'SA', name: 'السعودية', dialCode: '966', currency: 'SAR', cities: ['الرياض', 'جدة', 'مكة المكرمة', 'المدينة المنورة', 'الدمام', 'الخبر', 'الطائف', 'تبوك', 'أبها']),
  CountryOption(code: 'AE', name: 'الإمارات', dialCode: '971', currency: 'AED', cities: ['دبي', 'أبوظبي', 'الشارقة', 'عجمان', 'رأس الخيمة', 'الفجيرة', 'العين']),
  CountryOption(code: 'QA', name: 'قطر', dialCode: '974', currency: 'QAR', cities: ['الدوحة', 'الريان', 'الوكرة', 'الخور', 'لوسيل']),
  CountryOption(code: 'KW', name: 'الكويت', dialCode: '965', currency: 'KWD', cities: ['مدينة الكويت', 'حولي', 'الفروانية', 'الجهراء', 'الأحمدي']),
  CountryOption(code: 'BH', name: 'البحرين', dialCode: '973', currency: 'BHD', cities: ['المنامة', 'المحرق', 'الرفاع', 'مدينة عيسى', 'سترة']),
  CountryOption(code: 'OM', name: 'عُمان', dialCode: '968', currency: 'OMR', cities: ['مسقط', 'صلالة', 'صحار', 'نزوى', 'عبري', 'صور']),
  CountryOption(code: 'YE', name: 'اليمن', dialCode: '967', currency: 'YER', cities: ['صنعاء', 'عدن', 'تعز', 'الحديدة', 'إب', 'المكلا']),
  CountryOption(code: 'IQ', name: 'العراق', dialCode: '964', currency: 'IQD', cities: ['بغداد', 'البصرة', 'الموصل', 'أربيل', 'النجف', 'كربلاء', 'السليمانية', 'كركوك']),
  CountryOption(code: 'SY', name: 'سوريا', dialCode: '963', currency: 'SYP', cities: ['دمشق', 'حلب', 'حمص', 'اللاذقية', 'حماة', 'طرطوس', 'درعا']),
  CountryOption(code: 'LB', name: 'لبنان', dialCode: '961', currency: 'LBP', cities: ['بيروت', 'طرابلس', 'صيدا', 'صور', 'جونية', 'زحلة']),
  CountryOption(code: 'JO', name: 'الأردن', dialCode: '962', currency: 'JOD', cities: ['عمّان', 'إربد', 'الزرقاء', 'العقبة', 'السلط', 'مادبا']),
  CountryOption(code: 'PS', name: 'فلسطين', dialCode: '970', currency: 'ILS', cities: ['القدس', 'رام الله', 'غزة', 'نابلس', 'الخليل', 'بيت لحم', 'جنين', 'أريحا']),
  CountryOption(code: 'LY', name: 'ليبيا', dialCode: '218', currency: 'LYD', cities: ['طرابلس', 'بنغازي', 'مصراتة', 'الزاوية', 'سبها', 'طبرق']),
  CountryOption(code: 'TN', name: 'تونس', dialCode: '216', currency: 'TND', cities: ['تونس', 'صفاقس', 'سوسة', 'القيروان', 'بنزرت', 'قابس', 'المنستير']),
  CountryOption(code: 'DZ', name: 'الجزائر', dialCode: '213', currency: 'DZD', cities: ['الجزائر العاصمة', 'وهران', 'قسنطينة', 'عنابة', 'البليدة', 'سطيف', 'تلمسان']),
  CountryOption(code: 'MA', name: 'المغرب', dialCode: '212', currency: 'MAD', cities: ['الدار البيضاء', 'الرباط', 'مراكش', 'أكادير', 'طنجة', 'فاس', 'مكناس', 'وجدة']),
  CountryOption(code: 'MR', name: 'موريتانيا', dialCode: '222', currency: 'MRU', cities: ['نواكشوط', 'نواذيبو', 'روصو', 'كيفه', 'أطار']),
  CountryOption(code: 'SD', name: 'السودان', dialCode: '249', currency: 'SDG', cities: ['الخرطوم', 'أم درمان', 'بحري', 'بورتسودان', 'ود مدني', 'الأبيض', 'كسلا']),
  CountryOption(code: 'SO', name: 'الصومال', dialCode: '252', currency: 'SOS', cities: ['مقديشو', 'هرجيسا', 'بوساسو', 'غاروي', 'كيسمايو']),
  CountryOption(code: 'DJ', name: 'جيبوتي', dialCode: '253', currency: 'DJF', cities: ['مدينة جيبوتي', 'علي صبيح', 'دخيل', 'تجورة', 'أوبوك']),
  CountryOption(code: 'KM', name: 'جزر القمر', dialCode: '269', currency: 'KMF', cities: ['موروني', 'موتسامودو', 'فومبوني', 'دوموني']),
  CountryOption(code: 'TR', name: 'تركيا', dialCode: '90', currency: 'TRY', cities: ['إسطنبول', 'أنقرة', 'إزمير', 'أنطاليا', 'بورصة', 'غازي عنتاب', 'قونية', 'أضنة']),
  CountryOption(code: 'IR', name: 'إيران', dialCode: '98', currency: 'IRR', cities: ['طهران', 'مشهد', 'أصفهان', 'شيراز', 'تبريز', 'قم', 'الأهواز', 'كرمان']),
  CountryOption(code: 'CY', name: 'قبرص', dialCode: '357', currency: 'EUR', cities: ['نيقوسيا', 'ليماسول', 'لارنكا', 'فاماغوستا', 'بافوس']),
];

const Map<String, Map<String, List<String>>> kAreasByCity = {"EG": {"القاهرة": ["مدينة نصر", "مصر الجديدة", "التجمع الخامس", "التجمع الأول", "المعادي", "زهراء المعادي", "حلوان", "شبرا", "روض الفرج", "الزيتون", "عين شمس", "المطرية", "المرج", "السلام", "النزهة", "الوايلي", "باب الشعرية", "الجمالية", "الدرب الأحمر", "السيدة زينب", "مصر القديمة", "الخليفة", "المقطم", "البساتين", "دار السلام", "حدائق القبة", "الشرابية", "الزاوية الحمراء", "وسط البلد", "جاردن سيتي", "الزمالك", "المنيل", "القاهرة الجديدة", "العاصمة الإدارية", "بدر", "الشروق", "مدينتي", "الرحاب"], "الجيزة": ["المهندسين", "الدقي", "العجوزة", "إمبابة", "بولاق الدكرور", "الهرم", "فيصل", "حدائق الأهرام", "الشيخ زايد", "6 أكتوبر", "العمرانية", "الطالبية", "الوراق", "أوسيم", "كرداسة", "البدرشين", "العياط", "الصف", "أطفيح", "منشأة القناطر"], "الإسكندرية": ["سموحة", "سيدي جابر", "محرم بك", "المنتزه", "العصافرة", "ميامي", "سيدي بشر", "لوران", "جليم", "ستانلي", "رشدي", "كليوباترا", "سبورتنج", "الإبراهيمية", "الشاطبي", "الأزاريطة", "محطة الرمل", "المنشية", "بحري", "الأنفوشي", "القباري", "العجمي", "الهانوفيل", "برج العرب", "أبو قير", "المندرة", "فلمنج", "باكوس", "الحضرة"], "المنصورة": ["حي الجامعة", "توريل", "المختلط", "جديلة", "قولنجيل", "الجلاء", "شارع قناة السويس", "ميت حدر", "سندوب", "الدراسات"], "طنطا": ["حي أول طنطا", "حي ثان طنطا", "الاستاد", "الجلاء", "سبرباي", "العجيزي", "سيجر", "كفر عصام"], "الزقازيق": ["القومية", "المنتزه", "الحسينية", "الزراعة", "الجامعة", "الإشارة", "كفر الزقازيق", "شيبة"], "بنها": ["وسط بنها", "الفلل", "كفر الجزار", "بطا", "عزبة السوق", "المنشية"], "بورسعيد": ["حي الشرق", "حي العرب", "حي المناخ", "حي الضواحي", "حي الزهور", "بورفؤاد"], "الإسماعيلية": ["حي أول", "حي ثان", "حي ثالث", "الشيخ زايد", "الجامعة القديمة", "التل الكبير", "فايد", "القنطرة"], "أسيوط": ["حي شرق", "حي غرب", "الوليدية", "الأربعين", "سيتي", "الجمهورية", "أسيوط الجديدة"], "الأقصر": ["وسط الأقصر", "الكرنك", "العوامية", "البياضية", "أرمنت", "إسنا", "القرنة"], "أسوان": ["وسط أسوان", "كورنيش النيل", "الصداقة", "السيل", "المحمودية", "إدفو", "كوم أمبو", "دراو"], "الغردقة": ["الدهار", "السقالة", "الممشى السياحي", "الأحياء", "الجونة", "سهل حشيش", "مكادي"], "شرم الشيخ": ["نعمة باي", "خليج القرش", "الهضبة", "نبق", "السوق القديم", "رأس نصراني"], "الساحل الشمالي": ["مارينا", "العلمين الجديدة", "سيدي عبد الرحمن", "مراسي", "أمواج", "هاسيندا", "سيدي كرير", "الكيلو 21"]}, "SA": {"الرياض": ["الملز", "العليا", "النرجس", "الياسمين", "حطين", "الروضة", "الشفا", "لبن", "البديعة", "النسيم"], "جدة": ["الروضة", "السلامة", "الحمراء", "الصفا", "أبحر الشمالية", "أبحر الجنوبية", "البلد", "الفيصلية"], "مكة المكرمة": ["العزيزية", "الشوقية", "العوالي", "الزاهر", "الششة"], "المدينة المنورة": ["العوالي", "قرباء", "العزيزية", "بني حارثة"], "الدمام": ["الشاطئ", "الفيصلية", "الجلوية", "العنود"], "الخبر": ["العقربية", "الراكة", "الثقبة", "الكورنيش"]}, "AE": {"دبي": ["ديرة", "بر دبي", "جميرا", "البرشاء", "مارينا دبي", "الخليج التجاري", "القصيص", "المحيصنة", "جبل علي", "الورقاء"], "أبوظبي": ["الكورنيش", "الخالدية", "المصفح", "بني ياس", "جزيرة الريم", "جزيرة ياس"], "الشارقة": ["المجاز", "الخان", "القاسمية", "مويلح", "النهدة"], "العين": ["المركزية", "الجيمي", "المقام", "الهيلي"]}, "QA": {"الدوحة": ["الخليج الغربي", "اللؤلؤة", "مشيرب", "السد", "الوعب", "الغرافة"], "الريان": ["الريان الجديد", "معيذر", "الغرافة"], "لوسيل": ["المارينا", "فوكس هيلز"]}, "KW": {"مدينة الكويت": ["شرق", "القبلة", "المرقاب", "الدسمة", "الشويخ"], "حولي": ["السالمية", "الجابرية", "مشرف", "بيان"], "الفروانية": ["خيطان", "العارضية", "الرقعي"]}, "BH": {"المنامة": ["الجفير", "العدلية", "الحورة", "القضيبية"], "المحرق": ["الحد", "عراد", "قلالي"], "الرفاع": ["الرفاع الشرقي", "الرفاع الغربي", "البحير"]}, "OM": {"مسقط": ["الخوير", "الغبرة", "بوشر", "السيب", "مطرح", "العامرات"], "صلالة": ["الدهاريز", "الحافة", "عوقد"]}, "YE": {"صنعاء": ["حدة", "السبعين", "التحرير", "شعوب"], "عدن": ["كريتر", "المعلا", "التواهي", "المنصورة", "خور مكسر"]}, "IQ": {"بغداد": ["الكرادة", "المنصور", "الأعظمية", "الكاظمية", "زيونة", "الدورة", "الشعب"], "البصرة": ["العشار", "الجبيلة", "المعقل"], "أربيل": ["عينكاوة", "القلعة", "شورش"], "الموصل": ["الجانب الأيمن", "الجانب الأيسر", "الجامعة"]}, "SY": {"دمشق": ["المزة", "الشعلان", "المالكي", "جرمانا", "برزة", "القابون"], "حلب": ["الفرقان", "حلب الجديدة", "الجميلية", "السريان"], "اللاذقية": ["المشروع", "الكورنيش", "الصليبة"]}, "LB": {"بيروت": ["الحمراء", "الأشرفية", "الجميرة", "راس بيروت", "المزرعة"], "طرابلس": ["الميناء", "أبو سمراء", "التبانة"], "صيدا": ["الهلالية", "عبرا"], "جونية": ["ساحل علما", "غزير", "حريصا"]}, "JO": {"عمّان": ["عبدون", "الجبيهة", "تلاع العلي", "خلدا", "الصويفية", "ماركا", "طبربور", "الشميساني"], "إربد": ["الحي الشرقي", "الحي الجنوبي", "إيدون"], "الزرقاء": ["الزرقاء الجديدة", "الرصيفة", "الهاشمية"]}, "PS": {"القدس": ["البلدة القديمة", "الشيخ جراح", "بيت حنينا", "شعفاط"], "رام الله": ["الماصيون", "الطيرة", "البالوع"], "غزة": ["الرمال", "الشجاعية", "تل الهوا", "النصر"], "نابلس": ["رفيديا", "المخفية"], "الخليل": ["عين سارة", "الحرس"]}, "LY": {"طرابلس": ["حي الأندلس", "سوق الجمعة", "عين زارة", "تاجوراء", "جنزور"], "بنغازي": ["البركة", "السلماني", "الفويهات", "الكويفية"], "مصراتة": ["وسط مصراتة", "قصر أحمد"]}, "TN": {"تونس": ["المنزه", "لافاييت", "باب البحر", "المرسى", "قرطاج"], "صفاقس": ["وسط صفاقس", "ساقية الزيت", "طريق تونس"], "سوسة": ["خزامة", "سهلول", "القلعة الكبرى"]}, "DZ": {"الجزائر العاصمة": ["باب الزوار", "حيدرة", "الشراقة", "درارية", "القصبة"], "وهران": ["وسط وهران", "السانية", "بئر الجير"], "قسنطينة": ["وسط قسنطينة", "الخروب", "علي منجلي"]}, "MA": {"الدار البيضاء": ["المعاريف", "عين الذئاب", "أنفا", "الحي المحمدي", "سيدي البرنوصي"], "الرباط": ["أكدال", "السويسي", "حسان", "يعقوب المنصور"], "مراكش": ["جيليز", "المدينة القديمة", "المحاميد"], "طنجة": ["وسط طنجة", "مالاباطا", "بني مكادة"], "أكادير": ["حي السلام", "فونتي", "الداخلة"]}, "MR": {"نواكشوط": ["تفرغ زينة", "لكصر", "السبخة", "عرفات"], "نواذيبو": ["وسط نواذيبو", "الغيران"]}, "SD": {"الخرطوم": ["الرياض", "العمارات", "المنشية", "جبرة", "الصحافة"], "أم درمان": ["المهندسين", "الثورة", "العرضة"], "بحري": ["شمبات", "الصبابي", "كافوري"], "بورتسودان": ["وسط بورتسودان", "ديم مدينة"]}, "SO": {"مقديشو": ["هودان", "وابري", "شنغاني", "عبد العزيز"], "هرجيسا": ["وسط هرجيسا", "إبراهيم كودبور"]}, "DJ": {"مدينة جيبوتي": ["وسط جيبوتي", "بلبالا", "الهراموس"]}, "KM": {"موروني": ["وسط موروني", "إكوني"]}, "TR": {"إسطنبول": ["تقسيم", "شيشلي", "بشكتاش", "كاديكوي", "أسكودار", "الفاتح", "بكركوي"], "أنقرة": ["تشانكايا", "كيزيلاي", "ماماك"], "إزمير": ["ألسانجاك", "كوناك", "بورنوفا"], "أنطاليا": ["لارا", "كونيالتي", "مراد باشا"]}, "IR": {"طهران": ["ونك", "سعادت آباد", "تجريش", "بازار طهران"], "مشهد": ["أحمد آباد", "قاسم آباد"], "أصفهان": ["مرداويج", "جلفا"], "شيراز": ["قصر الدشت", "معالي آباد"]}, "CY": {"نيقوسيا": ["وسط نيقوسيا", "ستروفولوس", "لاكاتاميا"], "ليماسول": ["وسط ليماسول", "غيرماسوغيا"], "لارنكا": ["وسط لارنكا", "فينكودس"]}};

List<String> areasFor(String country, String city) => kAreasByCity[country]?[city] ?? const [];

/// Approximate city coordinates (public data), mirror of the server's
/// CITY_COORDS, so the app can pick the nearest country/city ON THE
/// DEVICE from the phone's location. The phone's own coordinates are
/// never sent to or stored on the server. "القاهرة الكبرى" is absent on
/// purpose: auto-detection lands on the concrete city.
const Map<String, Map<String, List<double>>> kCityCoords = {"EG": {"القاهرة": [30.044, 31.236], "الجيزة": [30.013, 31.209], "الإسكندرية": [31.2, 29.919], "المنصورة": [31.041, 31.378], "طنطا": [30.786, 31.0], "الزقازيق": [30.588, 31.502], "بنها": [30.466, 31.184], "بورسعيد": [31.265, 32.302], "الإسماعيلية": [30.596, 32.272], "أسيوط": [27.181, 31.184], "الأقصر": [25.687, 32.64], "أسوان": [24.089, 32.899], "الغردقة": [27.257, 33.812], "شرم الشيخ": [27.916, 34.33], "الساحل الشمالي": [30.982, 28.92]}, "SA": {"الرياض": [24.714, 46.675], "جدة": [21.486, 39.192], "مكة المكرمة": [21.389, 39.857], "المدينة المنورة": [24.467, 39.614], "الدمام": [26.434, 50.103], "الخبر": [26.217, 50.197], "الطائف": [21.27, 40.415], "تبوك": [28.384, 36.566], "أبها": [18.216, 42.505]}, "AE": {"دبي": [25.205, 55.271], "أبوظبي": [24.453, 54.377], "الشارقة": [25.346, 55.421], "عجمان": [25.406, 55.513], "رأس الخيمة": [25.79, 55.943], "الفجيرة": [25.128, 56.326], "العين": [24.207, 55.744]}, "QA": {"الدوحة": [25.285, 51.531], "الريان": [25.292, 51.424], "الوكرة": [25.165, 51.603], "الخور": [25.68, 51.497], "لوسيل": [25.42, 51.49]}, "KW": {"مدينة الكويت": [29.376, 47.977], "حولي": [29.333, 48.028], "الفروانية": [29.277, 47.958], "الجهراء": [29.337, 47.658], "الأحمدي": [29.076, 48.083]}, "BH": {"المنامة": [26.228, 50.586], "المحرق": [26.257, 50.612], "الرفاع": [26.13, 50.555], "مدينة عيسى": [26.173, 50.548], "سترة": [26.155, 50.622]}, "OM": {"مسقط": [23.588, 58.406], "صلالة": [17.015, 54.092], "صحار": [24.342, 56.708], "نزوى": [22.933, 57.531], "عبري": [23.225, 56.512], "صور": [22.566, 59.528]}, "YE": {"صنعاء": [15.369, 44.191], "عدن": [12.785, 45.019], "تعز": [13.579, 44.02], "الحديدة": [14.798, 42.954], "إب": [13.966, 44.183], "المكلا": [14.542, 49.127]}, "IQ": {"بغداد": [33.315, 44.366], "البصرة": [30.508, 47.783], "الموصل": [36.335, 43.119], "أربيل": [36.191, 44.01], "النجف": [32.0, 44.333], "كربلاء": [32.616, 44.024], "السليمانية": [35.561, 45.435], "كركوك": [35.468, 44.392]}, "SY": {"دمشق": [33.514, 36.277], "حلب": [36.202, 37.134], "حمص": [34.733, 36.713], "اللاذقية": [35.54, 35.79], "حماة": [35.131, 36.757], "طرطوس": [34.889, 35.887], "درعا": [32.621, 36.102]}, "LB": {"بيروت": [33.894, 35.502], "طرابلس": [34.437, 35.834], "صيدا": [33.557, 35.372], "صور": [33.27, 35.203], "جونية": [33.981, 35.617], "زحلة": [33.846, 35.902]}, "JO": {"عمّان": [31.954, 35.934], "إربد": [32.556, 35.846], "الزرقاء": [32.073, 36.088], "العقبة": [29.532, 35.006], "السلط": [32.039, 35.727], "مادبا": [31.717, 35.794]}, "PS": {"القدس": [31.768, 35.214], "رام الله": [31.903, 35.203], "غزة": [31.501, 34.467], "نابلس": [32.222, 35.262], "الخليل": [31.532, 35.095], "بيت لحم": [31.705, 35.202], "جنين": [32.461, 35.3], "أريحا": [31.861, 35.461]}, "LY": {"طرابلس": [32.897, 13.191], "بنغازي": [32.117, 20.068], "مصراتة": [32.377, 15.092], "الزاوية": [32.757, 12.728], "سبها": [27.037, 14.428], "طبرق": [32.083, 23.977]}, "TN": {"تونس": [36.807, 10.181], "صفاقس": [34.74, 10.76], "سوسة": [35.825, 10.641], "القيروان": [35.678, 10.096], "بنزرت": [37.274, 9.874], "قابس": [33.881, 10.098], "المنستير": [35.778, 10.826]}, "DZ": {"الجزائر العاصمة": [36.754, 3.059], "وهران": [35.697, -0.634], "قسنطينة": [36.365, 6.615], "عنابة": [36.9, 7.767], "البليدة": [36.42, 2.828], "سطيف": [36.191, 5.414], "تلمسان": [34.878, -1.315]}, "MA": {"الدار البيضاء": [33.573, -7.59], "الرباط": [34.02, -6.841], "مراكش": [31.63, -7.993], "أكادير": [30.427, -9.598], "طنجة": [35.78, -5.814], "فاس": [34.033, -5.0], "مكناس": [33.894, -5.554], "وجدة": [34.682, -1.908]}, "MR": {"نواكشوط": [18.086, -15.978], "نواذيبو": [20.933, -17.033], "روصو": [16.513, -15.805], "كيفه": [16.622, -11.406], "أطار": [20.516, -13.049]}, "SD": {"الخرطوم": [15.501, 32.56], "أم درمان": [15.645, 32.478], "بحري": [15.612, 32.535], "بورتسودان": [19.616, 37.216], "ود مدني": [14.401, 33.519], "الأبيض": [13.185, 30.217], "كسلا": [15.456, 36.403]}, "SO": {"مقديشو": [2.047, 45.318], "هرجيسا": [9.562, 44.077], "بوساسو": [11.284, 49.181], "غاروي": [8.406, 48.484], "كيسمايو": [-0.358, 42.545]}, "DJ": {"مدينة جيبوتي": [11.589, 43.145], "علي صبيح": [11.156, 42.712], "دخيل": [11.097, 42.348], "تجورة": [11.791, 42.884], "أوبوك": [11.964, 43.285]}, "KM": {"موروني": [-11.702, 43.256], "موتسامودو": [-12.167, 44.399], "فومبوني": [-12.282, 43.741], "دوموني": [-12.257, 44.527]}, "TR": {"إسطنبول": [41.008, 28.978], "أنقرة": [39.933, 32.86], "إزمير": [38.419, 27.129], "أنطاليا": [36.884, 30.705], "بورصة": [40.183, 29.067], "غازي عنتاب": [37.066, 37.378], "قونية": [37.874, 32.493], "أضنة": [37.0, 35.321]}, "IR": {"طهران": [35.689, 51.389], "مشهد": [36.26, 59.617], "أصفهان": [32.654, 51.668], "شيراز": [29.592, 52.583], "تبريز": [38.08, 46.291], "قم": [34.641, 50.875], "الأهواز": [31.319, 48.67], "كرمان": [30.292, 57.067]}, "CY": {"نيقوسيا": [35.185, 33.382], "ليماسول": [34.678, 33.041], "لارنكا": [34.917, 33.629], "فاماغوستا": [35.125, 33.939], "بافوس": [34.776, 32.424]}};

/// Approximate area coordinates for the biggest cities, mirror of the
/// server's AREA_COORDS, so the profile location button can also pick
/// the nearest AREA on the device. Cities without them keep manual
/// area choice.
const Map<String, Map<String, Map<String, List<double>>>> kAreaCoords = {"EG": {"القاهرة": {"مدينة نصر": [30.051, 31.365], "مصر الجديدة": [30.087, 31.324], "التجمع الخامس": [30.026, 31.491], "التجمع الأول": [30.053, 31.449], "المعادي": [29.96, 31.257], "زهراء المعادي": [29.978, 31.311], "حلوان": [29.841, 31.334], "شبرا": [30.07, 31.247], "روض الفرج": [30.09, 31.24], "الزيتون": [30.1, 31.31], "عين شمس": [30.128, 31.318], "المطرية": [30.121, 31.308], "المرج": [30.153, 31.336], "السلام": [30.17, 31.405], "النزهة": [30.107, 31.345], "الوايلي": [30.06, 31.278], "باب الشعرية": [30.057, 31.262], "الجمالية": [30.047, 31.262], "الدرب الأحمر": [30.04, 31.26], "السيدة زينب": [30.029, 31.235], "مصر القديمة": [30.006, 31.231], "الخليفة": [30.021, 31.256], "المقطم": [30.011, 31.287], "البساتين": [29.979, 31.269], "دار السلام": [29.976, 31.238], "حدائق القبة": [30.082, 31.283], "الشرابية": [30.077, 31.268], "الزاوية الحمراء": [30.097, 31.278], "وسط البلد": [30.045, 31.238], "جاردن سيتي": [30.033, 31.231], "الزمالك": [30.061, 31.219], "المنيل": [30.025, 31.229], "القاهرة الجديدة": [30.03, 31.47], "العاصمة الإدارية": [30.014, 31.739], "بدر": [30.143, 31.713], "الشروق": [30.142, 31.606], "مدينتي": [30.093, 31.63], "الرحاب": [30.06, 31.491]}, "الجيزة": {"المهندسين": [30.053, 31.2], "الدقي": [30.038, 31.212], "العجوزة": [30.054, 31.21], "إمبابة": [30.084, 31.208], "بولاق الدكرور": [30.035, 31.183], "الهرم": [29.987, 31.133], "فيصل": [29.999, 31.163], "حدائق الأهرام": [29.976, 31.061], "الشيخ زايد": [30.045, 30.971], "6 أكتوبر": [29.976, 30.916], "العمرانية": [29.993, 31.185], "الطالبية": [30.003, 31.188], "الوراق": [30.118, 31.2], "أوسيم": [30.12, 31.139], "كرداسة": [30.031, 31.113], "البدرشين": [29.852, 31.272], "العياط": [29.619, 31.258], "الصف": [29.562, 31.285], "أطفيح": [29.407, 31.255], "منشأة القناطر": [30.182, 31.086]}, "الإسكندرية": {"سموحة": [31.21, 29.947], "سيدي جابر": [31.219, 29.942], "محرم بك": [31.192, 29.912], "المنتزه": [31.288, 30.015], "العصافرة": [31.271, 29.999], "ميامي": [31.269, 29.987], "سيدي بشر": [31.262, 29.978], "لوران": [31.248, 29.968], "جليم": [31.241, 29.96], "ستانلي": [31.235, 29.949], "رشدي": [31.23, 29.946], "كليوباترا": [31.223, 29.937], "سبورتنج": [31.218, 29.93], "الإبراهيمية": [31.213, 29.924], "الشاطبي": [31.208, 29.916], "الأزاريطة": [31.204, 29.909], "محطة الرمل": [31.2, 29.9], "المنشية": [31.195, 29.892], "بحري": [31.203, 29.886], "الأنفوشي": [31.206, 29.88], "القباري": [31.188, 29.875], "العجمي": [31.098, 29.796], "الهانوفيل": [31.116, 29.773], "برج العرب": [30.912, 29.543], "أبو قير": [31.319, 30.068], "المندرة": [31.283, 30.008], "فلمنج": [31.238, 29.955], "باكوس": [31.236, 29.947], "الحضرة": [31.203, 29.923]}}, "SA": {"الرياض": {"الملز": [24.665, 46.737], "العليا": [24.694, 46.685], "النرجس": [24.842, 46.642], "الياسمين": [24.82, 46.648], "حطين": [24.764, 46.607], "الروضة": [24.737, 46.774], "الشفا": [24.578, 46.695], "لبن": [24.63, 46.562], "البديعة": [24.596, 46.623], "النسيم": [24.743, 46.828]}, "جدة": {"الروضة": [21.563, 39.193], "السلامة": [21.575, 39.167], "الحمراء": [21.521, 39.157], "الصفا": [21.578, 39.219], "أبحر الشمالية": [21.747, 39.103], "أبحر الجنوبية": [21.66, 39.118], "البلد": [21.486, 39.187], "الفيصلية": [21.552, 39.205]}}, "AE": {"دبي": {"ديرة": [25.269, 55.309], "بر دبي": [25.253, 55.297], "جميرا": [25.222, 55.256], "البرشاء": [25.108, 55.205], "مارينا دبي": [25.08, 55.14], "الخليج التجاري": [25.186, 55.263], "القصيص": [25.278, 55.385], "المحيصنة": [25.248, 55.436], "جبل علي": [25.011, 55.115], "الورقاء": [25.188, 55.407]}}};

/// Nearest known area inside [city] within [maxKm], or null.
String? nearestSupportedArea(String country, String city, double lat, double lng, {double maxKm = 60}) {
  String? bestArea;
  var bestKm = double.infinity;
  (kAreaCoords[country]?[city] ?? const <String, List<double>>{}).forEach((area, coords) {
    final p1 = lat * pi / 180;
    final p2 = coords[0] * pi / 180;
    final dp = (coords[0] - lat) * pi / 180;
    final dl = (coords[1] - lng) * pi / 180;
    final a = pow(sin(dp / 2), 2) + cos(p1) * cos(p2) * pow(sin(dl / 2), 2);
    final km = 6371 * 2 * asin(sqrt(a.toDouble()));
    if (km < bestKm) {
      bestKm = km;
      bestArea = area;
    }
  });
  return (bestArea == null || bestKm > maxKm) ? null : bestArea;
}

/// Nearest supported (country, city) within [maxKm], or null when the
/// phone is far from every supported country.
({String country, String city})? nearestSupportedCity(double lat, double lng, {double maxKm = 700}) {
  String? bestCountry;
  String? bestCity;
  var bestKm = double.infinity;
  kCityCoords.forEach((code, cities) {
    cities.forEach((city, coords) {
      final p1 = lat * pi / 180;
      final p2 = coords[0] * pi / 180;
      final dp = (coords[0] - lat) * pi / 180;
      final dl = (coords[1] - lng) * pi / 180;
      final a = pow(sin(dp / 2), 2) + cos(p1) * cos(p2) * pow(sin(dl / 2), 2);
      final km = 6371 * 2 * asin(sqrt(a.toDouble()));
      if (km < bestKm) {
        bestKm = km;
        bestCountry = code;
        bestCity = city;
      }
    });
  });
  if (bestCountry == null || bestKm > maxKm) return null;
  return (country: bestCountry!, city: bestCity!);
}

CountryOption countryByCode(String? code) =>
    kCountries.firstWhere((c) => c.code == code, orElse: () => kCountries.first);

String locationLabel(Map<String, dynamic> p) =>
    '${p['country_name'] ?? countryByCode(p['country']?.toString()).name} · ${p['city']}';

String specialtiesLabel(Map<String, dynamic> p) {
  final ids = (p['specialties'] as List<dynamic>?)?.map((e) => e.toString()).toList() ??
      [p['specialty']?.toString() ?? ''];
  return ids.map((id) => kCategories.firstWhere((c) => c['id'] == id, orElse: () => {'label': p['specialty_label']?.toString() ?? id})['label']).join('، ');
}

const Map<String, Color> kThemes = {
  'bronze': Color(0xFFB87C32),
  'emerald': Color(0xFF1B7A5A),
  'sapphire': Color(0xFF2557A7),
  'terracotta': Color(0xFFB2503B),
};

const List<Map<String, String>> kCategories = [
  {'id': 'all', 'label': 'الكل'},
  {'id': 'weddings', 'label': 'أفراح ومناسبات'},
  {'id': 'portrait', 'label': 'بورتريه وفاشون'},
  {'id': 'products', 'label': 'منتجات وتجاري'},
  {'id': 'family', 'label': 'أطفال وعائلات'},
  {'id': 'architecture', 'label': 'عقارات ومعمار'},
  {'id': 'events', 'label': 'فعاليات وحفلات'},
];

String normalizeServerUrl(String raw) {
  var u = raw.trim();
  if (u.isEmpty) return kDefaultServerUrl;
  while (u.endsWith('/')) {
    u = u.substring(0, u.length - 1);
  }
  if (!u.startsWith('http://') && !u.startsWith('https://')) {
    final isLocal = u.startsWith('10.') || u.startsWith('192.168.') || u.startsWith('127.') || u.startsWith('localhost');
    u = '${isLocal ? 'http' : 'https'}://$u';
  }
  return u;
}

/// Blue verified badge shown next to a photographer's name when the
/// platform admin has verified them (verified=true from the API).
class VerifiedBadge extends StatelessWidget {
  final double size;
  const VerifiedBadge({super.key, this.size = 18});

  @override
  Widget build(BuildContext context) {
    return Tooltip(
      message: 'مصور موثّق من إدارة المنصة',
      child: Icon(Icons.verified, size: size, color: const Color(0xFF1D9BF0)),
    );
  }
}

bool isVerified(Map<String, dynamic> p) => p['verified'] == true;

/// Five-colour strength badge: yellow -> green -> blue -> purple ->
/// gold as more friends register with the invite code
/// (5 / 10 / 20 / 50 / 100 invites). The colour shows how strong the
/// photographer or visitor is. The server sends cooperative_color.
const Map<String, Color> kBadgeColors = {
  'yellow': Color(0xFFF5C518),
  'green': Color(0xFF22A355),
  'blue': Color(0xFF2F7FE0),
  'purple': Color(0xFF8B4FD8),
  'gold': Color(0xFFD99A16),
};

class CooperativeBadge extends StatelessWidget {
  final String label;
  final String color;
  final double size;
  const CooperativeBadge(
      {super.key, this.label = 'متعاون', this.color = 'yellow', this.size = 18});

  @override
  Widget build(BuildContext context) {
    final c = kBadgeColors[color] ?? kBadgeColors['yellow']!;
    return Tooltip(
      message: 'علامة التوثيق: $label',
      child: Row(mainAxisSize: MainAxisSize.min, children: [
        Icon(Icons.verified, size: size, color: c),
        const SizedBox(width: 3),
        Text(label,
            style: TextStyle(
                color: c, fontWeight: FontWeight.w800, fontSize: 12)),
      ]),
    );
  }
}

bool isCooperative(Map<String, dynamic> p) => p['cooperative'] == true;
String cooperativeLabel(Map<String, dynamic> p) =>
    (p['cooperative_label'] ?? 'متعاون').toString();
String cooperativeColor(Map<String, dynamic> p) =>
    (p['cooperative_color'] ?? 'yellow').toString();

/// Online / last-seen label for the admin accounts list (admin only;
/// the server only sends these fields to the admin team).
String presenceLabel(Map<String, dynamic> a) {
  if (a['online'] == true) return '🟢 أونلاين';
  final raw = a['last_seen_at']?.toString() ?? '';
  if (raw.isEmpty) return '⚪ أوف — لسه ما فتحش';
  final seen = DateTime.tryParse(raw)?.toUtc();
  if (seen == null) return '⚪ أوف';
  final diff = DateTime.now().toUtc().difference(seen);
  String ago;
  if (diff.inMinutes < 60) {
    ago = 'من ${diff.inMinutes} دقيقة';
  } else if (diff.inHours < 24) {
    ago = 'من ${diff.inHours} ساعة';
  } else {
    ago = 'من ${diff.inDays} يوم';
  }
  final cairo = seen.add(const Duration(hours: 2));
  final hh = cairo.hour % 12 == 0 ? 12 : cairo.hour % 12;
  final mm = cairo.minute.toString().padLeft(2, '0');
  final ampm = cairo.hour < 12 ? 'صباحًا' : 'مساءً';
  return '⚪ أوف $ago · آخر نشاط ${cairo.day}/${cairo.month}/${cairo.year} $hh:$mm $ampm';
}

/// Email confirmation: 6-digit code sent to the user's email on
/// registration. Shown after registering / logging in while the
/// account is still unverified; "بعدين" closes it without locking
/// the account, and it can be re-sent from the same dialog.
Future<void> showEmailVerificationDialog(
  BuildContext context,
  ApiClient api,
  Map<String, dynamic> user, {
  void Function(Map<String, dynamic> user)? onVerified,
}) async {
  if (user['email_verified'] != false) return;
  final controller = TextEditingController();
  await showDialog<void>(
    context: context,
    builder: (ctx) {
      var busy = false;
      return StatefulBuilder(
        builder: (ctx, setLocal) {
          Future<void> verify() async {
            if (busy) return;
            setLocal(() => busy = true);
            try {
              await api.request('/api/auth/email-verification/verify',
                  method: 'POST', body: {'code': controller.text.trim()});
              user['email_verified'] = true;
              onVerified?.call(user);
              if (ctx.mounted) Navigator.of(ctx).pop();
              if (context.mounted) {
                ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(content: Text('تم تأكيد إيميلك ✅')));
              }
            } catch (e) {
              if (ctx.mounted) {
                ScaffoldMessenger.of(ctx)
                    .showSnackBar(SnackBar(content: Text(e.toString())));
              }
            } finally {
              if (ctx.mounted) setLocal(() => busy = false);
            }
          }

          Future<void> resend() async {
            if (busy) return;
            setLocal(() => busy = true);
            try {
              await api.request('/api/auth/email-verification/resend',
                  method: 'POST');
              if (ctx.mounted) {
                ScaffoldMessenger.of(ctx).showSnackBar(const SnackBar(
                    content: Text('اتبعت كود جديد على إيميلك')));
              }
            } catch (e) {
              if (ctx.mounted) {
                ScaffoldMessenger.of(ctx)
                    .showSnackBar(SnackBar(content: Text(e.toString())));
              }
            } finally {
              if (ctx.mounted) setLocal(() => busy = false);
            }
          }

          return AlertDialog(
            title: const Text('تأكيد الإيميل'),
            content: Column(mainAxisSize: MainAxisSize.min, children: [
              Text(
                  'بعتنا كود تأكيد من 6 أرقام على إيميلك ${user['email'] ?? ''}. اكتبه هنا عشان حسابك يتأكد، الكود صالح 15 دقيقة. لو ما وصلكش شوف السبام أو اطلب كود جديد.'),
              const SizedBox(height: 12),
              TextField(
                controller: controller,
                keyboardType: TextInputType.number,
                maxLength: 6,
                textAlign: TextAlign.center,
                style: const TextStyle(fontSize: 24, letterSpacing: 6),
                decoration: const InputDecoration(
                    labelText: 'كود التأكيد', hintText: '123456'),
              ),
            ]),
            actions: [
              TextButton(
                onPressed: busy ? null : () => Navigator.of(ctx).pop(),
                child: const Text('بعدين'),
              ),
              TextButton(
                onPressed: busy ? null : resend,
                child: const Text('إعادة إرسال الكود'),
              ),
              FilledButton(
                onPressed: busy ? null : verify,
                child: const Text('تأكيد الإيميل'),
              ),
            ],
          );
        },
      );
    },
  );
  controller.dispose();
}

bool isShowcase(Map<String, dynamic> p) => p['is_showcase'] == true;
/// Paid featured badge; the server only sends true after the owner
/// activates the feature (it ships disabled).
bool isFeatured(Map<String, dynamic> p) => p['is_featured'] == true;

/// Durable on-device settings (SharedPreferences), NOT the temp/cache
/// directory: clearing the app cache or closing the app must not reset
/// the dark-mode choice, the session token, or the server link.
class LocalConfigStore {
  static const _kBaseUrl = 'kadr_base_url';
  static const _kToken = 'kadr_token';
  static const _kDarkMode = 'kadr_dark_mode';
  static const _kUser = 'kadr_user';
  static const _kTab = 'kadr_tab';
  static const _kVisitor = 'kadr_visitor_id';
  static const _kSupportGuest = 'kadr_support_guest_id';
  static const _kLocCountry = 'kadr_location_country';
  static const _kLocCity = 'kadr_location_city';
  static const _kLocSource = 'kadr_location_source';

  static Future<Map<String, dynamic>> load() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final out = <String, dynamic>{};
      final baseUrl = prefs.getString(_kBaseUrl);
      if (baseUrl != null) out['base_url'] = baseUrl;
      final token = prefs.getString(_kToken);
      if (token != null) out['token'] = token;
      final userJson = prefs.getString(_kUser);
      if (userJson != null && userJson.isNotEmpty) {
        try { out['user'] = Map<String, dynamic>.from(jsonDecode(userJson) as Map); } catch (_) {}
      }
      out['tab'] = prefs.getInt(_kTab) ?? 0;
      final locCountry = prefs.getString(_kLocCountry);
      if (locCountry != null) {
        out['location_country'] = locCountry;
        out['location_city'] = prefs.getString(_kLocCity) ?? 'الكل';
        out['location_source'] = prefs.getString(_kLocSource) ?? '';
      }
      out['dark_mode'] = prefs.getBool(_kDarkMode) ?? false;
      if (out.length <= 1) {
        // One-time migration from the old temp-file store.
        try {
          final f = File(
              '${Directory.systemTemp.path}${Platform.pathSeparator}kadr_mobile_config.json');
          if (await f.exists()) {
            final txt = await f.readAsString();
            if (txt.isNotEmpty) {
              final legacy = Map<String, dynamic>.from(jsonDecode(txt) as Map);
              if (legacy['base_url'] is String) {
                out['base_url'] = legacy['base_url'];
                await prefs.setString(_kBaseUrl, legacy['base_url'] as String);
              }
              if (legacy['token'] is String) {
                out['token'] = legacy['token'];
                await prefs.setString(_kToken, legacy['token'] as String);
              }
            }
          }
        } catch (_) {}
      }
      return out;
    } catch (_) {}
    return <String, dynamic>{'dark_mode': false};
  }

  /// Random on-device visitor id for privacy-light visitor counting.
  /// The server stores only a hash of it; no IP/personal data.
  static Future<String> visitorId() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      var id = prefs.getString(_kVisitor) ?? '';
      if (id.isEmpty) {
        final rnd = Random.secure();
        id = List.generate(32, (_) => rnd.nextInt(16).toRadixString(16)).join();
        await prefs.setString(_kVisitor, id);
      }
      return id;
    } catch (_) {
      return '';
    }
  }

  /// Random on-device guest id for the support chat thread.
  /// The server stores only a hash of it.
  static Future<String> supportGuestId() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      var id = prefs.getString(_kSupportGuest) ?? '';
      if (id.isEmpty) {
        final rnd = Random.secure();
        id = List.generate(40, (_) => rnd.nextInt(16).toRadixString(16)).join();
        await prefs.setString(_kSupportGuest, id);
      }
      return id;
    } catch (_) {
      return '';
    }
  }

  static Future<void> save({String? baseUrl, String? token, bool? darkMode, Map<String, dynamic>? user, bool clearUser = false, int? tab, String? locationCountry, String? locationCity, String? locationSource}) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      if (baseUrl != null) await prefs.setString(_kBaseUrl, baseUrl);
      if (token != null) {
        if (token.isEmpty) {
          await prefs.remove(_kToken);
        } else {
          await prefs.setString(_kToken, token);
        }
      }
      if (darkMode != null) await prefs.setBool(_kDarkMode, darkMode);
      if (clearUser) await prefs.remove(_kUser);
      if (user != null) await prefs.setString(_kUser, jsonEncode(user));
      if (tab != null) await prefs.setInt(_kTab, tab);
      // Only the chosen country/city names are kept — never coordinates.
      if (locationCountry != null) await prefs.setString(_kLocCountry, locationCountry);
      if (locationCity != null) await prefs.setString(_kLocCity, locationCity);
      if (locationSource != null) await prefs.setString(_kLocSource, locationSource);
    } catch (_) {}
  }
}

class ApiException implements Exception {
  final int statusCode;
  final String message;
  ApiException(this.statusCode, this.message);
  @override
  String toString() => message;
}

class ApiClient {
  String baseUrl;
  String? token;

  ApiClient({this.baseUrl = kDefaultServerUrl});

  String resolveMediaUrl(String? path) {
    if (path == null || path.isEmpty) return '';
    if (path.startsWith('http://') || path.startsWith('https://')) return path;
    final clean = path.startsWith('./') ? path.substring(2) : (path.startsWith('/') ? path.substring(1) : path);
    return '$baseUrl/$clean';
  }

  Future<Map<String, dynamic>> request(
    String path, {
    String method = 'GET',
    Map<String, dynamic>? body,
  }) async {
    final client = HttpClient();
    client.connectionTimeout = const Duration(seconds: 8);
    try {
      final uri = Uri.parse('$baseUrl$path');
      final req = await client.openUrl(method, uri);
      req.headers.contentType = ContentType.json;
      if (token != null && token!.isNotEmpty) {
        req.headers.set('Authorization', 'Bearer $token');
      }
      if (body != null) {
        req.write(jsonEncode(body));
      }
      final resp = await req.close();
      final text = await resp.transform(utf8.decoder).join();
      final data = text.isNotEmpty ? jsonDecode(text) as Map<String, dynamic> : <String, dynamic>{};
      if (resp.statusCode >= 400) {
        throw ApiException(resp.statusCode, data['detail']?.toString() ?? 'حدث خطأ في الاتصال بالسيرفر');
      }
      return data;
    } finally {
      client.close();
    }
  }

  /// Uploads one image file to /api/upload (multipart) and returns its URL.
  Future<String> uploadImage(List<int> bytes, String filename) async =>
      (await uploadMedia(bytes, filename))['url']?.toString() ?? '';

  /// Uploads a photo (up to 8 MB) or a portfolio video (the
  /// photographer's own limit, 50 MB by default)
  /// to /api/upload and returns {url, media_type}.
  Future<Map<String, dynamic>> uploadMedia(List<int> bytes, String filename) async {
    final client = HttpClient();
    client.connectionTimeout = const Duration(seconds: 20);
    try {
      final boundary = 'kadr${DateTime.now().microsecondsSinceEpoch}';
      final req = await client.postUrl(Uri.parse('$baseUrl/api/upload'));
      req.headers.set('Content-Type', 'multipart/form-data; boundary=$boundary');
      if (token != null && token!.isNotEmpty) {
        req.headers.set('Authorization', 'Bearer $token');
      }
      final head = '--$boundary\r\n'
          'Content-Disposition: form-data; name="file"; filename="$filename"\r\n'
          'Content-Type: application/octet-stream\r\n\r\n';
      req.add(utf8.encode(head));
      req.add(bytes);
      req.add(utf8.encode('\r\n--$boundary--\r\n'));
      final resp = await req.close();
      final text = await resp.transform(utf8.decoder).join();
      final data = text.isNotEmpty ? jsonDecode(text) as Map<String, dynamic> : <String, dynamic>{};
      if (resp.statusCode >= 400) {
        throw ApiException(resp.statusCode, data['detail']?.toString() ?? 'تعذر رفع الملف');
      }
      return data;
    } finally {
      client.close();
    }
  }
}

/// Small round photographer profile photo beside the name; falls back to
/// the first letter of the name when no photo is set.
class PhotographerAvatar extends StatelessWidget {
  final ApiClient api;
  final String name;
  final String? avatarUrl;
  final double radius;
  const PhotographerAvatar({
    super.key,
    required this.api,
    required this.name,
    this.avatarUrl,
    this.radius = 22,
  });

  @override
  Widget build(BuildContext context) {
    final url = api.resolveMediaUrl(avatarUrl);
    final initial = name.trim().isEmpty ? '؟' : String.fromCharCode(name.trim().runes.first);
    return CircleAvatar(
      radius: radius,
      backgroundColor: const Color(0xFFB87C32).withValues(alpha: 0.18),
      foregroundImage: url.isEmpty ? null : NetworkImage(url),
      onForegroundImageError: url.isEmpty ? null : (_, _) {},
      child: Text(initial,
          style: TextStyle(
              fontWeight: FontWeight.w800,
              fontSize: radius * 0.8,
              color: const Color(0xFFB87C32))),
    );
  }
}

class KadrApp extends StatefulWidget {
  final bool initialDarkMode;
  const KadrApp({super.key, this.initialDarkMode = false});

  @override
  State<KadrApp> createState() => _KadrAppState();
}

class _KadrAppState extends State<KadrApp> {
  final ApiClient api = ApiClient();
  String brandName = 'كادر';
  String currencyCode = 'EGP';
  String themeId = 'bronze';
  bool darkMode = false;
  Map<String, dynamic>? currentUser;

  @override
  void initState() {
    super.initState();
    darkMode = widget.initialDarkMode;
  }

  String formatPrice(int egp) {
    final curr = kCurrencies[currencyCode] ?? kCurrencies['EGP']!;
    final converted = (egp * curr.rateFromEgp).round();
    final str = converted.toString().replaceAllMapped(
          RegExp(r'(\d{1,3})(?=(\d{3})+(?!\d))'),
          (m) => '${m[1]},',
        );
    return '$str ${curr.symbol}';
  }

  @override
  Widget build(BuildContext context) {
    final accent = kThemes[themeId] ?? const Color(0xFFB87C32);
    final scheme = ColorScheme.fromSeed(
      seedColor: accent,
      brightness: darkMode ? Brightness.dark : Brightness.light,
    );

    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: brandName,
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: scheme,
        scaffoldBackgroundColor: darkMode ? const Color(0xFF111110) : const Color(0xFFFAF8F5),
      ),
      builder: (context, child) {
        return Directionality(
          textDirection: TextDirection.rtl,
          child: child ?? const SizedBox.shrink(),
        );
      },
      home: HomeShell(
        api: api,
        brandName: brandName,
        currencyCode: currencyCode,
        themeId: themeId,
        darkMode: darkMode,
        currentUser: currentUser,
        formatPrice: formatPrice,
        onSettingsChanged: ({String? brand, String? currency, String? theme, bool? dark}) {
          setState(() {
            if (brand != null && brand.isNotEmpty) brandName = brand;
            if (currency != null) currencyCode = currency;
            if (theme != null) themeId = theme;
            if (dark != null) {
              darkMode = dark;
              LocalConfigStore.save(darkMode: dark);
            }
          });
        },
        onUserChanged: (user) => setState(() => currentUser = user),
      ),
    );
  }
}

/// Light banner behind every side-menu item: softer than the menu title
/// banner, with a light-red variant for logout.
class _DrawerBanner extends StatelessWidget {
  final Widget child;
  final bool logout;
  const _DrawerBanner({required this.child, this.logout = false});
  @override
  Widget build(BuildContext context) {
    return Container(
      margin: const EdgeInsets.fromLTRB(16, 3, 16, 3),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: logout
              ? const [Color(0x1AE0655A), Color(0x0DB83A2D)]
              : const [Color(0x1AD9A056), Color(0x0DB87C32)],
        ),
        border: Border.all(
            color: logout ? const Color(0x38E0655A) : const Color(0x2ED9A056)),
        borderRadius: BorderRadius.circular(12),
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(12),
        child: Material(type: MaterialType.transparency, child: child),
      ),
    );
  }
}

class HomeShell extends StatefulWidget {
  final ApiClient api;
  final String brandName;
  final String currencyCode;
  final String themeId;
  final bool darkMode;
  final Map<String, dynamic>? currentUser;
  final String Function(int) formatPrice;
  final void Function({String? brand, String? currency, String? theme, bool? dark}) onSettingsChanged;
  final void Function(Map<String, dynamic>?) onUserChanged;

  const HomeShell({
    super.key,
    required this.api,
    required this.brandName,
    required this.currencyCode,
    required this.themeId,
    required this.darkMode,
    required this.currentUser,
    required this.formatPrice,
    required this.onSettingsChanged,
    required this.onUserChanged,
  });

  @override
  State<HomeShell> createState() => _HomeShellState();
}

class _HomeShellState extends State<HomeShell> with WidgetsBindingObserver {
  int _tab = 0;
  bool _loading = true;
  bool _restoringSession = true;
  bool _connected = false;
  String _category = 'all';
  String _country = 'all';
  String _city = 'الكل';
  bool _detectingLocation = false;
  String _query = '';
  List<Map<String, dynamic>> _photographers = [];
  Timer? _visitorTimer;
  bool _visitorPingStarted = false;
  int _supportUnread = 0;
  Timer? _supportUnreadTimer;
  int _chatUnread = 0;
  int _alertsUnseen = 0;
  String _sort = 'rating';
  String _area = '';
  String _minPrice = '';
  String _maxPrice = '';
  bool _verifiedOnly = false;
  String _minRating = '';
  String? _latestAppVersion;
  String _supportWhatsapp = '';
  bool _guestAuthPopupShown = false;

  /// Red badge on the support entry: unread replies from the team.
  /// Checking must not mark them read; opening the chat does.
  Future<void> _refreshChatAlertsBadges() async {
    if (widget.currentUser == null) return;
    try {
      final chat = await widget.api.request('/api/chat/unread');
      final alerts = await widget.api.request('/api/alerts/unseen');
      final c = (chat['unread'] as num?)?.toInt() ?? 0;
      final a = (alerts['unseen'] as num?)?.toInt() ?? 0;
      if (mounted && (c != _chatUnread || a != _alertsUnseen)) {
        setState(() { _chatUnread = c; _alertsUnseen = a; });
      }
    } catch (_) {}
  }

  Future<void> _refreshSupportUnread() async {
    _refreshChatAlertsBadges();
    try {
      final guestId = await LocalConfigStore.supportGuestId();
      final res = await widget.api.request('/api/support/unread?guest_id=$guestId');
      final n = (res['unread'] as num?)?.toInt() ?? 0;
      if (mounted && n != _supportUnread) setState(() => _supportUnread = n);
    } catch (_) {}
  }

  void _startSupportUnreadPoll() {
    if (_supportUnreadTimer != null) return;
    _refreshSupportUnread();
    _supportUnreadTimer =
        Timer.periodic(const Duration(seconds: 15), (_) => _refreshSupportUnread());
  }

  Future<void> _pingVisit(bool newVisit, {bool leaving = false}) async {
    try {
      final id = await LocalConfigStore.visitorId();
      if (id.isEmpty) return;
      await widget.api.request('/api/visit', method: 'POST', body: {
        'visitor_id': id,
        'source': 'app',
        'new_visit': newVisit,
        'leaving': leaving,
      });
    } catch (_) {}
  }

  void _startVisitorPing() {
    if (_visitorPingStarted) return;
    _visitorPingStarted = true;
    _pingVisit(true);
    // Real-time "visitors now": heartbeat every 5 seconds while open.
    _visitorTimer = Timer.periodic(const Duration(seconds: 5), (_) => _pingVisit(false));
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) {
      _pingVisit(false);
    } else if (state == AppLifecycleState.paused ||
        state == AppLifecycleState.inactive ||
        state == AppLifecycleState.detached) {
      _pingVisit(false, leaving: true);
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _pingVisit(false, leaving: true);
    _visitorTimer?.cancel();
    _supportUnreadTimer?.cancel();
    super.dispose();
  }

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _bootstrap();
  }

  Future<void> _bootstrap() async {
    final cfg = await LocalConfigStore.load();
    final savedUrl = cfg['base_url'] as String?;
    final savedToken = cfg['token'] as String?;
    if (savedUrl != null && savedUrl.isNotEmpty) {
      if (kDefaultServerUrl == 'http://10.0.2.2:4173' || savedUrl != 'http://10.0.2.2:4173') {
        widget.api.baseUrl = savedUrl;
      }
    }
    final savedLocCountry = cfg['location_country'] as String?;
    if (savedLocCountry != null) {
      _country = savedLocCountry;
      _city = cfg['location_city'] as String? ?? 'الكل';
    }
    final savedTab = cfg['tab'] as int? ?? 0;
    if (mounted && savedTab >= 0 && savedTab <= 2) setState(() => _tab = savedTab);
    _startVisitorPing();
    _startSupportUnreadPoll();
    if (savedToken != null && savedToken.isNotEmpty) {
      widget.api.token = savedToken;
      // Show the cached profile immediately; revalidate in the background
      // so reopening/refreshing never flashes the logged-out screen.
      final cachedUser = cfg['user'] as Map<String, dynamic>?;
      if (cachedUser != null) widget.onUserChanged(cachedUser);
      try {
        final me = await widget.api.request('/api/auth/me');
        final user = Map<String, dynamic>.from(me['user'] as Map);
        widget.onUserChanged(user);
        await LocalConfigStore.save(user: user);
      } on ApiException catch (e) {
        // Only an explicit 401 ends the session; network/server errors
        // keep the token and the cached profile.
        if (e.statusCode == 401) {
          widget.api.token = null;
          widget.onUserChanged(null);
          await LocalConfigStore.save(token: '', clearUser: true);
        }
      } catch (_) {
        // Offline or timeout: keep the saved session as-is.
      }
    }
    if (mounted) setState(() => _restoringSession = false);
    await _loadData();
    final restoredUser = widget.currentUser;
    if (mounted && restoredUser != null && restoredUser['email_verified'] == false) {
      await showEmailVerificationDialog(context, widget.api, restoredUser,
          onVerified: (u) async {
        widget.onUserChanged(u);
        await LocalConfigStore.save(user: u);
      });
    }
    // Guest entry popup (same as the website): login / new account,
    // closable with the X on top. Signed-in users never see it.
    await _maybeShowGuestAuthPopup();
    if (savedLocCountry == null && mounted) _promptLocationOnce();
  }

  /// Shown once per app open, only when nobody is signed in (no saved
  /// user and no token, checked after the session restore above so a
  /// signed-in user never sees a flash of it). The X on top closes it;
  /// nothing in it tells the guest they can keep browsing unsigned.
  Future<void> _maybeShowGuestAuthPopup() async {
    if (_guestAuthPopupShown || !mounted) return;
    if (widget.currentUser != null) return;
    final token = widget.api.token;
    if (token != null && token.isNotEmpty) return;
    _guestAuthPopupShown = true;
    await showDialog<void>(
      context: context,
      barrierDismissible: true,
      builder: (ctx) => Dialog(
        insetPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 24),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
        child: ConstrainedBox(
          constraints: BoxConstraints(
            maxHeight: MediaQuery.of(ctx).size.height * 0.88,
          ),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(8, 8, 20, 0),
                child: Row(
                  children: [
                    const Expanded(
                      child: Text(
                        'تسجيل الدخول أو إنشاء حساب',
                        style: TextStyle(fontSize: 19, fontWeight: FontWeight.w800),
                      ),
                    ),
                    IconButton(
                      icon: const Icon(Icons.close),
                      tooltip: 'إغلاق',
                      onPressed: () => Navigator.of(ctx).pop(),
                    ),
                  ],
                ),
              ),
              const Padding(
                padding: EdgeInsets.fromLTRB(20, 4, 20, 0),
                child: Align(
                  alignment: AlignmentDirectional.centerStart,
                  child: Text('أهلًا بيك في كادر 👋 سجّل دخولك أو اعمل حساب جديد.'),
                ),
              ),
              Flexible(
                child: LoginPromptView(
                  api: widget.api,
                  popup: true,
                  onLoggedIn: (user) async {
                    await LocalConfigStore.save(
                        token: widget.api.token ?? '', user: user);
                    widget.onUserChanged(user);
                  },
                  onCompleted: () {
                    if (Navigator.of(ctx).canPop()) Navigator.of(ctx).pop();
                  },
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  void _saveLocationChoice(String source) {
    LocalConfigStore.save(
      locationCountry: _country,
      locationCity: _city,
      locationSource: source,
    );
  }

  void _locationSnack(String message) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
  }

  /// First open only (like Noon/Olx): explain, then ask the system for
  /// the location permission and auto-select country/city. Declining is
  /// remembered; manual choice always stays available.
  Future<void> _promptLocationOnce() async {
    final go = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('فعّل موقعك'),
        content: const Text(
            'عشان نعرضلك مصورين قريبين منك، هنحدد دولتك ومدينتك تلقائيًا. إحداثيات موقعك لا تغادر جهازك، وتقدر تختار يدويًا في أي وقت.'),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(ctx).pop(false),
            child: const Text('مش دلوقتي'),
          ),
          FilledButton(
            onPressed: () => Navigator.of(ctx).pop(true),
            child: const Text('حدد موقعي'),
          ),
        ],
      ),
    );
    if (go == true) {
      await _detectLocation();
    } else {
      _saveLocationChoice('dismissed');
    }
  }

  Future<void> _detectLocation() async {
    if (_detectingLocation) return;
    setState(() => _detectingLocation = true);
    try {
      final res = await const MethodChannel('kadr/location')
          .invokeMapMethod<String, dynamic>('getCurrentPosition');
      final lat = (res?['lat'] as num?)?.toDouble();
      final lng = (res?['lng'] as num?)?.toDouble();
      final hit = (lat == null || lng == null) ? null : nearestSupportedCity(lat, lng);
      if (hit == null) {
        _saveLocationChoice('dismissed');
        _locationSnack('موقعك بعيد عن الدول المتاحة حاليًا، اختر دولتك ومدينتك يدويًا');
      } else {
        setState(() {
          _country = hit.country;
          _city = hit.city;
        });
        _saveLocationChoice('auto');
        _locationSnack('تم تحديد موقعك: ${hit.city}، ${countryByCode(hit.country).name}');
        await _loadData();
      }
    } on PlatformException {
      // Permission denied or location off: manual choice, no nagging.
      _saveLocationChoice('dismissed');
      _locationSnack('تعذر تحديد موقعك، اختر دولتك ومدينتك يدويًا');
    } catch (_) {
      _saveLocationChoice('dismissed');
      _locationSnack('تعذر تحديد موقعك، اختر دولتك ومدينتك يدويًا');
    } finally {
      if (mounted) setState(() => _detectingLocation = false);
    }
  }

  List<Map<String, dynamic>> _sampleFallback() => [
        {
          'id': 'youssef-mansoury',
          'name': 'يوسف المنصوري',
          'specialty': 'weddings',
          'specialty_label': 'أفراح ومناسبات',
          'country': 'EG',
          'country_name': 'مصر',
          'city': 'القاهرة',
          'area': 'التجمع الخامس',
          'phone_display': '010 2847 9315',
          'rating': 4.7,
          'review_count': 3,
          'min_price_egp': 4500,
          'bio': 'مصور أفراح وكتب كتاب بأسلوب وثائقي دافئ وإضاءة طبيعية.',
          'packages': [
            {'id': 1, 'name': 'باقة كتب الكتاب', 'price_egp': 4500, 'duration': '3 ساعات'},
            {'id': 2, 'name': 'باقة الفرح الكاملة', 'price_egp': 9500, 'duration': '8 ساعات'},
          ],
          'availability': [
            {'date': '2027-01-05', 'status': 'booked', 'note': 'حجز مؤكد'},
          ],
          'reviews': [
            {'author': 'أحمد سالم', 'rating': 5, 'comment': 'تعامل راقٍ والتزام بالمواعيد.'},
          ],
        },
        {
          'id': 'salma-abdelrahman',
          'name': 'سلمى عبدالرحمن',
          'specialty': 'portrait',
          'specialty_label': 'بورتريه وفاشون',
          'country': 'EG',
          'country_name': 'مصر',
          'city': 'الإسكندرية',
          'area': 'كفر عبده',
          'phone_display': '012 7610 4482',
          'rating': 5.0,
          'review_count': 2,
          'min_price_egp': 1800,
          'bio': 'مصورة بورتريه وبراندات أزياء محلية بإضاءة ناعمة.',
          'packages': [
            {'id': 3, 'name': 'جلسة بورتريه', 'price_egp': 1800, 'duration': 'ساعتان'},
            {'id': 4, 'name': 'باقة صناع المحتوى', 'price_egp': 3400, 'duration': '4 ساعات'},
          ],
          'availability': [],
          'reviews': [
            {'author': 'لينا الشافعي', 'rating': 5, 'comment': 'أول مرة أحب كل صوري بدون استثناء!'},
          ],
        },
      ];

  Future<void> _loadData() async {
    setState(() => _loading = true);
    try {
      final settings = await widget.api.request('/api/settings');
      final latest = settings['app_version'] as String?;
      final wa = (settings['support_whatsapp'] as String? ?? '').replaceAll(RegExp(r'\D'), '');
      if (mounted && (latest != _latestAppVersion || wa != _supportWhatsapp)) {
        setState(() { _latestAppVersion = latest; _supportWhatsapp = wa; });
      }
      widget.onSettingsChanged(
        brand: settings['brand_name'] as String?,
        currency: settings['currency'] as String?,
        theme: settings['theme'] as String?,
      );
      final res = await widget.api.request('/api/photographers?category=$_category&country=$_country&city=${Uri.encodeComponent(_city)}&q=${Uri.encodeComponent(_query)}&sort=$_sort&area=${Uri.encodeComponent(_area)}&min_price=${int.tryParse(_minPrice) ?? 0}&max_price=${int.tryParse(_maxPrice) ?? 0}&verified_only=$_verifiedOnly&min_rating=${double.tryParse(_minRating) ?? 0}&near_country=${_country == 'all' ? '' : _country}&near_city=${_city == 'الكل' ? '' : Uri.encodeComponent(_city)}');
      final list = (res['photographers'] as List<dynamic>)
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList();
      if (!mounted) return;
      setState(() {
        _photographers = list;
        _connected = true;
        _loading = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _photographers = _sampleFallback().where((p) {
          final matchCat = _category == 'all' || ((p['specialties'] as List<dynamic>?)?.contains(_category) ?? p['specialty'] == _category);
          final matchCountry = _country == 'all' || p['country'] == _country;
          final matchCity = _city == 'الكل' || p['city'] == _city;
          final matchQ = _query.isEmpty || p['name'].toString().contains(_query);
          return matchCat && matchCountry && matchCity && matchQ;
        }).toList();
        _connected = false;
        _loading = false;
      });
    }
  }

  Future<void> _saveCurrentAlert() async {
    if (widget.currentUser == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('سجّل الدخول الأول عشان تحفظ تنبيه')),
      );
      setState(() => _tab = 1);
      return;
    }
    try {
      final res = await widget.api.request('/api/alerts', method: 'POST', body: {
        'country': _country == 'all' ? '' : _country,
        'city': _city == 'الكل' ? '' : _city,
        'area': _area,
        'specialty': _category == 'all' ? '' : _category,
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(
          content: Text(res['created'] == true
              ? 'اتحفظ التنبيه! هنعرفك أول ما ينضم مصور جديد هنا'
              : 'التنبيه ده محفوظ عندك من قبل'),
        ));
      }
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
    }
  }

  void _openProfile(Map<String, dynamic> summary) {
    Navigator.of(context).push(
      MaterialPageRoute<void>(
        builder: (_) => ProfileScreen(
          api: widget.api,
          summary: summary,
          formatPrice: widget.formatPrice,
          currentUser: widget.currentUser,
          onDataChanged: _loadData,
        ),
      ),
    );
  }

  Widget _buildExploreTab() {
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 10, 16, 0),
          child: InkWell(
            onTap: () => setState(() => _tab = 2),
            borderRadius: BorderRadius.circular(12),
            child: Container(
              width: double.infinity,
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              decoration: BoxDecoration(
                color: _connected
                    ? Colors.green.withValues(alpha: 0.12)
                    : Theme.of(context).colorScheme.secondaryContainer,
                borderRadius: BorderRadius.circular(12),
              ),
              child: Row(
                children: [
                  Icon(
                    _connected ? Icons.cloud_done : Icons.cloud_off,
                    size: 18,
                    color: _connected ? Colors.green : Theme.of(context).colorScheme.onSecondaryContainer,
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      _connected
                          ? (widget.currentUser?['role'] == 'admin'
                              ? 'متصل لحظياً بالسيرفر (${widget.api.baseUrl})'
                              : 'متصل لحظياً بمنصة كادر')
                          : (widget.currentUser?['role'] == 'admin'
                              ? 'وضع معاينة محلي — اضغط هنا لوضع رابط موقعك وربط التطبيق بقاعدة البيانات.'
                              : 'وضع معاينة محلي — تعذر الاتصال بالمنصة حاليًا.'),
                      style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 10, 16, 0),
          child: Row(
            children: [
              const Icon(Icons.location_on, size: 18),
              const SizedBox(width: 6),
              Expanded(
                child: Text(
                  _country == 'all'
                      ? 'كل الدول'
                      : '${_city != 'الكل' ? '$_city، ' : ''}${countryByCode(_country).name}',
                  style: const TextStyle(fontWeight: FontWeight.w700),
                ),
              ),
              TextButton.icon(
                onPressed: _detectingLocation ? null : _detectLocation,
                icon: const Icon(Icons.my_location, size: 16),
                label: Text(_detectingLocation
                    ? 'جاري تحديد موقعك…'
                    : (_country == 'all' ? 'حدد موقعي' : 'تحديث موقعي')),
              ),
            ],
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 10, 16, 8),
          child: TextField(
            decoration: InputDecoration(
              hintText: 'ابحث باسم المصور أو التخصص...',
              prefixIcon: const Icon(Icons.search),
              filled: true,
              border: OutlineInputBorder(
                borderRadius: BorderRadius.circular(14),
                borderSide: BorderSide.none,
              ),
            ),
            onSubmitted: (val) {
              _query = val.trim();
              _loadData();
            },
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
          child: Row(
            children: [
              Expanded(
                child: DropdownButtonFormField<String>(
                  initialValue: _country,
                  isExpanded: true,
                  decoration: const InputDecoration(labelText: 'الدولة', border: OutlineInputBorder(), isDense: true),
                  items: [
                    const DropdownMenuItem(value: 'all', child: Text('كل الدول')),
                    ...kCountries.map((c) => DropdownMenuItem(value: c.code, child: Text(c.name))),
                  ],
                  onChanged: (v) {
                    _country = v ?? 'all';
                    _city = 'الكل';
                    _saveLocationChoice('manual');
                    _loadData();
                  },
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: DropdownButtonFormField<String>(
                  initialValue: _city,
                  isExpanded: true,
                  decoration: const InputDecoration(labelText: 'المدينة', border: OutlineInputBorder(), isDense: true),
                  items: [
                    const DropdownMenuItem(value: 'الكل', child: Text('كل المدن')),
                    ...(<String>{
                      if (_city != 'الكل') _city,
                      ...(_country == 'all'
                          ? _photographers.map((x) => x['city'].toString())
                          : countryByCode(_country).cities),
                    }).map((c) => DropdownMenuItem(value: c, child: Text(c))),
                  ],
                  onChanged: (v) {
                    _city = v ?? 'الكل';
                    _saveLocationChoice('manual');
                    _loadData();
                  },
                ),
              ),
            ],
          ),
        ),
        SizedBox(
          height: 44,
          child: ListView.separated(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 16),
            itemCount: kCategories.length,
            separatorBuilder: (_, _) => const SizedBox(width: 8),
            itemBuilder: (_, idx) {
              final cat = kCategories[idx];
              final selected = _category == cat['id'];
              return ChoiceChip(
                label: Text(cat['label']!),
                selected: selected,
                onSelected: (_) {
                  _category = cat['id']!;
                  _loadData();
                },
              );
            },
          ),
        ),
        ExpansionTile(
          title: const Text('فلاتر متقدمة', style: TextStyle(fontWeight: FontWeight.w700)),
          childrenPadding: const EdgeInsets.fromLTRB(16, 0, 16, 10),
          children: [
            Row(children: [
              Expanded(
                child: DropdownButtonFormField<String>(
                  initialValue: _sort,
                  isExpanded: true,
                  decoration: const InputDecoration(labelText: 'الترتيب', border: OutlineInputBorder(), isDense: true),
                  items: const [
                    DropdownMenuItem(value: 'rating', child: Text('الأعلى تقييماً')),
                    DropdownMenuItem(value: 'near', child: Text('الأقرب لي')),
                    DropdownMenuItem(value: 'newest', child: Text('الأحدث')),
                    DropdownMenuItem(value: 'price-asc', child: Text('الأقل سعراً')),
                    DropdownMenuItem(value: 'price-desc', child: Text('الأعلى سعراً')),
                    DropdownMenuItem(value: 'exp', child: Text('الأكثر خبرة')),
                    DropdownMenuItem(value: 'reviews', child: Text('الأكثر تقييمات')),
                  ],
                  onChanged: (v) { _sort = v ?? 'rating'; _loadData(); },
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: DropdownButtonFormField<String>(
                  initialValue: _area.isEmpty ? '' : _area,
                  isExpanded: true,
                  decoration: const InputDecoration(labelText: 'المنطقة', border: OutlineInputBorder(), isDense: true),
                  items: [
                    const DropdownMenuItem(value: '', child: Text('كل المناطق')),
                    ...(<String>{
                      if (_area.isNotEmpty) _area,
                      ..._photographers.map((x) => (x['area'] ?? '').toString()).where((a) => a.isNotEmpty),
                    }).map((a) => DropdownMenuItem(value: a, child: Text(a))),
                  ],
                  onChanged: (v) { _area = v ?? ''; _loadData(); },
                ),
              ),
            ]),
            const SizedBox(height: 10),
            Row(children: [
              Expanded(child: TextField(
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'السعر من', border: OutlineInputBorder(), isDense: true),
                onSubmitted: (v) { _minPrice = v.trim(); _loadData(); },
              )),
              const SizedBox(width: 10),
              Expanded(child: TextField(
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'السعر لحد', border: OutlineInputBorder(), isDense: true),
                onSubmitted: (v) { _maxPrice = v.trim(); _loadData(); },
              )),
              const SizedBox(width: 10),
              Expanded(
                child: DropdownButtonFormField<String>(
                  initialValue: _minRating,
                  isExpanded: true,
                  decoration: const InputDecoration(labelText: 'أقل تقييم', border: OutlineInputBorder(), isDense: true),
                  items: const [
                    DropdownMenuItem(value: '', child: Text('أي تقييم')),
                    DropdownMenuItem(value: '3', child: Text('3★ فأكثر')),
                    DropdownMenuItem(value: '4', child: Text('4★ فأكثر')),
                    DropdownMenuItem(value: '4.5', child: Text('4.5★ فأكثر')),
                  ],
                  onChanged: (v) { _minRating = v ?? ''; _loadData(); },
                ),
              ),
            ]),
            Row(children: [
              const Text('موثّق بس', style: TextStyle(fontWeight: FontWeight.w700)),
              Switch(value: _verifiedOnly, onChanged: (v) { setState(() => _verifiedOnly = v); _loadData(); }),
              const Spacer(),
              FilledButton.icon(
                onPressed: _saveCurrentAlert,
                icon: const Icon(Icons.notifications_active_outlined, size: 18),
                label: const Text('نبّهني بمصور جديد هنا'),
              ),
            ]),
          ],
        ),
        const SizedBox(height: 8),
        Expanded(
          child: _loading
              ? const Center(child: CircularProgressIndicator())
              : RefreshIndicator(
                  onRefresh: _loadData,
                  child: ListView.builder(
                    padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
                    itemCount: _photographers.length,
                    itemBuilder: (_, idx) {
                      final p = _photographers[idx];
                      final minPrice = (p['min_price_egp'] as num?)?.toInt() ?? 0;
                      final coverUrl = _connected ? widget.api.resolveMediaUrl(p['cover']?.toString()) : '';
                      return Card(
                        clipBehavior: Clip.antiAlias,
                        margin: const EdgeInsets.only(bottom: 14),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
                        child: InkWell(
                          onTap: () => _openProfile(p),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              if (coverUrl.isNotEmpty)
                                AspectRatio(
                                  aspectRatio: 16 / 9,
                                  child: Image.network(
                                    coverUrl,
                                    fit: BoxFit.cover,
                                    errorBuilder: (_, _, _) => Container(
                                      color: Theme.of(context).colorScheme.surfaceContainerHighest,
                                      child: const Center(child: Icon(Icons.photo_camera, size: 36)),
                                    ),
                                  ),
                                ),
                              Padding(
                                padding: const EdgeInsets.all(14),
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    // Profile photo immediately before the name.
                                    Row(
                                      children: [
                                        PhotographerAvatar(
                                          api: widget.api,
                                          name: p['name'].toString(),
                                          avatarUrl: p['avatar_url']?.toString(),
                                        ),
                                        const SizedBox(width: 10),
                                        Expanded(
                                          child: Row(
                                            children: [
                                              Flexible(
                                                child: Text(
                                                  p['name'].toString(),
                                                  style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w800),
                                                  overflow: TextOverflow.ellipsis,
                                                ),
                                              ),
                                              if (isVerified(p)) ...[
                                                const SizedBox(width: 4),
                                                const VerifiedBadge(),
                                              ],
                                              if (isCooperative(p)) ...[
                                                const SizedBox(width: 4),
                                                CooperativeBadge(label: cooperativeLabel(p), color: cooperativeColor(p)),
                                              ],
                                              if (isFeatured(p)) ...[
                                                const SizedBox(width: 6),
                                                const Chip(
                                                  avatar: Icon(Icons.star, size: 14, color: Colors.amber),
                                                  label: Text('مصور مميز', style: TextStyle(fontSize: 11)),
                                                  visualDensity: VisualDensity.compact,
                                                ),
                                              ],
                                              if (isShowcase(p)) ...[
                                                const SizedBox(width: 6),
                                                const Chip(
                                                  label: Text('عرض مبدئي', style: TextStyle(fontSize: 11)),
                                                  visualDensity: VisualDensity.compact,
                                                ),
                                              ],
                                            ],
                                          ),
                                        ),
                                        Chip(
                                          avatar: const Icon(Icons.star, size: 16, color: Colors.amber),
                                          label: Text('${p['rating']} (${p['review_count']})'),
                                          visualDensity: VisualDensity.compact,
                                        ),
                                      ],
                                    ),
                                    Text(
                                      '${specialtiesLabel(p)} · ${locationLabel(p)}',
                                      style: TextStyle(color: Theme.of(context).colorScheme.outline),
                                    ),
                                    const SizedBox(height: 6),
                                    Text(
                                      p['bio']?.toString() ?? '',
                                      maxLines: 2,
                                      overflow: TextOverflow.ellipsis,
                                    ),
                                    const SizedBox(height: 10),
                                    Row(
                                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                      children: [
                                        Text(
                                          'تبدأ من ${widget.formatPrice(minPrice)}',
                                          style: const TextStyle(fontWeight: FontWeight.w800),
                                        ),
                                        TextButton.icon(
                                          onPressed: () {
                                            Clipboard.setData(ClipboardData(text: p['phone_display'].toString()));
                                            ScaffoldMessenger.of(context).showSnackBar(
                                              SnackBar(content: Text('تم نسخ الرقم: ${p['phone_display']}')),
                                            );
                                          },
                                          icon: const Icon(Icons.phone, size: 16),
                                          label: Directionality(
                                            textDirection: TextDirection.ltr,
                                            child: Text(p['phone_display'].toString()),
                                          ),
                                        ),
                                      ],
                                    ),
                                    const SizedBox(height: 8),
                                    Align(
                                      alignment: AlignmentDirectional.centerStart,
                                      child: FilledButton.icon(
                                        onPressed: () => _openProfile(p),
                                        icon: const Icon(Icons.person_outline, size: 16),
                                        label: const Text('دخول البروفايل'),
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ),
                        ),
                      );
                    },
                  ),
                ),
        ),
      ],
    );
  }

  Widget _buildDashboardTab() {
    if (_restoringSession && widget.currentUser == null) {
      return const Center(child: CircularProgressIndicator());
    }
    if (widget.currentUser == null) {
      return LoginPromptView(
        api: widget.api,
        onLoggedIn: (user) async {
          await LocalConfigStore.save(token: widget.api.token ?? '', user: user);
          widget.onUserChanged(user);
        },
      );
    }
    return DashboardScreen(
      api: widget.api,
      user: widget.currentUser!,
      formatPrice: widget.formatPrice,
      onRefreshCatalog: _loadData,
    );
  }

  Widget _buildSettingsTab() {
    return SettingsAndLinkView(
      api: widget.api,
      isAdmin: ((widget.currentUser?['permissions'] as List<dynamic>?) ?? []).contains('settings'),
      brandName: widget.brandName,
      currencyCode: widget.currencyCode,
      themeId: widget.themeId,
      darkMode: widget.darkMode,
      connected: _connected,
      supportWhatsapp: _supportWhatsapp,
      onSettingsChanged: widget.onSettingsChanged,
      onReconnect: _loadData,
    );
  }

  @override
  Widget build(BuildContext context) {
    final pages = [_buildExploreTab(), _buildDashboardTab(), _buildSettingsTab()];
    String? ownAvatarUrl;
    for (final photographer in _photographers) {
      if (photographer['id'] == widget.currentUser?['photographer_id']) {
        ownAvatarUrl = photographer['avatar_url']?.toString();
        break;
      }
    }
    return Scaffold(
      appBar: AppBar(
        title: Row(
          children: [
            // Guests see the logo with «كادر» beside it. Signed in, the
            // profile photo takes the Kadr logo's place at the top with
            // «كادر - أول اسم» right after it, first name fully visible.
            if (widget.currentUser != null) ...[
              PhotographerAvatar(
                api: widget.api,
                name: widget.currentUser!['name']?.toString() ?? '',
                avatarUrl: ownAvatarUrl,
                radius: 17,
              ),
              const SizedBox(width: 8),
              Flexible(
                child: Text(
                  '${widget.brandName} - ${(widget.currentUser!['name']?.toString() ?? '').trim().split(RegExp(r'\s+')).first}',
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(
                      fontSize: 15,
                      fontWeight: FontWeight.w800,
                      color: Color(0xFFD9A056)),
                ),
              ),
            ] else ...[
              const KadrLogoMark(),
              const SizedBox(width: 10),
              Text(widget.brandName, style: const TextStyle(fontWeight: FontWeight.w800)),
            ],
          ],
        ),
        actions: [
          Builder(
            builder: (context) => IconButton(
              icon: const Icon(Icons.menu),
              tooltip: 'القائمة',
              onPressed: () => Scaffold.of(context).openEndDrawer(),
            ),
          ),
        ],
      ),
      endDrawer: Drawer(
        child: SafeArea(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Container(
                margin: const EdgeInsets.fromLTRB(16, 16, 16, 4),
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
                decoration: BoxDecoration(
                  gradient: const LinearGradient(
                    colors: [Color(0x47D9A056), Color(0x1FB87C32)],
                  ),
                  border: Border.all(color: const Color(0x73D9A056)),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: const Text('القائمة', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
              ),
              Container(
                height: 6,
                margin: const EdgeInsets.fromLTRB(20, 4, 20, 10),
                decoration: BoxDecoration(
                  gradient: const LinearGradient(
                    colors: [Color(0xFFD9A056), Color(0xFFB87C32), Colors.transparent],
                  ),
                  borderRadius: BorderRadius.circular(999),
                ),
              ),
              // Menu items scroll; logout stays pinned below so it is
              // always visible however many items the menu grows to.
              Expanded(
                child: ListView(
                  padding: const EdgeInsets.only(bottom: 8),
                  children: [
              _DrawerBanner(child: ListTile(
                contentPadding: const EdgeInsets.symmetric(horizontal: 16),
                leading: Row(mainAxisSize: MainAxisSize.min, children: [Container(width: 8, height: 8, decoration: const BoxDecoration(color: Color(0xFFD9A056), shape: BoxShape.circle)), const SizedBox(width: 10), const Icon(Icons.home_outlined)]),
                title: const Text('الصفحة الرئيسية'),
                onTap: () {
                  Navigator.pop(context);
                  setState(() => _tab = 0);
                  showDialog<void>(
                    context: context,
                    builder: (_) => AlertDialog(
                      title: const Text('كادر — منصة المصورين'),
                      content: const Text(
                        'كادر منصة مجانية بتجمع المصور والعميل في مكان واحد ومن غير رسوم: '
                        'العميل يدور على مصور في بلده ومدينته، يشوف شغله وباقاته وتقييماته، '
                        'ويتواصل معاه أو يحجز مباشرة.\n\n'
                        'هدفنا إن المصور يوصل للعميل بسهولة، والعميل يوصل للمصور المناسب بثقة، '
                        'في 25 دولة عربية وشرق أوسط، بالعربي والإنجليزي.',
                      ),
                      actions: [
                        TextButton(onPressed: () => Navigator.pop(context), child: const Text('ابدأ التصفح')),
                      ],
                    ),
                  );
                },
              )),
              _DrawerBanner(child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                child: Row(
                  children: [
                    Container(
                      width: 8,
                      height: 8,
                      decoration: const BoxDecoration(color: Color(0xFFD9A056), shape: BoxShape.circle),
                    ),
                    const SizedBox(width: 10),
                    const Text('نوع العملة', style: TextStyle(fontWeight: FontWeight.w700)),
                    const Spacer(),
                    DropdownButton<String>(
                      value: widget.currencyCode,
                      underline: const SizedBox.shrink(),
                      style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 16),
                      // Closed: abbreviation opposite «نوع العملة» only.
                      // Opened list: full currency names (جنيه مصري…).
                      selectedItemBuilder: (context) => kCurrencies.values
                          .map((c) => Center(child: Text(c.symbol)))
                          .toList(),
                      items: kCurrencies.values
                          .map((c) => DropdownMenuItem(value: c.code, child: Text(c.label)))
                          .toList(),
                      onChanged: (v) {
                        if (v != null) widget.onSettingsChanged(currency: v);
                      },
                    ),
                  ],
                ),
              )),
              if (appUpdateAvailable(_latestAppVersion))
              _DrawerBanner(child: ListTile(
                contentPadding: const EdgeInsets.symmetric(horizontal: 16),
                leading: Row(mainAxisSize: MainAxisSize.min, children: [Container(width: 8, height: 8, decoration: const BoxDecoration(color: Color(0xFFD9A056), shape: BoxShape.circle)), const SizedBox(width: 10), const Icon(Icons.download_outlined)]),
                title: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Text('حدّث التطبيق'),
                    const SizedBox(width: 8),
                    Text(_latestAppVersion!, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700)),
                  ],
                ),
                onTap: () => launchUrl(
                  apkDownloadUrl(_latestAppVersion),
                  mode: LaunchMode.externalApplication,
                ),
              )),
              _DrawerBanner(child: ListTile(
                contentPadding: const EdgeInsets.symmetric(horizontal: 16),
                leading: Row(mainAxisSize: MainAxisSize.min, children: [Container(width: 8, height: 8, decoration: const BoxDecoration(color: Color(0xFFD9A056), shape: BoxShape.circle)), const SizedBox(width: 10), const Icon(Icons.movie_creation_outlined)]),
                title: const Text('🎬 نزّل Kadr Cut'),
                onTap: () => launchUrl(
                  Uri.parse('$kDefaultServerUrl/download/kadr-cut-app-1.0.0.apk'),
                  mode: LaunchMode.externalApplication,
                ),
              )),
              _DrawerBanner(child: ListTile(
                contentPadding: const EdgeInsets.symmetric(horizontal: 16),
                leading: Row(mainAxisSize: MainAxisSize.min, children: [Container(width: 8, height: 8, decoration: const BoxDecoration(color: Color(0xFFD9A056), shape: BoxShape.circle)), const SizedBox(width: 10), const Icon(Icons.gavel_outlined)]),
                title: const Text('شروط الاستخدام وحقوق الملكية'),
                onTap: () {
                  Navigator.pop(context);
                  showDialog<void>(
                    context: context,
                    builder: (_) => AlertDialog(
                      title: const Text('شروط الاستخدام وحقوق الملكية'),
                      content: const SingleChildScrollView(
                        child: Text(
                          'اسم كادر واللوجو وتصميم المنصة ونصوصها وكودها مملوكة لصاحب المنصة منتصر، وكل الحقوق محفوظة. '
                          'لا يجوز نسخ المنصة أو تقليدها أو استخدام الاسم أو اللوجو تجاريًا من غير إذن كتابي مسبق.\n\n'
                          'صور معارض الأعمال ومحتوى المستخدمين يظل ملكًا لأصحابه. '
                          'كادر بتجمع المصور والعميل من غير رسوم، والاتفاق والدفع بينهما مباشرة، وكادر ليست طرفًا في اتفاقهما.\n\n'
                          '© 2026 كادر — كل الحقوق محفوظة',
                        ),
                      ),
                      actions: [
                        TextButton(onPressed: () => Navigator.pop(context), child: const Text('تمام')),
                      ],
                    ),
                  );
                },
              )),
              _DrawerBanner(child: ListTile(
                contentPadding: const EdgeInsets.symmetric(horizontal: 16),
                leading: Row(mainAxisSize: MainAxisSize.min, children: [Container(width: 8, height: 8, decoration: const BoxDecoration(color: Color(0xFFD9A056), shape: BoxShape.circle)), const SizedBox(width: 10), const Icon(Icons.chat_bubble_outline)]),
                title: Row(mainAxisSize: MainAxisSize.min, children: [
                  const Text('محادثاتي'),
                  if (_chatUnread > 0) ...[
                    const SizedBox(width: 8),
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 2),
                      decoration: BoxDecoration(color: const Color(0xFFC0392B), borderRadius: BorderRadius.circular(999)),
                      child: Text(_chatUnread > 99 ? '99+' : '$_chatUnread',
                          style: const TextStyle(color: Colors.white, fontSize: 12, fontWeight: FontWeight.w800)),
                    ),
                  ],
                ]),
                onTap: () async {
                  Navigator.pop(context);
                  if (widget.currentUser == null) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(content: Text('سجّل الدخول الأول عشان تشوف محادثاتك')),
                    );
                    setState(() => _tab = 1);
                    return;
                  }
                  await Navigator.push(context,
                      MaterialPageRoute(builder: (_) => ChatListScreen(api: widget.api)));
                  _refreshChatAlertsBadges();
                },
              )),
              if (widget.currentUser != null)
                _DrawerBanner(child: ListTile(
                  contentPadding: const EdgeInsets.symmetric(horizontal: 16),
                  leading: Container(width: 8, height: 8, decoration: const BoxDecoration(color: Color(0xFFD9A056), shape: BoxShape.circle)),
                  title: const FittedBox(fit: BoxFit.scaleDown, alignment: AlignmentDirectional.centerStart, child: Text('كود الدعوة ومستوى العلامة', maxLines: 1, softWrap: false)),
                  trailing: Icon(Icons.star, size: 22, color: kBadgeColors[cooperativeColor(widget.currentUser!)] ?? const Color(0xFFF5C518)),
                  subtitle: Text(
                    'دعواتك ${widget.currentUser!['referral_count'] ?? 0} من ${widget.currentUser!['referral_next_goal'] ?? widget.currentUser!['referral_goal'] ?? 5}',
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                  onTap: () {
                    final u = widget.currentUser!;
                    final code = (u['referral_code'] ?? '').toString();
                    final count = (u['referral_count'] as num?)?.toInt() ?? 0;
                    final goal = (u['referral_next_goal'] as num?)?.toInt() ??
                        (u['referral_goal'] as num?)?.toInt() ??
                        5;
                    final link =
                        'https://kadrplatform.pythonanywhere.com/?ref=$code';
                    Navigator.pop(context);
                    showDialog<void>(
                      context: context,
                      builder: (ctx) => AlertDialog(
                        title: const Text('كود الدعوة ومستوى العلامة'),
                        content: Column(
                          mainAxisSize: MainAxisSize.min,
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Center(
                              child: u['cooperative'] == true
                                  ? CooperativeBadge(
                                      label: cooperativeLabel(u),
                                      color: cooperativeColor(u),
                                      size: 26)
                                  : Text('لسه مفيش علامة — بتبدأ من $goal دعوات',
                                      textAlign: TextAlign.center,
                                      style: const TextStyle(
                                          fontWeight: FontWeight.w800)),
                            ),
                            const SizedBox(height: 16),
                            const Text('كود الدعوة بتاعك',
                                style: TextStyle(fontWeight: FontWeight.w700)),
                            const SizedBox(height: 6),
                            Container(
                              padding: const EdgeInsets.symmetric(
                                  horizontal: 12, vertical: 10),
                              decoration: BoxDecoration(
                                border: Border.all(
                                    color: const Color(0xFFD9A056), width: 1.5),
                                borderRadius: BorderRadius.circular(14),
                                color: const Color(0xFFD9A056)
                                    .withValues(alpha: 0.12),
                              ),
                              child: Row(children: [
                                Expanded(
                                  child: Text(code,
                                      textDirection: TextDirection.ltr,
                                      textAlign: TextAlign.center,
                                      maxLines: 1,
                                      overflow: TextOverflow.ellipsis,
                                      style: const TextStyle(
                                          fontSize: 20,
                                          fontWeight: FontWeight.w900,
                                          letterSpacing: 1)),
                                ),
                                IconButton(
                                  icon: const Icon(Icons.copy),
                                  tooltip: 'نسخ الرابط',
                                  onPressed: () async {
                                    await Clipboard.setData(
                                        ClipboardData(text: link));
                                    if (ctx.mounted) {
                                      ScaffoldMessenger.of(ctx).showSnackBar(
                                          const SnackBar(
                                              content:
                                                  Text('اتنسخ رابط الدعوة')));
                                    }
                                  },
                                ),
                              ]),
                            ),
                            const SizedBox(height: 18),
                            Row(
                              mainAxisAlignment:
                                  MainAxisAlignment.spaceBetween,
                              children: [
                                const Text('دعواتك',
                                    style:
                                        TextStyle(fontWeight: FontWeight.w800)),
                                Text('$count / $goal',
                                    textDirection: TextDirection.ltr,
                                    style: const TextStyle(
                                        fontWeight: FontWeight.w800)),
                              ],
                            ),
                            const SizedBox(height: 8),
                            LinearProgressIndicator(
                              value: goal == 0
                                  ? 1
                                  : (count / goal).clamp(0.0, 1.0),
                              minHeight: 10,
                              borderRadius: BorderRadius.circular(999),
                              color: const Color(0xFFD9A056),
                            ),
                            const SizedBox(height: 8),
                            Text(u['referral_next_goal'] != null
                                ? 'فاضل ${u['referral_remaining'] ?? 0} على العلامة ال${u['referral_next_color_label'] ?? ''}.'
                                : 'إنت في أعلى مستوى: العلامة الدهبي!'),
                            const SizedBox(height: 12),
                            const Text(
                                'ابعته لصحابك، وكل ما حد يسجل بيه دعواتك تزيد ولون علامتك يكبر: أصفر ثم أخضر ثم أزرق ثم بنفسجي ثم دهبي.'),
                          ],
                        ),
                        actions: [
                          TextButton(
                            onPressed: () => Navigator.pop(ctx),
                            child: const Text('إغلاق'),
                          ),
                        ],
                      ),
                    );
                  },
                )),
              _DrawerBanner(child: ListTile(
                contentPadding: const EdgeInsets.symmetric(horizontal: 16),
                leading: Row(mainAxisSize: MainAxisSize.min, children: [Container(width: 8, height: 8, decoration: const BoxDecoration(color: Color(0xFFD9A056), shape: BoxShape.circle)), const SizedBox(width: 10), const Icon(Icons.notifications_outlined)]),
                title: Row(mainAxisSize: MainAxisSize.min, children: [
                  const Text('تنبيهاتي'),
                  if (_alertsUnseen > 0) ...[
                    const SizedBox(width: 8),
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 2),
                      decoration: BoxDecoration(color: const Color(0xFFC0392B), borderRadius: BorderRadius.circular(999)),
                      child: Text(_alertsUnseen > 99 ? '99+' : '$_alertsUnseen',
                          style: const TextStyle(color: Colors.white, fontSize: 12, fontWeight: FontWeight.w800)),
                    ),
                  ],
                ]),
                onTap: () async {
                  Navigator.pop(context);
                  if (widget.currentUser == null) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(content: Text('سجّل الدخول الأول عشان تشوف تنبيهاتك')),
                    );
                    setState(() => _tab = 1);
                    return;
                  }
                  await Navigator.push(context,
                      MaterialPageRoute(builder: (_) => AlertsScreen(api: widget.api, onOpenProfile: _openProfile)));
                  if (mounted) setState(() => _alertsUnseen = 0);
                  _refreshChatAlertsBadges();
                },
              )),
              _DrawerBanner(child: ListTile(
                contentPadding: const EdgeInsets.symmetric(horizontal: 16),
                leading: Row(mainAxisSize: MainAxisSize.min, children: [Container(width: 8, height: 8, decoration: const BoxDecoration(color: Color(0xFFD9A056), shape: BoxShape.circle)), const SizedBox(width: 10), const Icon(Icons.support_agent_outlined)]),
                title: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Text('الدعم الفني'),
                    if (_supportUnread > 0) ...[
                      const SizedBox(width: 8),
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 7, vertical: 2),
                        decoration: BoxDecoration(
                          color: const Color(0xFFC0392B),
                          borderRadius: BorderRadius.circular(999),
                        ),
                        child: Text(
                          _supportUnread > 99 ? '99+' : '$_supportUnread',
                          style: const TextStyle(color: Colors.white, fontSize: 12, fontWeight: FontWeight.w800),
                        ),
                      ),
                    ],
                  ],
                ),
                onTap: () async {
                  Navigator.pop(context);
                  await Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (_) => SupportChatScreen(api: widget.api, currentUser: widget.currentUser),
                    ),
                  );
                  // Opening the chat marked replies read: clear the badge.
                  if (mounted) setState(() => _supportUnread = 0);
                  _refreshSupportUnread();
                },
              )),
              // WhatsApp support, next to support: only when the admin
              // set the platform number in settings (empty = hidden).
              if (_supportWhatsapp.isNotEmpty)
                _DrawerBanner(child: ListTile(
                  contentPadding: const EdgeInsets.symmetric(horizontal: 16),
                  leading: Row(mainAxisSize: MainAxisSize.min, children: [Container(width: 8, height: 8, decoration: const BoxDecoration(color: Color(0xFF25D366), shape: BoxShape.circle)), const SizedBox(width: 10), const Icon(Icons.chat_outlined, color: Color(0xFF128C4A))]),
                  title: const Text('واتساب الدعم'),
                  onTap: () {
                    Navigator.pop(context);
                    launchUrl(
                      Uri.parse('https://wa.me/$_supportWhatsapp?text=${Uri.encodeComponent('أهلاً دعم كادر، محتاج مساعدة.')}'),
                      mode: LaunchMode.externalApplication,
                    );
                  },
                )),
              _DrawerBanner(child: ListTile(
                contentPadding: const EdgeInsets.symmetric(horizontal: 16),
                leading: Row(mainAxisSize: MainAxisSize.min, children: [Container(width: 8, height: 8, decoration: const BoxDecoration(color: Color(0xFFD9A056), shape: BoxShape.circle)), const SizedBox(width: 10), const Icon(Icons.settings_outlined)]),
                title: const Text('الإعدادات'),
                onTap: () {
                  Navigator.pop(context);
                  setState(() => _tab = 2);
                },
              )),
                  const Padding(
                    padding: EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                    child: Text('© 2026 كادر — كل الحقوق محفوظة', style: TextStyle(fontSize: 12)),
                  ),
                  ],
                ),
              ),
              if (widget.currentUser != null)
                _DrawerBanner(logout: true, child: ListTile(
                  contentPadding: const EdgeInsets.symmetric(horizontal: 16),
                  leading: Container(width: 8, height: 8, decoration: const BoxDecoration(color: Color(0xFFD9A056), shape: BoxShape.circle)),
                  title: const Text('تسجيل الخروج', style: TextStyle(color: Colors.redAccent)),
                  trailing: const Icon(Icons.logout, size: 22, color: Colors.redAccent),
                  onTap: () async {
                    Navigator.pop(context);
                    try {
                      await widget.api.request('/api/auth/logout', method: 'POST');
                    } catch (_) {}
                    widget.api.token = null;
                    await LocalConfigStore.save(token: '', clearUser: true);
                    widget.onUserChanged(null);
                  },
                )),
            ],
          ),
        ),
      ),
      body: pages[_tab],
      floatingActionButton: appUpdateAvailable(_latestAppVersion)
          ? FloatingActionButton.extended(
              onPressed: () => launchUrl(
                apkDownloadUrl(_latestAppVersion),
                mode: LaunchMode.externalApplication,
              ),
              icon: const Icon(Icons.download),
              label: Text('حدّث التطبيق $_latestAppVersion'),
            )
          : null,
      bottomNavigationBar: NavigationBar(
        selectedIndex: _tab,
        onDestinationSelected: (i) {
          setState(() => _tab = i);
          LocalConfigStore.save(tab: i);
        },
        destinations: [
          const NavigationDestination(icon: Icon(Icons.camera_alt_outlined), label: 'المصورون'),
          NavigationDestination(
            icon: const Icon(Icons.dashboard_outlined),
            // Staff keep «لوحة الإدارة»; photographer/visitor/client see «أعمالي».
            label: (widget.currentUser?['admin_role'] != null || widget.currentUser?['role'] == 'admin')
                ? 'لوحة الإدارة'
                : 'أعمالي',
          ),
          const NavigationDestination(icon: Icon(Icons.palette_outlined), label: 'الهوية والعملة'),
        ],
      ),
    );
  }
}

class SettingsAndLinkView extends StatefulWidget {
  final ApiClient api;

  /// Server linking and the platform name are admin-only; everyone else
  /// only sees personal customization (currency, theme color, dark mode).
  final bool isAdmin;
  final String brandName;
  final String currencyCode;
  final String themeId;
  final bool darkMode;
  final bool connected;
  final String supportWhatsapp;
  final void Function({String? brand, String? currency, String? theme, bool? dark}) onSettingsChanged;
  final Future<void> Function() onReconnect;

  const SettingsAndLinkView({
    super.key,
    required this.api,
    required this.isAdmin,
    required this.brandName,
    required this.currencyCode,
    required this.themeId,
    required this.darkMode,
    required this.connected,
    this.supportWhatsapp = '',
    required this.onSettingsChanged,
    required this.onReconnect,
  });

  @override
  State<SettingsAndLinkView> createState() => _SettingsAndLinkViewState();
}

class _SettingsAndLinkViewState extends State<SettingsAndLinkView> {
  late TextEditingController _brandCtrl;
  late TextEditingController _urlCtrl;
  late TextEditingController _whatsappCtrl;
  bool _testing = false;
  String? _statusMsg;
  bool _statusOk = false;
  bool _checkingUpdate = false;
  String? _updateMsg;
  bool _updateOk = false;

  @override
  void initState() {
    super.initState();
    _brandCtrl = TextEditingController(text: widget.brandName);
    _urlCtrl = TextEditingController(text: widget.api.baseUrl);
    _whatsappCtrl = TextEditingController(text: widget.supportWhatsapp);
    _statusOk = widget.connected;
  }

  Future<void> _connectAndSave() async {
    if (!widget.isAdmin) return;
    final normalized = normalizeServerUrl(_urlCtrl.text);
    _urlCtrl.text = normalized;
    setState(() {
      _testing = true;
      _statusMsg = null;
    });
    widget.api.baseUrl = normalized;
    await LocalConfigStore.save(baseUrl: normalized);

    try {
      await widget.api.request('/api/health');
      final newBrand = _brandCtrl.text.trim();
      // Platform settings are admin-only on the server; linking must still
      // succeed for everyone else, so a rejected settings update is ignored.
      try {
        await widget.api.request('/api/settings', method: 'PUT', body: {
          if (newBrand.isNotEmpty) 'brand_name': newBrand,
          'currency': widget.currencyCode,
          'theme': widget.themeId,
          'support_whatsapp': _whatsappCtrl.text.trim(),
        });
      } catch (_) {}
      widget.onSettingsChanged(brand: newBrand.isNotEmpty ? newBrand : null);
      await widget.onReconnect();
      if (!mounted) return;
      setState(() {
        _statusOk = true;
        _statusMsg = 'تم الربط بالموقع بنجاح! التطبيق والموقع يعملان الآن لحظياً على نفس قاعدة البيانات.';
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _statusOk = false;
        _statusMsg = 'تعذر الوصول للرابط ($normalized) — تأكد أن السيرفر يعمل أونلاين.';
      });
    } finally {
      if (mounted) setState(() => _testing = false);
    }
  }

  /// «التحقق من تحديثات التطبيق»: ask the server for the newest
  /// published version right now, compare it with this installed
  /// build, and download it when it is newer. When this build is
  /// already the newest, say so plainly instead of downloading.
  Future<void> _checkForUpdate() async {
    setState(() {
      _checkingUpdate = true;
      _updateMsg = null;
    });
    try {
      final settings = await widget.api.request('/api/settings');
      final latest = settings['app_version'] as String?;
      if (!mounted) return;
      if (appUpdateAvailable(latest)) {
        setState(() {
          _updateOk = true;
          _updateMsg = 'في إصدار أحدث ($latest) — بننزّله دلوقتي.';
        });
        await launchUrl(
          apkDownloadUrl(latest),
          mode: LaunchMode.externalApplication,
        );
      } else {
        setState(() {
          _updateOk = true;
          _updateMsg = 'نسختك محدثة ($kAppVersion) — دي أحدث نسخة.';
        });
      }
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _updateOk = false;
        _updateMsg = 'معرفناش نتحقق من التحديثات — اتأكد من النت وحاول تاني.';
      });
    } finally {
      if (mounted) setState(() => _checkingUpdate = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('تحديثات التطبيق', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w800)),
                const SizedBox(height: 6),
                const Text(
                  'النسخة المثبتة عندك: $kAppVersion',
                  style: TextStyle(fontSize: 12),
                ),
                if (_updateMsg != null) ...[
                  const SizedBox(height: 8),
                  Text(
                    _updateMsg!,
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w700,
                      color: _updateOk ? Colors.green : Theme.of(context).colorScheme.error,
                    ),
                  ),
                ],
                const SizedBox(height: 10),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton.icon(
                    onPressed: _checkingUpdate ? null : _checkForUpdate,
                    icon: _checkingUpdate
                        ? const SizedBox(
                            width: 18,
                            height: 18,
                            child: CircularProgressIndicator(strokeWidth: 2),
                          )
                        : const Icon(Icons.system_update_outlined),
                    label: Text(_checkingUpdate ? 'جاري التحقق...' : 'التحقق من تحديثات التطبيق'),
                  ),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        if (widget.isAdmin) ...[
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('ربط التطبيق بالموقع (السيرفر الحي)', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w800)),
                const SizedBox(height: 6),
                const Text(
                  'التطبيق مربوط افتراضيًا بموقع كادر الحي. لو نقلت الموقع لاستضافة تانية، ضع رابطه الجديد هنا ثم اضغط فحص وحفظ للربط اللحظي.',
                  style: TextStyle(fontSize: 12),
                ),
                const SizedBox(height: 12),
                TextField(
                  controller: _urlCtrl,
                  textDirection: TextDirection.ltr,
                  decoration: const InputDecoration(
                    labelText: 'رابط الموقع / السيرفر',
                    hintText: 'https://kadrplatform.pythonanywhere.com',
                    border: OutlineInputBorder(),
                  ),
                ),
                if (_statusMsg != null) ...[
                  const SizedBox(height: 8),
                  Text(
                    _statusMsg!,
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.w700,
                      color: _statusOk ? Colors.green : Theme.of(context).colorScheme.error,
                    ),
                  ),
                ],
                const SizedBox(height: 10),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton.icon(
                    onPressed: _testing ? null : _connectAndSave,
                    icon: const Icon(Icons.link),
                    label: Text(_testing ? 'جاري الفحص والربط...' : 'فحص وربط بالموقع الآن'),
                  ),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        ],
        Text(
          widget.isAdmin ? 'تخصيص الاسم والألوان والعملة' : 'تخصيص الألوان والعملة',
          style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w800),
        ),
        const SizedBox(height: 12),
        if (widget.isAdmin) ...[
          TextField(
            controller: _brandCtrl,
            decoration: const InputDecoration(labelText: 'اسم المنصة', border: OutlineInputBorder()),
          ),
          const SizedBox(height: 12),
          TextField(
            controller: _whatsappCtrl,
            keyboardType: TextInputType.phone,
            textDirection: TextDirection.ltr,
            decoration: const InputDecoration(
              labelText: 'رقم واتساب الدعم (بكود الدولة، فاضي = الزرار مخفي)',
              hintText: '+20...',
              border: OutlineInputBorder(),
            ),
          ),
          const SizedBox(height: 8),
          SizedBox(
            width: double.infinity,
            child: FilledButton.icon(
              onPressed: () async {
                try {
                  await widget.api.request('/api/settings', method: 'PUT', body: {
                    'support_whatsapp': _whatsappCtrl.text.trim(),
                  });
                  await widget.onReconnect();
                  if (mounted) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(content: Text('اتحفظ رقم واتساب الدعم')),
                    );
                  }
                } catch (e) {
                  if (mounted) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(content: Text(e.toString())),
                    );
                  }
                }
              },
              icon: const Icon(Icons.chat_outlined),
              label: const Text('حفظ رقم واتساب الدعم'),
            ),
          ),
          const SizedBox(height: 12),
        ],
        DropdownButtonFormField<String>(
          initialValue: widget.currencyCode,
          isExpanded: true,
          decoration: const InputDecoration(labelText: 'العملة', border: OutlineInputBorder()),
          items: kCurrencies.values
              .map((c) => DropdownMenuItem(value: c.code, child: Text('${c.label} (${c.symbol})')))
              .toList(),
          onChanged: (v) async {
            if (v == null) return;
            widget.onSettingsChanged(currency: v);
            if (widget.isAdmin) {
              try {
                await widget.api.request('/api/settings', method: 'PUT', body: {'currency': v});
              } catch (_) {}
            }
          },
        ),
        const SizedBox(height: 14),
        const Text('لون الهوية', style: TextStyle(fontWeight: FontWeight.w700)),
        const SizedBox(height: 8),
        Wrap(
          spacing: 10,
          children: kThemes.entries.map((entry) {
            final selected = entry.key == widget.themeId;
            return GestureDetector(
              onTap: () async {
                widget.onSettingsChanged(theme: entry.key);
                if (widget.isAdmin) {
                  try {
                    await widget.api.request('/api/settings', method: 'PUT', body: {'theme': entry.key});
                  } catch (_) {}
                }
              },
              child: Container(
                width: 46,
                height: 46,
                decoration: BoxDecoration(
                  color: entry.value,
                  shape: BoxShape.circle,
                  border: selected ? Border.all(width: 3, color: Theme.of(context).colorScheme.onSurface) : null,
                ),
              ),
            );
          }).toList(),
        ),
        const SizedBox(height: 12),
        SwitchListTile(
          title: const Text('الوضع الداكن'),
          value: widget.darkMode,
          onChanged: (v) => widget.onSettingsChanged(dark: v),
        ),
      ],
    );
  }
}


Widget supportBubble(Map<String, dynamic> m, String mineType, BuildContext context) {
  final mine = m['sender_type'] == mineType;
  // «Seen» ticks on my own messages: ✓ sent, ✓✓ seen by the other side.
  final seen = m['seen'] == true || (m['read_at']?.toString().isNotEmpty ?? false);
  final scheme = Theme.of(context).colorScheme;
  final when = (m['created_at']?.toString() ?? '');
  return Align(
    alignment: mine ? AlignmentDirectional.centerStart : AlignmentDirectional.centerEnd,
    child: Container(
      margin: const EdgeInsets.symmetric(vertical: 4),
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
      constraints: BoxConstraints(maxWidth: MediaQuery.of(context).size.width * 0.82),
      decoration: BoxDecoration(
        color: mine ? scheme.primaryContainer : scheme.surfaceContainerHighest,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(m['body']?.toString() ?? ''),
          const SizedBox(height: 3),
          Text(
            '${mine ? 'أنت' : 'فريق كادر'} · ${when.length >= 16 ? when.substring(0, 16).replaceAll('T', ' ') : when}${mine ? (seen ? '  ✓✓ اتشافت' : '  ✓ اتبعتت') : ''}',
            style: TextStyle(
              fontSize: 11,
              color: mine && seen ? const Color(0xFF1D7A4F) : null,
              fontWeight: mine && seen ? FontWeight.w700 : null,
            ),
          ),
        ],
      ),
    ),
  );
}

/// Support chat for everyone: guests (random on-device id) and
/// signed-in users (their account). Replies from the admin team
/// appear here; the thread is private.

/// Direct client<->photographer chat: conversation list.
class ChatListScreen extends StatefulWidget {
  final ApiClient api;
  const ChatListScreen({super.key, required this.api});
  @override
  State<ChatListScreen> createState() => _ChatListScreenState();
}

class _ChatListScreenState extends State<ChatListScreen> {
  List<dynamic> _items = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final res = await widget.api.request('/api/chat/conversations');
      if (mounted) {
        setState(() {
          _items = (res['conversations'] as List<dynamic>?) ?? [];
          _loading = false;
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() => _loading = false);
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('محادثاتي')),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _items.isEmpty
              ? const Center(child: Padding(
                  padding: EdgeInsets.all(24),
                  child: Text('لسه مفيش محادثات. افتح بروفايل أي مصور ودوس «مراسلة».'),
                ))
              : RefreshIndicator(
                  onRefresh: _load,
                  child: ListView(
                    padding: const EdgeInsets.all(16),
                    children: _items.map((raw) {
                      final c = Map<String, dynamic>.from(raw as Map);
                      final unread = (c['unread'] as num?)?.toInt() ?? 0;
                      return Card(
                        child: ListTile(
                          leading: PhotographerAvatar(
                            api: widget.api,
                            name: c['other_name']?.toString() ?? '',
                            avatarUrl: c['photographer_avatar']?.toString(),
                          ),
                          title: Row(mainAxisSize: MainAxisSize.min, children: [
                            Flexible(child: Text(c['other_name']?.toString() ?? '',
                                style: const TextStyle(fontWeight: FontWeight.w800),
                                overflow: TextOverflow.ellipsis)),
                            if (c['other_cooperative'] == true) ...[
                              const SizedBox(width: 4),
                              CooperativeBadge(
                                  label: (c['other_cooperative_label'] ?? 'متعاون').toString(),
                                  color: (c['other_cooperative_color'] ?? 'yellow').toString()),
                            ],
                          ]),
                          subtitle: Text(
                            (c['last_body']?.toString() ?? '').isEmpty
                                ? 'ابدأ المحادثة'
                                : c['last_body'].toString(),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                          ),
                          trailing: unread > 0
                              ? CircleAvatar(
                                  radius: 12,
                                  backgroundColor: Colors.red,
                                  child: Text(unread > 99 ? '99+' : '$unread',
                                      style: const TextStyle(color: Colors.white, fontSize: 11)),
                                )
                              : null,
                          onTap: () async {
                            await Navigator.push(
                              context,
                              MaterialPageRoute(
                                builder: (_) => ChatThreadScreen(
                                  api: widget.api,
                                  conversationId: (c['id'] as num).toInt(),
                                  title: c['other_name']?.toString() ?? '',
                                ),
                              ),
                            );
                            _load();
                          },
                        ),
                      );
                    }).toList(),
                  ),
                ),
    );
  }
}

/// One direct chat thread with a photographer/client.
class ChatThreadScreen extends StatefulWidget {
  final ApiClient api;
  final int conversationId;
  final String title;
  const ChatThreadScreen({super.key, required this.api, required this.conversationId, required this.title});
  @override
  State<ChatThreadScreen> createState() => _ChatThreadScreenState();
}

class _ChatThreadScreenState extends State<ChatThreadScreen> {
  final _input = TextEditingController();
  List<dynamic> _messages = [];
  bool _loading = true;
  Timer? _poll;

  @override
  void initState() {
    super.initState();
    _load();
    _poll = Timer.periodic(const Duration(seconds: 15), (_) => _load());
  }

  @override
  void dispose() {
    _poll?.cancel();
    _input.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final res = await widget.api.request('/api/chat/conversations/${widget.conversationId}');
      final conv = Map<String, dynamic>.from((res['conversation'] as Map?) ?? {});
      if (mounted) {
        setState(() {
          _messages = (conv['messages'] as List<dynamic>?) ?? [];
          _loading = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _send() async {
    final body = _input.text.trim();
    if (body.isEmpty) return;
    try {
      final res = await widget.api.request(
        '/api/chat/conversations/${widget.conversationId}/messages',
        method: 'POST',
        body: {'body': body},
      );
      final conv = Map<String, dynamic>.from((res['conversation'] as Map?) ?? {});
      _input.clear();
      if (mounted) setState(() => _messages = (conv['messages'] as List<dynamic>?) ?? []);
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(widget.title)),
      body: Column(
        children: [
          Expanded(
            child: _loading
                ? const Center(child: CircularProgressIndicator())
                : _messages.isEmpty
                    ? const Center(child: Text('ابدأ المحادثة واسأل عن موعدك وباقاته.'))
                    : ListView(
                        padding: const EdgeInsets.all(16),
                        children: _messages.map((raw) {
                          final m = Map<String, dynamic>.from(raw as Map);
                          return supportBubble(
                            {...m, 'sender_type': m['mine'] == true ? 'user' : 'other'},
                            'user',
                            context,
                          );
                        }).toList(),
                      ),
          ),
          Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Expanded(
                  child: TextField(
                    controller: _input,
                    maxLength: 1000,
                    maxLines: 3,
                    minLines: 1,
                    decoration: const InputDecoration(
                      hintText: 'اكتب رسالتك هنا...',
                      border: OutlineInputBorder(),
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                FilledButton(onPressed: _send, child: const Text('إرسال')),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

/// Saved alerts: new photographers in my area/specialty.
class AlertsScreen extends StatefulWidget {
  final ApiClient api;
  final void Function(Map<String, dynamic>) onOpenProfile;
  const AlertsScreen({super.key, required this.api, required this.onOpenProfile});
  @override
  State<AlertsScreen> createState() => _AlertsScreenState();
}

class _AlertsScreenState extends State<AlertsScreen> {
  List<dynamic> _items = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final res = await widget.api.request('/api/alerts');
      if (mounted) {
        setState(() {
          _items = (res['alerts'] as List<dynamic>?) ?? [];
          _loading = false;
        });
      }
      await widget.api.request('/api/alerts/seen', method: 'POST');
    } catch (e) {
      if (mounted) {
        setState(() => _loading = false);
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
      }
    }
  }

  String _label(Map<String, dynamic> a) {
    final spec = (a['specialty']?.toString() ?? '').isEmpty
        ? 'كل التخصصات'
        : kCategories.firstWhere(
            (c) => c['id'] == a['specialty'],
            orElse: () => {'label': a['specialty'].toString()},
          )['label'];
    final place = [a['area'], a['city']]
        .map((v) => (v ?? '').toString())
        .where((v) => v.isNotEmpty)
        .join('، ');
    return '$spec · ${place.isEmpty ? 'كل المناطق' : place}';
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('تنبيهاتي')),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _items.isEmpty
              ? const Center(child: Padding(
                  padding: EdgeInsets.all(24),
                  child: Text('لسه ما حفظتش تنبيهات. اختر منطقتك وتخصصك من الفلاتر ودوس «نبّهني بمصور جديد هنا».'),
                ))
              : ListView(
                  padding: const EdgeInsets.all(16),
                  children: _items.map((raw) {
                    final a = Map<String, dynamic>.from(raw as Map);
                    final notes = (a['notifications'] as List<dynamic>?) ?? [];
                    return Card(
                      child: Padding(
                        padding: const EdgeInsets.all(14),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              children: [
                                Expanded(
                                  child: Text(_label(a),
                                      style: const TextStyle(fontWeight: FontWeight.w800)),
                                ),
                                IconButton(
                                  icon: const Icon(Icons.delete_outline, color: Colors.redAccent),
                                  tooltip: 'حذف التنبيه',
                                  onPressed: () async {
                                    try {
                                      await widget.api.request('/api/alerts/${a['id']}', method: 'DELETE');
                                      _load();
                                    } catch (e) {
                                      if (mounted) {
                                        ScaffoldMessenger.of(context)
                                            .showSnackBar(SnackBar(content: Text(e.toString())));
                                      }
                                    }
                                  },
                                ),
                              ],
                            ),
                            if (notes.isEmpty)
                              const Text('لسه مفيش مصورين جداد مطابقين')
                            else
                              ...notes.map((nRaw) {
                                final n = Map<String, dynamic>.from(nRaw as Map);
                                final place = [n['area'], n['city']]
                                    .map((v) => (v ?? '').toString())
                                    .where((v) => v.isNotEmpty)
                                    .join('، ');
                                return Container(
                                  width: double.infinity,
                                  margin: const EdgeInsets.only(top: 10),
                                  padding: const EdgeInsets.all(12),
                                  decoration: BoxDecoration(
                                    border: Border.all(color: const Color(0xFFD9A056)),
                                    borderRadius: BorderRadius.circular(14),
                                  ),
                                  child: Column(
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Row(children: [
                                        const Icon(Icons.photo_camera_outlined),
                                        const SizedBox(width: 8),
                                        Expanded(child: Text('مصور جديد: ${n['name'] ?? ''}',
                                            style: const TextStyle(fontWeight: FontWeight.w700))),
                                      ]),
                                      if (place.isNotEmpty) ...[
                                        const SizedBox(height: 6),
                                        Text(place),
                                      ],
                                      const SizedBox(height: 10),
                                      OutlinedButton(
                                        onPressed: () => widget.onOpenProfile({
                                          'id': n['photographer_id'],
                                          'name': n['name'] ?? '',
                                        }),
                                        child: const Text('معاينة البروفايل'),
                                      ),
                                    ],
                                  ),
                                );
                              }),
                          ],
                        ),
                      ),
                    );
                  }).toList(),
                ),
    );
  }
}

class SupportChatScreen extends StatefulWidget {
  final ApiClient api;
  final Map<String, dynamic>? currentUser;
  const SupportChatScreen({super.key, required this.api, this.currentUser});
  @override
  State<SupportChatScreen> createState() => _SupportChatScreenState();
}

class _SupportChatScreenState extends State<SupportChatScreen> {
  final _input = TextEditingController();
  final _name = TextEditingController();
  final _phone = TextEditingController();
  final _email = TextEditingController();
  List<dynamic> _messages = [];
  bool _hasConversation = false;
  bool _loading = true;
  Timer? _poll;

  @override
  void initState() {
    super.initState();
    _load();
    _poll = Timer.periodic(const Duration(seconds: 15), (_) => _load(silent: true));
  }

  @override
  void dispose() {
    _poll?.cancel();
    _input.dispose();
    _name.dispose();
    _phone.dispose();
    _email.dispose();
    super.dispose();
  }

  Future<void> _load({bool silent = false}) async {
    try {
      final guestId = await LocalConfigStore.supportGuestId();
      final res = await widget.api.request('/api/support/conversation?guest_id=$guestId');
      if (mounted) {
        setState(() {
          _messages = (res['messages'] as List<dynamic>?) ?? [];
          _hasConversation = res['conversation'] != null;
          final conv = res['conversation'] as Map?;
          if (_phone.text.isEmpty && (conv?['contact_phone'] ?? '').toString().isNotEmpty) {
            _phone.text = conv!['contact_phone'].toString();
          }
          if (_email.text.isEmpty && (conv?['contact_email'] ?? '').toString().isNotEmpty) {
            _email.text = conv!['contact_email'].toString();
          }
          _loading = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _send() async {
    final body = _input.text.trim();
    if (body.isEmpty) return;
    if (widget.currentUser == null && _phone.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('اكتب رقم موبايلك عشان نقدر نتواصل معاك')),
      );
      return;
    }
    try {
      final guestId = await LocalConfigStore.supportGuestId();
      final res = await widget.api.request('/api/support/messages', method: 'POST', body: {
        'body': body,
        'guest_id': guestId,
        'name': _name.text.trim(),
        'phone': _phone.text.trim(),
        'email': _email.text.trim(),
        'website': '',
      });
      _input.clear();
      if (mounted) {
        setState(() {
          _messages = (res['messages'] as List<dynamic>?) ?? [];
          _hasConversation = true;
        });
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('تم إرسال رسالتك، هنرد عليك هنا')),
        );
      }
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('الدعم الفني')),
      body: Column(
        children: [
          const Padding(
            padding: EdgeInsets.fromLTRB(16, 12, 16, 4),
            child: Text('ابعت رسالتك وفريق كادر هيرد عليك هنا. المحادثة خاصة بيك وبفريق الإدارة بس.'),
          ),
          Expanded(
            child: _loading
                ? const Center(child: CircularProgressIndicator())
                : _messages.isEmpty
                    ? const Center(child: Text('لسه مفيش رسائل، ابعت أول رسالة'))
                    : ListView(
                        padding: const EdgeInsets.all(16),
                        children: _messages
                            .map((raw) => supportBubble(Map<String, dynamic>.from(raw as Map), 'user', context))
                            .toList(),
                      ),
          ),
          if (widget.currentUser == null && !_hasConversation)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 4, 16, 0),
              child: TextField(
                controller: _name,
                maxLength: 80,
                decoration: const InputDecoration(labelText: 'اسمك (اختياري)', border: OutlineInputBorder()),
              ),
            ),
          // Guests must leave a mobile number (mandatory) and may add
          // a personal email; signed-in users send their account
          // email automatically.
          if (widget.currentUser == null) ...[
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
              child: TextField(
                controller: _phone,
                maxLength: 30,
                keyboardType: TextInputType.phone,
                textDirection: TextDirection.ltr,
                decoration: const InputDecoration(labelText: 'رقم الموبايل (إجباري)', border: OutlineInputBorder()),
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
              child: TextField(
                controller: _email,
                maxLength: 160,
                keyboardType: TextInputType.emailAddress,
                textDirection: TextDirection.ltr,
                decoration: const InputDecoration(labelText: 'الإيميل الشخصي', border: OutlineInputBorder()),
              ),
            ),
          ],
          Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Expanded(
                  child: TextField(
                    controller: _input,
                    maxLength: 1000,
                    maxLines: 3,
                    minLines: 1,
                    decoration: const InputDecoration(hintText: 'اكتب رسالتك هنا...', border: OutlineInputBorder()),
                  ),
                ),
                const SizedBox(width: 8),
                FilledButton(onPressed: _send, child: const Text('إرسال')),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

/// Admin view of one support conversation: read and reply.
class AdminSupportThreadScreen extends StatefulWidget {
  final ApiClient api;
  final int conversationId;
  final String title;
  const AdminSupportThreadScreen({super.key, required this.api, required this.conversationId, required this.title});
  @override
  State<AdminSupportThreadScreen> createState() => _AdminSupportThreadScreenState();
}

class _AdminSupportThreadScreenState extends State<AdminSupportThreadScreen> {
  final _input = TextEditingController();
  Timer? _poll;
  List<dynamic> _messages = [];
  String _status = 'open';
  String _contact = '';
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
    _poll = Timer.periodic(const Duration(seconds: 15), (_) => _load());
  }

  @override
  void dispose() {
    _poll?.cancel();
    _input.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final res = await widget.api.request('/api/admin/support/conversations/${widget.conversationId}');
      if (mounted) {
        setState(() {
          _messages = (res['messages'] as List<dynamic>?) ?? [];
          _status = (res['conversation'] as Map?)?['status']?.toString() ?? 'open';
          final conv = res['conversation'] as Map?;
          _contact = [conv?['contact_phone'], conv?['contact_email']]
              .map((v) => (v ?? '').toString())
              .where((v) => v.isNotEmpty)
              .join(' · ');
          _loading = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _reply() async {
    final body = _input.text.trim();
    if (body.isEmpty) return;
    try {
      final res = await widget.api.request(
        '/api/admin/support/conversations/${widget.conversationId}/reply',
        method: 'POST',
        body: {'body': body},
      );
      _input.clear();
      if (mounted) {
        setState(() => _messages = (res['messages'] as List<dynamic>?) ?? []);
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('تم إرسال الرد')));
      }
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
    }
  }

  bool _togglingStatus = false;

  Future<void> _toggleStatus() async {
    if (_togglingStatus) return;
    final nextStatus = _status == 'closed' ? 'open' : 'closed';
    setState(() => _togglingStatus = true);
    try {
      final res = await widget.api.request(
        '/api/admin/support/conversations/${widget.conversationId}/status',
        method: 'PUT',
        body: {'status': nextStatus},
      );
      if (!mounted) return;
      final newStatus = (res['conversation'] as Map?)?['status']?.toString() ?? nextStatus;
      final messenger = ScaffoldMessenger.of(context);
      if (newStatus == 'closed') {
        // Closing must visibly close: go back to the list with a
        // confirmation, otherwise the button looks broken.
        Navigator.of(context).pop();
        messenger.showSnackBar(const SnackBar(content: Text('اتقفلت المحادثة')));
      } else {
        setState(() {
          _status = newStatus;
          _togglingStatus = false;
        });
        messenger.showSnackBar(const SnackBar(content: Text('اتفتحت المحادثة')));
      }
    } catch (e) {
      if (mounted) {
        setState(() => _togglingStatus = false);
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.title),
        actions: [
          TextButton(
            onPressed: _togglingStatus ? null : _toggleStatus,
            child: Text(_status == 'closed' ? 'فتح المحادثة' : 'إغلاق المحادثة'),
          ),
        ],
      ),
      body: Column(
        children: [
          if (_contact.isNotEmpty)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 0),
              child: Align(
                alignment: AlignmentDirectional.centerStart,
                child: Text('بيانات التواصل: $_contact', textDirection: TextDirection.ltr),
              ),
            ),
          Expanded(
            child: _loading
                ? const Center(child: CircularProgressIndicator())
                : ListView(
                    padding: const EdgeInsets.all(16),
                    children: _messages
                        .map((raw) => supportBubble(Map<String, dynamic>.from(raw as Map), 'admin', context))
                        .toList(),
                  ),
          ),
          Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                Expanded(
                  child: TextField(
                    controller: _input,
                    maxLength: 1000,
                    maxLines: 3,
                    minLines: 1,
                    decoration: const InputDecoration(hintText: 'اكتب الرد هنا...', border: OutlineInputBorder()),
                  ),
                ),
                const SizedBox(width: 8),
                FilledButton(onPressed: _reply, child: const Text('إرسال الرد')),
              ],
            ),
          ),
        ],
      ),
    );
  }
}


// Auto-moving slider of the photographer's own uploaded photos,
// shown where the shared stock cover used to sit. The user can also
// swipe through them by hand (or tap a dot); the automatic movement
// then continues from the photo they chose.
class CoverSlider extends StatefulWidget {
  final ApiClient api;
  final List<String> photos;
  final String name;
  const CoverSlider({super.key, required this.api, required this.photos, required this.name});
  @override
  State<CoverSlider> createState() => _CoverSliderState();
}

class _CoverSliderState extends State<CoverSlider> {
  final _controller = PageController();
  Timer? _timer;
  int _index = 0;
  // Restarted after every page change, so a photo the user swiped to
  // by hand stays a full cycle before the automatic movement resumes.
  void _startTimer() {
    _timer?.cancel();
    if (widget.photos.length < 2) return;
    _timer = Timer.periodic(const Duration(seconds: 3), (_) {
      if (!mounted || !_controller.hasClients) return;
      final next = (_index + 1) % widget.photos.length;
      _controller.animateToPage(next, duration: const Duration(milliseconds: 600), curve: Curves.easeInOut);
    });
  }
  @override
  void initState() {
    super.initState();
    _startTimer();
  }
  @override
  void dispose() { _timer?.cancel(); _controller.dispose(); super.dispose(); }
  @override
  Widget build(BuildContext context) {
    if (widget.photos.isEmpty) return const SizedBox.shrink();
    return Column(children: [
      ClipRRect(
        borderRadius: BorderRadius.circular(18),
        child: AspectRatio(
          aspectRatio: 16 / 9,
          child: PageView.builder(
            controller: _controller,
            itemCount: widget.photos.length,
            onPageChanged: (i) { setState(() => _index = i); _startTimer(); },
            itemBuilder: (_, i) => Image.network(
              widget.api.resolveMediaUrl(widget.photos[i]),
              fit: BoxFit.cover,
              errorBuilder: (_, _, _) => Container(
                color: Theme.of(context).colorScheme.surfaceContainerHighest,
                child: const Center(child: Icon(Icons.photo_camera, size: 36)),
              ),
            ),
          ),
        ),
      ),
      if (widget.photos.length > 1) ...[
        const SizedBox(height: 8),
        Row(mainAxisAlignment: MainAxisAlignment.center, children: [
          for (var i = 0; i < widget.photos.length; i++)
            GestureDetector(
              onTap: () => _controller.animateToPage(i, duration: const Duration(milliseconds: 400), curve: Curves.easeInOut),
              child: Container(
                width: 7, height: 7, margin: const EdgeInsets.symmetric(horizontal: 2.5, vertical: 6),
                decoration: BoxDecoration(shape: BoxShape.circle, color: i == _index ? const Color(0xFFD9A056) : Colors.grey.shade400),
              ),
            ),
        ]),
      ],
      const SizedBox(height: 14),
    ]);
  }
}

class ProfileScreen extends StatefulWidget {
  final ApiClient api;
  final Map<String, dynamic> summary;
  final String Function(int) formatPrice;
  final Map<String, dynamic>? currentUser;
  final Future<void> Function() onDataChanged;

  const ProfileScreen({
    super.key,
    required this.api,
    required this.summary,
    required this.formatPrice,
    required this.currentUser,
    required this.onDataChanged,
  });

  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  late Map<String, dynamic> _data;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _data = widget.summary;
    _fetchDetails();
  }

  Future<void> _fetchDetails() async {
    try {
      final res = await widget.api.request('/api/photographers/${widget.summary['id']}');
      // Count this profile opening for the photographer (hash-only
      // on the server; the owner's own openings are not counted).
      try {
        final vid = await LocalConfigStore.visitorId();
        if (vid.isNotEmpty) {
          await widget.api.request(
              '/api/photographers/${widget.summary['id']}/visit',
              method: 'POST',
              body: {'visitor_id': vid, 'source': 'app'});
        }
      } catch (_) {}
      if (!mounted) return;
      setState(() {
        _data = Map<String, dynamic>.from(res['photographer'] as Map);
        _loading = false;
      });
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _shareProfile() async {
    final base = widget.api.baseUrl.replaceAll(RegExp(r'/+$'), '');
    final url = '$base/photographer/${_data['id']}';
    final name = _data['name'].toString();
    final text = 'شوف بروفايل $name على كادر — شغله وباقاته وتقييماته، '
        'واحجز من غير رسوم:\n$url';
    try {
      await const MethodChannel('kadr/share').invokeMethod('shareText', {
        'title': '$name على كادر',
        'text': text,
      });
    } catch (_) {
      await Clipboard.setData(ClipboardData(text: url));
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('تم نسخ رابط البروفايل')),
        );
      }
    }
  }

  /// QR barcode for this photographer: scanning it opens the profile.
  /// Generated from the profile link, so it exists from account creation.
  void _showQr() {
    final base = widget.api.baseUrl.replaceAll(RegExp(r'/+$'), '');
    final url = '$base/?photographer=${_data['id']}';
    showDialog<void>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('باركود ${_data['name']}'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              color: Colors.white,
              padding: const EdgeInsets.all(12),
              child: QrImageView(data: url, size: 220),
            ),
            const SizedBox(height: 10),
            const Text('امسح الباركود بكاميرا الموبايل وهيفتح بروفايل المصور على كادر.',
                textAlign: TextAlign.center),
          ],
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('إغلاق')),
          OutlinedButton.icon(
            onPressed: () async {
              Navigator.pop(ctx);
              await downloadQrBarcode(context, url, _data['id']);
            },
            icon: const Icon(Icons.download),
            label: const Text('تنزيل الباركود'),
          ),
          FilledButton.icon(
            onPressed: () async {
              Navigator.pop(ctx);
              await _shareProfile();
            },
            icon: const Icon(Icons.share),
            label: const Text('مشاركة الرابط'),
          ),
        ],
      ),
    );
  }

  Future<void> _messagePhotographer() async {
    if (widget.currentUser == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('سجّل الدخول الأول عشان تراسل المصور')),
      );
      return;
    }
    try {
      final res = await widget.api.request('/api/chat/start', method: 'POST', body: {
        'photographer_id': _data['id'],
      });
      final conv = Map<String, dynamic>.from((res['conversation'] as Map?) ?? {});
      if (!mounted) return;
      await Navigator.push(
        context,
        MaterialPageRoute(
          builder: (_) => ChatThreadScreen(
            api: widget.api,
            conversationId: (conv['id'] as num).toInt(),
            title: conv['other_name']?.toString() ?? _data['name'].toString(),
          ),
        ),
      );
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
    }
  }

  int get _storageLimitMb =>
      (_data['storage_limit_mb'] as num?)?.toInt() ?? 50;

  num get _storageUsedMb =>
      (_data['storage_used_mb'] as num?) ?? 0;

  num get _storageRemainingMb =>
      (_data['storage_remaining_mb'] as num?) ??
      (_storageLimitMb - _storageUsedMb);

  bool get _canManageStorageLimit =>
      ((widget.currentUser?['permissions'] as List<dynamic>?) ?? [])
          .contains('settings') &&
      _data['is_showcase'] != true;

  /// Owner/admin only, from this photographer's profile: raise the
  /// TOTAL storage (photos + videos together) above the 50 MB every
  /// photographer starts with, by a chosen package (50 MB, then
  /// 250 MB steps up to 10 GB).
  Future<void> _editStorageLimit() async {
    var addMb = 50;
    await showDialog<void>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('💾 مساحة المصور الإجمالية (أدمن بس)'),
        content: SingleChildScrollView(
          child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
                'المساحة الإجمالية: $_storageLimitMb ميجابايت (المستخدم $_storageUsedMb والمتبقي $_storageRemainingMb)'),
            const SizedBox(height: 8),
            const Text(
                'كل مصور بيبدأ بمساحة إجمالية 50 ميجابايت للصور والفيديو مع بعض. اختار مساحة الإضافة للمصور ده بس.'),
            const SizedBox(height: 12),
            StatefulBuilder(
              builder: (ctx, setDialogState) => Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  DropdownButtonFormField<int>(
                    value: addMb,
                    decoration: const InputDecoration(
                      labelText: 'اختر مساحة الإضافة',
                    ),
                    items: [50, ...List.generate(40, (i) => (i + 1) * 250)]
                        .map((mb) => DropdownMenuItem<int>(
                              value: mb,
                              child: Text(mb < 1000
                                  ? '+$mb ميجا'
                                  : '+${mb / 1000} جيجا ($mb ميجا)'),
                            ))
                        .toList(),
                    onChanged: (value) {
                      if (value != null) {
                        setDialogState(() => addMb = value);
                      }
                    },
                  ),
                  const SizedBox(height: 10),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton.icon(
                      onPressed: () async {
                        try {
                          final res = await widget.api.request(
                            '/api/admin/photographers/${_data['id']}/storage/add',
                            method: 'POST',
                            body: {'add_mb': addMb},
                          );
                          if (ctx.mounted) Navigator.pop(ctx);
                          if (!mounted) return;
                          setState(() {
                            _data = Map<String, dynamic>.from(
                                (res['photographer'] as Map?) ?? _data);
                            _data['storage_limit_mb'] =
                                res['storage_limit_mb'];
                            _data['storage_used_mb'] =
                                res['storage_used_mb'];
                            _data['storage_remaining_mb'] =
                                res['storage_remaining_mb'];
                          });
                          ScaffoldMessenger.of(context).showSnackBar(SnackBar(
                              content: Text(
                                  'تمت إضافة ${res['added_mb'] ?? addMb} ميجا، مساحة المصور الإجمالية بقت ${res['storage_limit_mb']} ميجابايت')));
                        } catch (e) {
                          if (mounted) {
                            ScaffoldMessenger.of(context).showSnackBar(
                                SnackBar(content: Text(e.toString())));
                          }
                        }
                      },
                      icon: const Icon(Icons.add),
                      label: const Text('إضافة مساحة'),
                    ),
                  ),
                ],
              ),
            ),
          ],
          ),
        ),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(ctx),
              child: const Text('إلغاء')),
        ],
      ),
    );
  }

  Future<void> _bookPackage(Map<String, dynamic>? pkg) async {
    final nameCtrl = TextEditingController(text: widget.currentUser?['name']?.toString() ?? '');
    final phoneCtrl = TextEditingController(text: widget.currentUser?['phone']?.toString() ?? '');
    final dateCtrl = TextEditingController(text: '2027-01-20');

    await showDialog<void>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(pkg == null ? 'طلب حجز مخصص' : 'حجز: ${pkg['name']}'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(controller: nameCtrl, decoration: const InputDecoration(labelText: 'الاسم')),
            TextField(controller: phoneCtrl, decoration: const InputDecoration(labelText: 'رقم الموبايل (بصيغة دولية مثل +966…)')),
            TextField(controller: dateCtrl, decoration: const InputDecoration(labelText: 'التاريخ (YYYY-MM-DD)')),
          ],
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('إلغاء')),
          FilledButton(
            onPressed: () async {
              try {
                await widget.api.request('/api/bookings', method: 'POST', body: {
                  'photographer_id': _data['id'],
                  'package_id': pkg?['id'],
                  'package_name': pkg?['name'] ?? 'طلب حجز مخصص',
                  'price_egp': pkg?['price_egp'] ?? 0,
                  'client_name': nameCtrl.text.trim(),
                  'client_phone': phoneCtrl.text.trim(),
                  'booking_date': dateCtrl.text.trim(),
                });
                if (ctx.mounted) Navigator.pop(ctx);
                if (mounted) {
                  ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('تم إرسال وحفظ طلب الحجز أونلاين!')));
                }
              } catch (e) {
                if (mounted) {
                  ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
                }
              }
            },
            child: const Text('تأكيد الحجز'),
          ),
        ],
      ),
    );
  }

  Future<void> _addReview() async {
    if (widget.currentUser == null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('التقييم للعملاء المسجلين بس، سجّل الدخول بحساب عميل')));
      return;
    }
    if (widget.currentUser?['role'] != 'client' || widget.currentUser?['admin_role'] != null || widget.currentUser?['photographer_id'] != null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('التقييم للعملاء المسجلين بس')));
      return;
    }
    final nameCtrl = TextEditingController(text: widget.currentUser?['name']?.toString() ?? '');
    final commentCtrl = TextEditingController();
    int stars = 5;

    await showDialog<void>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setDialogState) => AlertDialog(
          title: const Text('أضف تقييمك للمصور'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: List.generate(5, (idx) {
                  final val = idx + 1;
                  return IconButton(
                    onPressed: () => setDialogState(() => stars = val),
                    icon: Icon(Icons.star, color: val <= stars ? Colors.amber : Colors.grey),
                  );
                }),
              ),
              TextField(controller: nameCtrl, decoration: const InputDecoration(labelText: 'اسمك')),
              TextField(controller: commentCtrl, maxLines: 2, decoration: const InputDecoration(labelText: 'رأيك في التصوير والمواعيد')),
            ],
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('إلغاء')),
            FilledButton(
              onPressed: () async {
                try {
                  final res = await widget.api.request('/api/photographers/${_data['id']}/reviews', method: 'POST', body: {
                    'author': nameCtrl.text.trim(),
                    'rating': stars,
                    'comment': commentCtrl.text.trim(),
                  });
                  if (ctx.mounted) Navigator.pop(ctx);
                  if (mounted) {
                    setState(() => _data = Map<String, dynamic>.from(res['photographer'] as Map));
                    await widget.onDataChanged();
                    if (mounted) {
                      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('تم حفظ تقييمك على السيرفر!')));
                    }
                  }
                } catch (e) {
                  if (mounted) {
                    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
                  }
                }
              },
              child: const Text('نشر'),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final packages = (_data['packages'] as List<dynamic>? ?? []);
    final reviews = (_data['reviews'] as List<dynamic>? ?? []);
    final avails = (_data['availability'] as List<dynamic>? ?? []);
    final portfolio = (_data['portfolio'] as List<dynamic>? ?? []);

    return Scaffold(
      appBar: AppBar(
        actions: [
          IconButton(
            onPressed: _showQr,
            icon: const Icon(Icons.qr_code_2),
            tooltip: 'الباركود',
          ),
          IconButton(
            onPressed: _shareProfile,
            icon: const Icon(Icons.share),
            tooltip: 'مشاركة',
          ),
        ],
        title: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Flexible(child: Text(_data['name'].toString(), overflow: TextOverflow.ellipsis)),
            if (isVerified(_data)) ...[
              const SizedBox(width: 4),
              const VerifiedBadge(),
            ],
          ],
        ),
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                CoverSlider(
                  api: widget.api,
                  name: _data['name'].toString(),
                  photos: ((_data['cover_photos'] as List<dynamic>? ?? [])
                      .map((e) => e.toString()).where((e) => e.isNotEmpty).toList()),
                ),
                Wrap(
                  crossAxisAlignment: WrapCrossAlignment.center,
                  spacing: 8,
                  runSpacing: 6,
                  children: [
                    PhotographerAvatar(
                      api: widget.api,
                      name: _data['name'].toString(),
                      avatarUrl: _data['avatar_url']?.toString(),
                      radius: 30,
                    ),
                    ConstrainedBox(
                      constraints: const BoxConstraints(maxWidth: 220),
                      child: Text(
                        _data['name'].toString(),
                        style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800),
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                    if (isCooperative(_data)) ...[
                      const SizedBox(width: 5),
                      CooperativeBadge(label: cooperativeLabel(_data), color: cooperativeColor(_data), size: 22),
                    ],
                    if (isVerified(_data)) ...[
                      const SizedBox(width: 5),
                      const VerifiedBadge(size: 22),
                      const SizedBox(width: 4),
                      const Text('موثّق', style: TextStyle(fontWeight: FontWeight.w700, color: Color(0xFF1D9BF0))),
                    ],
                    if (isShowcase(_data)) ...[
                      const SizedBox(width: 8),
                      const Chip(label: Text('عرض مبدئي'), visualDensity: VisualDensity.compact),
                    ],
                  ],
                ),
                const SizedBox(height: 6),
                Text(_data['bio']?.toString() ?? '', style: const TextStyle(fontSize: 15)),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: _shareProfile,
                        icon: const Icon(Icons.share),
                        label: const Text('مشاركة البروفايل', overflow: TextOverflow.ellipsis, softWrap: false),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: _showQr,
                        icon: const Icon(Icons.qr_code_2),
                        label: const Text('الباركود', overflow: TextOverflow.ellipsis, softWrap: false),
                      ),
                    ),
                  ],
                ),
                if (!isShowcase(_data)) ...[
                  const SizedBox(height: 8),
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton.icon(
                      onPressed: _messagePhotographer,
                      icon: const Icon(Icons.chat_bubble_outline),
                      label: const Text('مراسلة المصور'),
                    ),
                  ),
                ],
                if (_canManageStorageLimit) ...[
                  const SizedBox(height: 12),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(14),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text('💾 مساحة المصور الإجمالية (أدمن بس)',
                              style: TextStyle(
                                  fontSize: 16, fontWeight: FontWeight.w800)),
                          const SizedBox(height: 6),
                          Text(
                              'المساحة الإجمالية: $_storageLimitMb ميجابايت (المستخدم $_storageUsedMb والمتبقي $_storageRemainingMb)'),
                          const SizedBox(height: 10),
                          SizedBox(
                            width: double.infinity,
                            child: FilledButton.icon(
                              onPressed: _editStorageLimit,
                              icon: const Icon(Icons.storage_outlined),
                              label: const Text('إضافة مساحة'),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ],
                const SizedBox(height: 12),
                Card(
                  child: ListTile(
                    onTap: () {
                      final raw = (_data['phone_raw']?.toString() ?? '').trim();
                      final number = raw.isNotEmpty ? raw : _data['phone_display'].toString();
                      final digits = number.replaceAll(RegExp(r'[^0-9+]'), '');
                      if (digits.isNotEmpty) {
                        launchUrl(Uri.parse('tel:$digits'), mode: LaunchMode.externalApplication);
                      }
                    },
                    title: Row(
                      children: [
                        const Icon(Icons.phone),
                        const SizedBox(width: 8),
                        Flexible(
                          child: Directionality(
                            textDirection: TextDirection.ltr,
                            child: Text(_data['phone_display'].toString(), style: const TextStyle(fontWeight: FontWeight.w800), overflow: TextOverflow.ellipsis),
                          ),
                        ),
                      ],
                    ),
                    subtitle: Text('${locationLabel(_data)} · التقييم ${_data['rating']} ★ (${_data['review_count']})'),
                  ),
                ),
                if (portfolio.isNotEmpty) ...[
                  const SizedBox(height: 14),
                  const Text('معرض الأعمال', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w800)),
                  const SizedBox(height: 8),
                  SizedBox(
                    height: 150,
                    child: ListView.separated(
                      scrollDirection: Axis.horizontal,
                      itemCount: portfolio.length,
                      separatorBuilder: (_, _) => const SizedBox(width: 10),
                      itemBuilder: (_, idx) {
                        final item = Map<String, dynamic>.from(portfolio[idx] as Map);
                        final url = widget.api.resolveMediaUrl(item['src']?.toString());
                        final isVideo = item['media_type'] == 'video' ||
                            RegExp(r'\.(mp4|webm|mov)(\?|$)', caseSensitive: false)
                                .hasMatch(url);
                        if (isVideo) {
                          return GestureDetector(
                            onTap: () => showDialog<void>(
                              context: context,
                              builder: (_) => PortfolioVideoDialog(url: url),
                            ),
                            child: ClipRRect(
                              borderRadius: BorderRadius.circular(14),
                              child: Container(
                                width: 200,
                                height: 150,
                                color: const Color(0xFF181816),
                                child: const Column(
                                  mainAxisAlignment: MainAxisAlignment.center,
                                  children: [
                                    Icon(Icons.play_circle_fill,
                                        size: 52, color: Color(0xFFD9A056)),
                                    SizedBox(height: 6),
                                    Text('▶ فيديو',
                                        style: TextStyle(
                                            color: Colors.white,
                                            fontWeight: FontWeight.w800)),
                                  ],
                                ),
                              ),
                            ),
                          );
                        }
                        return ClipRRect(
                          borderRadius: BorderRadius.circular(14),
                          child: Image.network(
                            url,
                            width: 200,
                            height: 150,
                            fit: BoxFit.cover,
                            errorBuilder: (_, _, _) => Container(
                              width: 200,
                              color: Theme.of(context).colorScheme.surfaceContainerHighest,
                              child: const Icon(Icons.image),
                            ),
                          ),
                        );
                      },
                    ),
                  ),
                ],
                const SizedBox(height: 16),
                const Text('قائمة الأسعار', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w800)),
                const SizedBox(height: 8),
                if (!isShowcase(_data)) ...[
                  SizedBox(
                    width: double.infinity,
                    child: FilledButton(
                      onPressed: () {
                        Map<String, dynamic>? chosen;
                        for (final raw in packages) {
                          final pk = Map<String, dynamic>.from(raw as Map);
                          chosen ??= pk;
                          if (pk['featured'] == true) chosen = pk;
                        }
                        _bookPackage(chosen);
                      },
                      child: const Text('احجز الآن'),
                    ),
                  ),
                  const Padding(
                    padding: EdgeInsets.only(top: 6, bottom: 8),
                    child: Text('الحجز مفتوح للجميع — حتى من غير حساب', textAlign: TextAlign.center),
                  ),
                  if (packages.isEmpty)
                    const Padding(
                      padding: EdgeInsets.only(bottom: 8),
                      child: Text('المصور لسه ما ضافش باقات، بس تقدر تبعتله طلب حجز مخصص دلوقتي.'),
                    ),
                ],
                ...packages.map((raw) {
                  final pk = Map<String, dynamic>.from(raw as Map);
                  return Card(
                    child: ListTile(
                      title: Text(pk['name'].toString(), style: const TextStyle(fontWeight: FontWeight.w700)),
                      subtitle: Text('${widget.formatPrice((pk['price_egp'] as num).toInt())} · ${pk['duration']}'),
                      trailing: FilledButton(
                        onPressed: isShowcase(_data) ? null : () => _bookPackage(pk),
                        child: Text(isShowcase(_data) ? 'الحجز قريبًا' : 'احجز'),
                      ),
                    ),
                  );
                }),
                const SizedBox(height: 16),
                const Text('الأيام المشغولة', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w800)),
                const SizedBox(height: 6),
                Wrap(
                  spacing: 8,
                  children: avails.isEmpty
                      ? [const Chip(label: Text('كل الأيام متاحة حالياً'))]
                      : avails.map((a) {
                          final m = Map<String, dynamic>.from(a as Map);
                          return Chip(label: Text('${m['date']} · ${m['note']}'));
                        }).toList(),
                ),
                const SizedBox(height: 16),
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    const Text('تقييمات العملاء', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w800)),
                    if (_data['is_showcase'] != true && widget.currentUser?['photographer_id'] != _data['id'] && (widget.currentUser == null || (widget.currentUser?['role'] == 'client' && widget.currentUser?['admin_role'] == null && widget.currentUser?['photographer_id'] == null)))
                      TextButton.icon(onPressed: _addReview, icon: const Icon(Icons.rate_review), label: const Text('قيّم المصور')),
                  ],
                ),
                const SizedBox(height: 6),
                ...reviews.map((raw) {
                  final r = Map<String, dynamic>.from(raw as Map);
                  return Card(
                    child: ListTile(
                      title: Row(children: [
                        Flexible(child: Text('${r['author']} (${r['rating']} ★)')),
                        if (r['author_cooperative'] == true) ...[
                          const SizedBox(width: 6),
                          CooperativeBadge(
                            label: (r['author_cooperative_label'] ?? 'متعاون').toString(),
                            color: (r['author_cooperative_color'] ?? 'yellow').toString(),
                          ),
                        ],
                      ]),
                      subtitle: Text(r['comment'].toString()),
                    ),
                  );
                }),
              ],
            ),
    );
  }
}

/// Plays one portfolio video inside the app.
class PortfolioVideoDialog extends StatefulWidget {
  final String url;
  const PortfolioVideoDialog({super.key, required this.url});

  @override
  State<PortfolioVideoDialog> createState() => _PortfolioVideoDialogState();
}

class _PortfolioVideoDialogState extends State<PortfolioVideoDialog> {
  late final VideoPlayerController _controller;
  bool _ready = false;

  @override
  void initState() {
    super.initState();
    _controller = VideoPlayerController.networkUrl(Uri.parse(widget.url))
      ..initialize().then((_) {
        if (!mounted) return;
        setState(() => _ready = true);
        _controller.play();
      }).catchError((_) {
        if (mounted) setState(() => _ready = false);
      });
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      contentPadding: const EdgeInsets.all(12),
      content: _ready
          ? Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                AspectRatio(
                  aspectRatio: _controller.value.aspectRatio == 0
                      ? 16 / 9
                      : _controller.value.aspectRatio,
                  child: VideoPlayer(_controller),
                ),
                VideoProgressIndicator(_controller, allowScrubbing: true),
                Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    IconButton(
                      icon: Icon(_controller.value.isPlaying
                          ? Icons.pause
                          : Icons.play_arrow),
                      onPressed: () => setState(() {
                        _controller.value.isPlaying
                            ? _controller.pause()
                            : _controller.play();
                      }),
                    ),
                  ],
                ),
              ],
            )
          : const SizedBox(
              height: 160,
              child: Center(child: CircularProgressIndicator()),
            ),
      actions: [
        TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('إغلاق')),
      ],
    );
  }
}

class LoginPromptView extends StatefulWidget {
  final ApiClient api;
  final Future<void> Function(Map<String, dynamic>) onLoggedIn;

  /// Inside the guest entry popup: login / new-account tabs on top
  /// (the popup itself carries the title), and [onCompleted] closes
  /// the popup after a successful login/registration.
  final bool popup;
  final VoidCallback? onCompleted;

  const LoginPromptView({
    super.key,
    required this.api,
    required this.onLoggedIn,
    this.popup = false,
    this.onCompleted,
  });

  @override
  State<LoginPromptView> createState() => _LoginPromptViewState();
}

class _LoginPromptViewState extends State<LoginPromptView> {
  final _email = TextEditingController();
  final _pass = TextEditingController();
  final _name = TextEditingController();
  final _phone = TextEditingController();
  final _nationalId = TextEditingController();
  final _referralCode = TextEditingController();
  final _cityOther = TextEditingController();
  String _country = 'EG';
  String _city = 'القاهرة';
  final Set<String> _specialties = {'weddings'};
  String _area = 'مدينة نصر';
  final _areaOther = TextEditingController();
  bool _busy = false;
  bool _detectingPlace = false;
  bool _registerMode = false;
  String _role = 'client';

  @override
  void dispose() {
    _email.dispose();
    _pass.dispose();
    _name.dispose();
    _phone.dispose();
    _nationalId.dispose();
    _referralCode.dispose();
    _cityOther.dispose();
    _areaOther.dispose();
    super.dispose();
  }

  /// Profile location button: one tap fills country + city + area in
  /// the form. Coordinates are matched on this device only.
  Future<void> _detectPlace() async {
    if (_detectingPlace) return;
    setState(() => _detectingPlace = true);
    try {
      final res = await const MethodChannel('kadr/location')
          .invokeMapMethod<String, dynamic>('getCurrentLocation');
      final lat = (res?['latitude'] as num?)?.toDouble();
      final lng = (res?['longitude'] as num?)?.toDouble();
      final hit = (lat == null || lng == null) ? null : nearestSupportedCity(lat, lng);
      if (hit == null) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
              content: Text('تعذر تحديد موقعك، اختر دولتك ومدينتك يدويًا')));
        }
        return;
      }
      final area = nearestSupportedArea(hit.country, hit.city, lat!, lng!);
      setState(() {
        _country = hit.country;
        _city = hit.city;
        final areas = areasFor(_country, _city);
        _area = area ?? (areas.isEmpty ? '__other__' : areas.first);
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(
            content: Text(
                'تم تحديد مكانك: ${area != null ? '$area، ' : ''}${hit.city}، ${countryByCode(hit.country).name}')));
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
            content: Text('تعذر تحديد موقعك، اختر دولتك ومدينتك يدويًا')));
      }
    } finally {
      if (mounted) setState(() => _detectingPlace = false);
    }
  }

  Future<void> _submit() async {
    if (_registerMode && _role == 'photographer' && _nationalId.text.trim().isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('الرقم القومي مطلوب للمصور')));
      return;
    }
    if (_registerMode && _role == 'photographer' && _specialties.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('اختر تخصصًا واحدًا على الأقل')));
      return;
    }
    setState(() => _busy = true);
    try {
      final res = _registerMode
          ? await widget.api.request('/api/auth/register', method: 'POST', body: {
              'name': _name.text.trim(),
              'email': _email.text.trim(),
              'password': _pass.text,
              'role': _role,
              'phone': _phone.text.trim(),
              'national_id': _role == 'photographer' ? _nationalId.text.trim() : '',
              'referral_code': _referralCode.text.trim(),
              'specialties': _specialties.toList(),
              'specialty': _specialties.isEmpty ? 'weddings' : _specialties.first,
              'area': _city == 'القاهرة الكبرى' ? '' : (_area == '__other__' ? _areaOther.text.trim() : _area),
              'country': _country,
              'city': _city == '__other__'
                  ? (_cityOther.text.trim().isEmpty ? countryByCode(_country).cities.first : _cityOther.text.trim())
                  : _city,
            })
          : await widget.api.request('/api/auth/login', method: 'POST', body: {
              'email': _email.text.trim(),
              'password': _pass.text,
            });
      widget.api.token = res['token'] as String?;
      final loggedUser = Map<String, dynamic>.from(res['user'] as Map);
      await widget.onLoggedIn(loggedUser);
      if (mounted && loggedUser['email_verified'] == false) {
        await showEmailVerificationDialog(context, widget.api, loggedUser,
            onVerified: (u) => widget.onLoggedIn(u));
      }
      if (_registerMode && mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(_role == 'photographer'
              ? 'تم إنشاء حساب المصور! علامة التوثيق يمنحها مدير المنصة بعد مراجعة حسابك.'
              : 'تم إنشاء حساب العميل! تقدر تحجز وتتابع حجوزاتك من حسابك.')),
        );
      }
      // Popup mode: close the popup once login/registration (and the
      // email-verification step above) is done.
      widget.onCompleted?.call();
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.all(20),
      children: [
        if (widget.popup) ...[
          SegmentedButton<bool>(
            segments: const [
              ButtonSegment(value: false, label: Text('تسجيل الدخول')),
              ButtonSegment(value: true, label: Text('حساب جديد')),
            ],
            selected: {_registerMode},
            onSelectionChanged:
                _busy ? null : (values) => setState(() => _registerMode = values.first),
          ),
          const SizedBox(height: 16),
        ] else ...[
          const SizedBox(height: 24),
          Text(
            _registerMode ? 'إنشاء حساب جديد' : 'تسجيل الدخول إلى المنصة',
            style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800),
          ),
          const SizedBox(height: 16),
        ],
        if (_registerMode) ...[
          const Text('أنت مين؟ اختر نوع حسابك', style: TextStyle(fontWeight: FontWeight.w800)),
          const SizedBox(height: 8),
          SegmentedButton<String>(
            segments: const [
              ButtonSegment(value: 'client', icon: Icon(Icons.person_outline), label: Text('عميل / زائر')),
              ButtonSegment(value: 'photographer', icon: Icon(Icons.camera_alt_outlined), label: Text('مصور')),
            ],
            selected: {_role},
            onSelectionChanged: (values) => setState(() => _role = values.first),
          ),
          const SizedBox(height: 8),
          Text(
            _role == 'photographer'
                ? 'حساب مصور: بروفايل وباقات واستقبال حجوزات.'
                : 'حساب عميل: بحث وحجز ومتابعة حجوزاتك، من غير ما تظهر كمصور.',
            style: const TextStyle(color: Colors.grey),
          ),
          const SizedBox(height: 14),
          TextField(
            controller: _name,
            decoration: InputDecoration(
              labelText: _role == 'photographer' ? 'اسم المصور / الاستوديو' : 'الاسم الكامل',
              border: const OutlineInputBorder(),
            ),
          ),
          const SizedBox(height: 10),
          TextField(
            controller: _phone,
            keyboardType: TextInputType.phone,
            decoration: InputDecoration(labelText: 'رقم الموبايل (+${countryByCode(_country).dialCode} …)', border: const OutlineInputBorder()),
          ),
          if (_role == 'photographer') ...[
          const SizedBox(height: 10),
          TextField(
            controller: _nationalId,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'الرقم القومي (14 رقمًا) *', border: OutlineInputBorder()),
          ),
          const SizedBox(height: 10),
          const Align(alignment: AlignmentDirectional.centerStart, child: Text('التخصصات (اختر واحدًا أو أكثر)', style: TextStyle(fontWeight: FontWeight.w700))),
          const SizedBox(height: 6),
          Wrap(spacing: 6, runSpacing: 6, children: kCategories.where((c) => c['id'] != 'all').map((c) => FilterChip(
            label: Text(c['label']!),
            selected: _specialties.contains(c['id']),
            onSelected: (sel) => setState(() => sel ? _specialties.add(c['id']!) : _specialties.remove(c['id'])),
          )).toList()),
          const SizedBox(height: 10),
          SizedBox(
            width: double.infinity,
            child: OutlinedButton.icon(
              onPressed: _detectingPlace ? null : _detectPlace,
              icon: const Icon(Icons.my_location, size: 18),
              label: Text(_detectingPlace ? 'جاري تحديد موقعك…' : 'حدد مكاني تلقائيًا'),
            ),
          ),
          const SizedBox(height: 10),
          DropdownButtonFormField<String>(
            key: ValueKey('reg-country-$_country'),
            initialValue: _country,
            isExpanded: true,
            decoration: const InputDecoration(labelText: 'الدولة', border: OutlineInputBorder()),
            items: kCountries
                .map((c) => DropdownMenuItem(value: c.code, child: Text('${c.name} (+${c.dialCode})')))
                .toList(),
            onChanged: (v) => setState(() {
              _country = v ?? 'EG';
              _city = countryByCode(_country).cities.first;
              final areas = areasFor(_country, _city);
              _area = areas.isEmpty ? '__other__' : areas.first;
            }),
          ),
          const SizedBox(height: 10),
          DropdownButtonFormField<String>(
            key: ValueKey('reg-city-$_country-$_city'),
            initialValue: _city,
            isExpanded: true,
            decoration: const InputDecoration(labelText: 'المدينة', border: OutlineInputBorder()),
            items: [
              ...countryByCode(_country).cities.map((c) => DropdownMenuItem(value: c, child: Text(c))),
              const DropdownMenuItem(value: '__other__', child: Text('مدينة أخرى…')),
            ],
            onChanged: (v) => setState(() {
              _city = v ?? countryByCode(_country).cities.first;
              final areas = areasFor(_country, _city);
              _area = areas.isEmpty ? '__other__' : areas.first;
            }),
          ),
          if (_city == '__other__') ...[
            const SizedBox(height: 10),
            TextField(controller: _cityOther, decoration: const InputDecoration(labelText: 'اكتب اسم مدينتك', border: OutlineInputBorder())),
          ],
          if (_city != 'القاهرة الكبرى') ...[
          const SizedBox(height: 10),
          DropdownButtonFormField<String>(
            key: ValueKey('reg-area-$_country-$_city-$_area'),
            initialValue: _area,
            isExpanded: true,
            decoration: const InputDecoration(labelText: 'المنطقة', border: OutlineInputBorder()),
            items: [
              ...areasFor(_country, _city).map((a) => DropdownMenuItem(value: a, child: Text(a))),
              const DropdownMenuItem(value: '__other__', child: Text('منطقة أخرى…')),
            ],
            onChanged: (v) => setState(() => _area = v ?? '__other__'),
          ),
          if (_area == '__other__') ...[
            const SizedBox(height: 10),
            TextField(controller: _areaOther, decoration: const InputDecoration(labelText: 'اكتب اسم منطقتك', border: OutlineInputBorder())),
          ],
          ],
          ],
          const SizedBox(height: 10),
        ],
        TextField(
          controller: _email,
          keyboardType: TextInputType.emailAddress,
          decoration: const InputDecoration(labelText: 'البريد الإلكتروني', border: OutlineInputBorder()),
        ),
        const SizedBox(height: 10),
        TextField(controller: _pass, obscureText: true, decoration: const InputDecoration(labelText: 'كلمة المرور', border: OutlineInputBorder())),
        if (_registerMode) ...[
          const SizedBox(height: 10),
          TextField(controller: _referralCode, decoration: const InputDecoration(labelText: 'كود دعوة صديق (اختياري)', border: OutlineInputBorder())),
        ],
        const SizedBox(height: 14),
        SizedBox(
          width: double.infinity,
          child: FilledButton(
            onPressed: _busy ? null : _submit,
            child: Text(_busy
                ? 'جاري التنفيذ...'
                : (_registerMode ? (_role == 'photographer' ? 'إنشاء حساب مصور' : 'إنشاء حساب عميل') : 'دخول')),
          ),
        ),
        if (!widget.popup) ...[
          const SizedBox(height: 8),
          TextButton(
            onPressed: _busy ? null : () => setState(() => _registerMode = !_registerMode),
            child: Text(_registerMode
                ? 'عندك حساب بالفعل؟ سجّل الدخول'
                : 'جديد على كادر؟ أنشئ حسابك كعميل أو مصور مجانًا'),
          ),
        ],
      ],
    );
  }
}

class DashboardScreen extends StatefulWidget {
  final ApiClient api;
  final Map<String, dynamic> user;
  final String Function(int) formatPrice;
  final Future<void> Function() onRefreshCatalog;

  const DashboardScreen({
    super.key,
    required this.api,
    required this.user,
    required this.formatPrice,
    required this.onRefreshCatalog,
  });

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  Map<String, dynamic>? _dash;
  Map<String, dynamic>? _team;
  Map<String, dynamic>? _accounts;
  Map<String, dynamic>? _visitors;
  Map<String, dynamic>? _support;
  Map<String, dynamic>? _featured;
  Map<String, dynamic>? _adminFeatured;
  String _accountQuery = '';
  String _accountSection = 'all';
  String _adminSection = 'photographers';
  String _mySection = '';
  // Temporary note for photographers only (add photos of your work):
  // shown until the photographer closes it, remembered per profile.
  bool _photoNoteDismissed = false;
  final GlobalKey _myPackagesKey = GlobalKey();
  final GlobalKey _myBookingsKey = GlobalKey();
  final GlobalKey _myProfileKey = GlobalKey();
  final GlobalKey _myPhotosKey = GlobalKey();
  final GlobalKey _myAvailabilityKey = GlobalKey();
  DateTime _availMonth = DateTime(DateTime.now().year, DateTime.now().month);
  final Set<String> _availSelected = {};
  bool _loading = true;
  Timer? _visitorsLiveTimer;

  bool get _isStaff => widget.user['admin_role'] != null || widget.user['role'] == 'admin';
  bool _can(String permission) =>
      ((widget.user['permissions'] as List<dynamic>?) ?? []).contains(permission);

  @override
  void initState() {
    super.initState();
    _loadPhotoNoteState();
    _load();
    // Live visitors square: real-time, refresh every 2 seconds.
    _visitorsLiveTimer =
        Timer.periodic(const Duration(seconds: 2), (_) => _refreshVisitorsLive());
  }

  @override
  void dispose() {
    _visitorsLiveTimer?.cancel();
    super.dispose();
  }

  String get _photoNoteKey =>
      'kadr_photo_note_dismissed_${widget.user['photographer_id'] ?? ''}';

  Future<void> _loadPhotoNoteState() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      if (mounted) {
        setState(() => _photoNoteDismissed = prefs.getBool(_photoNoteKey) ?? false);
      }
    } catch (_) {}
  }

  Future<void> _dismissPhotoNote() async {
    setState(() => _photoNoteDismissed = true);
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setBool(_photoNoteKey, true);
    } catch (_) {}
  }

  Future<void> _refreshVisitorsLive() async {
    if (!_isStaff || !mounted) return;
    try {
      final visitors = Map<String, dynamic>.from(
          ((await widget.api.request('/api/admin/visitors'))['visitors'] as Map?) ?? {});
      if (mounted) setState(() => _visitors = visitors);
    } catch (_) {}
  }

  Future<void> _load() async {
    setState(() => _loading = true);
    try {
      if (!_isStaff && widget.user['role'] == 'photographer') {
        final res = await widget.api.request('/api/me/photographer');
        Map<String, dynamic>? featured;
        try {
          featured = await widget.api.request('/api/me/featured');
        } catch (_) {}
        if (mounted) {
          setState(() {
            _dash = res;
            _featured = featured;
          });
        }
      } else if (_isStaff) {
        final res = await widget.api.request('/api/admin/overview');
        Map<String, dynamic>? team;
        if (_can('team')) {
          team = await widget.api.request('/api/admin/members');
        }
        Map<String, dynamic>? accounts;
        if (_can('accounts')) {
          accounts = await widget.api.request('/api/admin/accounts');
        }
        Map<String, dynamic>? visitors;
        try {
          visitors = Map<String, dynamic>.from(
              ((await widget.api.request('/api/admin/visitors'))['visitors'] as Map?) ?? {});
        } catch (_) {
          visitors = Map<String, dynamic>.from((res['visitors'] as Map?) ?? {});
        }
        Map<String, dynamic>? support;
        if (_can('support')) {
          try {
            support = await widget.api.request('/api/admin/support/conversations');
          } catch (_) {}
        }
        Map<String, dynamic>? adminFeatured;
        if (_can('featured')) {
          try {
            adminFeatured = await widget.api.request('/api/admin/featured');
          } catch (_) {}
        }
        if (mounted) {
          setState(() {
            _dash = res;
            _team = team;
            _accounts = accounts;
            _visitors = visitors;
            _support = support;
            _adminFeatured = adminFeatured;
          });
        }
      } else {
        final res = await widget.api.request('/api/bookings');
        if (mounted) setState(() => _dash = res);
      }
    } catch (_) {}
    if (mounted) setState(() => _loading = false);
  }

  Future<bool> _confirmDialog(String title, String message, String confirmLabel) async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(title),
        content: Text(message),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx, false), child: const Text('إلغاء')),
          FilledButton(onPressed: () => Navigator.pop(ctx, true), child: Text(confirmLabel)),
        ],
      ),
    );
    return ok == true;
  }

  Future<void> _applyAvailability(String status) async {
    if (_availSelected.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('حدد يوم واحد على الأقل')));
      return;
    }
    try {
      await widget.api.request('/api/me/availability/bulk', method: 'POST', body: {
        'dates': _availSelected.toList()..sort(),
        'status': status,
        'note': '',
      });
      _availSelected.clear();
      await _load();
      await widget.onRefreshCatalog();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('تم تحديث مواعيد التوفر!')));
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(e.toString())));
      }
    }
  }

  Future<void> _accountAction(String path, String method, String doneMessage) async {
    try {
      await widget.api.request(path, method: method);
      await _load();
      await widget.onRefreshCatalog();
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(doneMessage)));
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
    }
  }

  Future<void> _changeAvatar() async {
    try {
      final picked = await ImagePicker().pickImage(
        source: ImageSource.gallery,
        maxWidth: 1024,
        maxHeight: 1024,
        imageQuality: 85,
      );
      if (picked == null) return;
      final bytes = await picked.readAsBytes();
      final name = picked.name.isEmpty ? 'avatar.jpg' : picked.name;
      final url = await widget.api.uploadImage(bytes, name);
      await widget.api.request('/api/me/photographer',
          method: 'PUT', body: {'avatar_url': url});
      await _load();
      await widget.onRefreshCatalog();
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('تم تحديث صورة البروفايل!')));
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
      }
    }
  }

  Future<void> _removeAvatar() async {
    if (!await _confirmDialog('حذف الصورة', 'تحذف صورة البروفايل؟', 'حذف')) return;
    try {
      await widget.api.request('/api/me/photographer',
          method: 'PUT', body: {'avatar_url': ''});
      await _load();
      await widget.onRefreshCatalog();
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('تم حذف صورة البروفايل')));
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
      }
    }
  }

  /// Upload a portfolio photo or video inside this photographer's
  /// TOTAL storage (50 MB for everything together by default).
  Future<void> _uploadPortfolioMedia({required bool video}) async {
    try {
      final picker = ImagePicker();
      final picked = video
          ? await picker.pickVideo(source: ImageSource.gallery)
          : await picker.pickImage(source: ImageSource.gallery);
      if (picked == null) return;
      final bytes = await picked.readAsBytes();
      final me = Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {});
      final storageLimitMb =
          (me['storage_limit_mb'] as num?)?.toInt() ?? 50;
      final storageUsedMb = (me['storage_used_mb'] as num?) ?? 0;
      final storageRemainingMb =
          (me['storage_remaining_mb'] as num?) ??
              (storageLimitMb - storageUsedMb);
      if (bytes.length > storageRemainingMb * 1024 * 1024) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(SnackBar(
              content: Text(
                  'مساحتك الإجمالية $storageLimitMb ميجابايت (المستخدم $storageUsedMb والمتبقي $storageRemainingMb) — امسح حاجة من أعمالك أو اطلب من الإدارة تزود مساحتك')));
        }
        return;
      }
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('جاري الرفع…')));
      }
      final name = picked.name.isEmpty
          ? (video ? 'video.mp4' : 'photo.jpg')
          : picked.name;
      final up = await widget.api.uploadMedia(bytes, name);
      await widget.api.request('/api/me/portfolio', method: 'POST', body: {
        'image_url': up['url'],
        'title': video ? 'فيديو من أعمالي' : 'عمل جديد',
        'media_type': up['media_type'] ?? (video ? 'video' : 'photo'),
      });
      await _load();
      await widget.onRefreshCatalog();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(
            content: Text(video ? 'تم رفع الفيديو في معرضك!' : 'تم رفع الصورة في معرضك!')));
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(e.toString())));
      }
    }
  }

  /// Kadr Cut: the video editor runs in the browser on the device
  /// itself; edit there, download the result, then upload it with
  /// «رفع فيديو».
  Future<void> _openVideoMontage() async {
    final base = widget.api.baseUrl.replaceAll(RegExp(r'/+$'), '');
    await launchUrl(Uri.parse('$base/montage/'),
        mode: LaunchMode.externalApplication);
    if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
          content: Text(
              'قص وادمج واكتب على الفيديو، نزّل النتيجة، وبعدين ارفعها من «رفع فيديو»')));
    }
  }

  /// Admin welcome message with channel choice: email / support / both.
  Future<void> _sendWelcome(Map<String, dynamic> a) async {
    final channel = await showDialog<String>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('رسالة ترحيب لـ ${a['name']}'),
        content: const Text('تبعتها إزاي؟'),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(ctx),
              child: const Text('إلغاء')),
          TextButton(
              onPressed: () => Navigator.pop(ctx, 'email'),
              child: const Text('📧 على الإيميل بس')),
          TextButton(
              onPressed: () => Navigator.pop(ctx, 'support'),
              child: const Text('💬 رسالة دعم بس')),
          FilledButton(
              onPressed: () => Navigator.pop(ctx, 'both'),
              child: const Text('📧💬 على الاتنين')),
        ],
      ),
    );
    if (channel == null) return;
    try {
      final res = await widget.api.request(
          '/api/admin/support/welcome/${a['id']}',
          method: 'POST',
          body: {'channel': channel});
      final emailOk = res['email_queued'] == true;
      final msg = channel == 'email'
          ? (emailOk
              ? 'اتبعتت رسالة الترحيب على الإيميل'
              : 'الإيميل لسه مش مفعّل على السيرفر')
          : channel == 'support'
              ? 'اتبعتت رسالة الترحيب في الدعم'
              : emailOk
                  ? 'اتبعتت رسالة الترحيب على الإيميل والدعم'
                  : 'اتبعتت في الدعم، والإيميل لسه مش مفعّل';
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(msg)));
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text(e.toString())));
      }
    }
  }

  Future<void> _addPackageDialog([Map<String, dynamic>? existing]) async {
    final nameCtrl = TextEditingController(text: existing?['name']?.toString() ?? '');
    final priceCtrl = TextEditingController(
        text: existing == null ? '3500' : '${(existing['price_egp'] as num?)?.toInt() ?? 3500}');
    final durCtrl = TextEditingController(text: existing?['duration']?.toString() ?? '3 ساعات');

    await showDialog<void>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text(existing == null ? 'إضافة باقة سعرية جديدة' : 'تعديل الباقة'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(controller: nameCtrl, decoration: const InputDecoration(labelText: 'اسم الباقة')),
            TextField(controller: priceCtrl, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'السعر (ج.م)')),
            TextField(controller: durCtrl, decoration: const InputDecoration(labelText: 'المدة')),
          ],
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('إلغاء')),
          FilledButton(
            onPressed: () async {
              try {
                await widget.api.request(
                  existing == null ? '/api/me/packages' : '/api/me/packages/${existing['id']}',
                  method: existing == null ? 'POST' : 'PUT',
                  body: {
                    'name': nameCtrl.text.trim(),
                    'price_egp': int.tryParse(priceCtrl.text.trim()) ?? 2000,
                    'duration': durCtrl.text.trim(),
                    'featured': existing?['featured'] == true,
                    'features': existing == null
                        ? ['صور معدلة بأعلى جودة', 'تسليم إلكتروني سريع']
                        : ((existing['features'] as List<dynamic>?) ?? []),
                  },
                );
                if (ctx.mounted) Navigator.pop(ctx);
                await _load();
                await widget.onRefreshCatalog();
              } catch (e) {
                if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
              }
            },
            child: Text(existing == null ? 'حفظ الباقة' : 'حفظ التعديل'),
          ),
        ],
      ),
    );
  }


  Future<void> _editProfileDialog() async {
    final p = Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {});
    if (p.isEmpty) return;
    final specs = <String>{...((p['specialties'] as List<dynamic>?)?.map((e) => e.toString()) ?? [p['specialty']?.toString() ?? 'weddings'])};
    var country = p['country']?.toString() ?? 'EG';
    var city = p['city']?.toString() ?? countryByCode(country).cities.first;
    if (!countryByCode(country).cities.contains(city)) city = '__other__';
    final cityOther = TextEditingController(text: city == '__other__' ? (p['city']?.toString() ?? '') : '');
    var area = p['area']?.toString() ?? '';
    final areaOther = TextEditingController();
    if (!areasFor(country, city).contains(area)) { areaOther.text = area; area = '__other__'; }
    await showDialog<void>(
      context: context,
      builder: (ctx) => StatefulBuilder(builder: (ctx, setLocal) => AlertDialog(
        title: const Text('تعديل البروفايل'),
        content: SingleChildScrollView(child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
          const Text('التخصصات (اختر واحدًا أو أكثر)', style: TextStyle(fontWeight: FontWeight.w700)),
          const SizedBox(height: 6),
          Wrap(spacing: 6, runSpacing: 6, children: kCategories.where((c) => c['id'] != 'all').map((c) => FilterChip(
            label: Text(c['label']!), selected: specs.contains(c['id']),
            onSelected: (sel) => setLocal(() => sel ? specs.add(c['id']!) : specs.remove(c['id'])),
          )).toList()),
          const SizedBox(height: 12),
          SizedBox(
            width: double.infinity,
            child: OutlinedButton.icon(
              onPressed: () async {
                try {
                  final res = await const MethodChannel('kadr/location')
                      .invokeMapMethod<String, dynamic>('getCurrentLocation');
                  final lat = (res?['latitude'] as num?)?.toDouble();
                  final lng = (res?['longitude'] as num?)?.toDouble();
                  final hit =
                      (lat == null || lng == null) ? null : nearestSupportedCity(lat, lng);
                  if (hit == null) {
                    if (mounted) {
                      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
                          content: Text('تعذر تحديد موقعك، اختر دولتك ومدينتك يدويًا')));
                    }
                    return;
                  }
                  final detectedArea =
                      nearestSupportedArea(hit.country, hit.city, lat!, lng!);
                  setLocal(() {
                    country = hit.country;
                    city = hit.city;
                    final areas = areasFor(country, city);
                    area = detectedArea ?? (areas.isEmpty ? '__other__' : areas.first);
                  });
                  if (mounted) {
                    ScaffoldMessenger.of(context).showSnackBar(SnackBar(
                        content: Text(
                            'تم تحديد مكانك: ${detectedArea != null ? '$detectedArea، ' : ''}${hit.city}، ${countryByCode(hit.country).name}')));
                  }
                } catch (_) {
                  if (mounted) {
                    ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
                        content: Text('تعذر تحديد موقعك، اختر دولتك ومدينتك يدويًا')));
                  }
                }
              },
              icon: const Icon(Icons.my_location, size: 18),
              label: const Text('حدد مكاني تلقائيًا'),
            ),
          ),
          const SizedBox(height: 10),
          DropdownButtonFormField<String>(key: ValueKey('dp-country-$country'), initialValue: country, isExpanded: true,
            decoration: const InputDecoration(labelText: 'الدولة', border: OutlineInputBorder()),
            items: kCountries.map((c) => DropdownMenuItem(value: c.code, child: Text(c.name))).toList(),
            onChanged: (v) => setLocal(() { country = v ?? 'EG'; city = countryByCode(country).cities.first; final a = areasFor(country, city); area = a.isEmpty ? '__other__' : a.first; })),
          const SizedBox(height: 10),
          DropdownButtonFormField<String>(key: ValueKey('dp-city-$country-$city'), initialValue: city, isExpanded: true,
            decoration: const InputDecoration(labelText: 'المدينة', border: OutlineInputBorder()),
            items: [...countryByCode(country).cities.map((c) => DropdownMenuItem(value: c, child: Text(c))), const DropdownMenuItem(value: '__other__', child: Text('مدينة أخرى…'))],
            onChanged: (v) => setLocal(() { city = v ?? countryByCode(country).cities.first; final a = areasFor(country, city); area = a.isEmpty ? '__other__' : a.first; })),
          if (city == '__other__') ...[const SizedBox(height: 10), TextField(controller: cityOther, decoration: const InputDecoration(labelText: 'اكتب اسم مدينتك', border: OutlineInputBorder()))],
          if (city != 'القاهرة الكبرى') ...[
          const SizedBox(height: 10),
          DropdownButtonFormField<String>(key: ValueKey('dp-area-$country-$city-$area'), initialValue: area, isExpanded: true,
            decoration: const InputDecoration(labelText: 'المنطقة', border: OutlineInputBorder()),
            items: [...areasFor(country, city).map((a) => DropdownMenuItem(value: a, child: Text(a))), const DropdownMenuItem(value: '__other__', child: Text('منطقة أخرى…'))],
            onChanged: (v) => setLocal(() => area = v ?? '__other__')),
          if (area == '__other__') ...[const SizedBox(height: 10), TextField(controller: areaOther, decoration: const InputDecoration(labelText: 'اكتب اسم منطقتك', border: OutlineInputBorder()))],
          ],
        ])),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('إلغاء')),
          FilledButton(onPressed: () async {
            if (specs.isEmpty) {
              ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('اختر تخصصًا واحدًا على الأقل')));
              return;
            }
            try {
              await widget.api.request('/api/me/photographer', method: 'PUT', body: {
                'specialties': specs.toList(), 'specialty': specs.first, 'country': country,
                'city': city == '__other__' ? cityOther.text.trim() : city,
                'area': city == 'القاهرة الكبرى' ? '' : (area == '__other__' ? areaOther.text.trim() : area),
              });
              if (ctx.mounted) Navigator.pop(ctx);
              await _load(); await widget.onRefreshCatalog();
            } catch (e) {
              if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
            }
          }, child: const Text('حفظ')),
        ],
      )),
    );
  }

  Future<void> _featuredOrderDialog() async {
    final plans = ((_featured?['plans'] as List<dynamic>?) ?? [])
        .map((e) => Map<String, dynamic>.from(e as Map))
        .toList();
    if (plans.isEmpty) return;
    var days = (plans.first['days'] as num).toInt();
    final noteCtrl = TextEditingController();
    await showDialog<void>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) => AlertDialog(
          title: const Text('⭐ المصور المميز'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text('ميّز بروفايلك عشان يظهر في أول نتائج البحث مع شارة «مصور مميز» طول مدة الخطة. الطلب بيتراجع بعد تأكيد الدفع.'),
              const SizedBox(height: 12),
              DropdownButtonFormField<int>(
                initialValue: days,
                decoration: const InputDecoration(labelText: 'الخطة', border: OutlineInputBorder()),
                items: plans
                    .map((pl) => DropdownMenuItem<int>(
                          value: (pl['days'] as num).toInt(),
                          child: Text('${pl['days']} يوم — ${widget.formatPrice((pl['price_egp'] as num).toInt())}'),
                        ))
                    .toList(),
                onChanged: (v) => setLocal(() => days = v ?? days),
              ),
              const SizedBox(height: 10),
              TextField(
                controller: noteCtrl,
                maxLength: 300,
                decoration: const InputDecoration(
                  labelText: 'ملاحظة الدفع (رقم التحويل مثلًا)',
                  border: OutlineInputBorder(),
                ),
              ),
            ],
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('إلغاء')),
            FilledButton(
              onPressed: () async {
                try {
                  await widget.api.request('/api/me/featured/orders',
                      method: 'POST',
                      body: {'days': days, 'payment_note': noteCtrl.text.trim()});
                  if (ctx.mounted) Navigator.pop(ctx);
                  await _load();
                  if (mounted) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(content: Text('تم إرسال طلب التمييز، هيتراجع بعد تأكيد الدفع')),
                    );
                  }
                } catch (e) {
                  if (mounted) {
                    ScaffoldMessenger.of(context)
                        .showSnackBar(SnackBar(content: Text(e.toString())));
                  }
                }
              },
              child: const Text('طلب التمييز'),
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _featuredConfigDialog() async {
    final cfg = Map<String, dynamic>.from((_adminFeatured?['config'] as Map?) ?? {});
    var enabled = cfg['setting_enabled'] == true;
    final plans = ((cfg['plans'] as List<dynamic>?) ?? [])
        .map((e) => Map<String, dynamic>.from(e as Map))
        .toList();
    final ctrls = {
      for (final pl in plans)
        (pl['days'] as num).toInt():
            TextEditingController(text: '${pl['price_egp'] ?? 0}')
    };
    await showDialog<void>(
      context: context,
      builder: (ctx) => StatefulBuilder(
        builder: (ctx, setLocal) => AlertDialog(
          title: const Text('إعدادات المصور المميز'),
          content: SingleChildScrollView(
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(cfg['enabled'] == true
                    ? 'مفعّلة وظاهرة للزوار'
                    : 'غير مفعّلة — مش ظاهرة للزوار. التفعيل محتاج KADR_FEATURED_PHOTOGRAPHERS=1 على السيرفر وتشغيل الإعداد هنا وتسعير خطة.'),
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: const Text('تشغيل إعداد المصور المميز'),
                  value: enabled,
                  onChanged: (v) => setLocal(() => enabled = v),
                ),
                for (final pl in plans) ...[
                  TextField(
                    controller: ctrls[(pl['days'] as num).toInt()],
                    keyboardType: TextInputType.number,
                    decoration: InputDecoration(
                      labelText: 'سعر ${pl['days']} يوم (ج.م)',
                      border: const OutlineInputBorder(),
                    ),
                  ),
                  const SizedBox(height: 10),
                ],
              ],
            ),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('إلغاء')),
            FilledButton(
              onPressed: () async {
                try {
                  await widget.api.request('/api/admin/featured/config',
                      method: 'PUT',
                      body: {
                        'enabled': enabled,
                        'plans': [
                          for (final e in ctrls.entries)
                            {
                              'days': e.key,
                              'price_egp': int.tryParse(e.value.text.trim()) ?? 0
                            }
                        ],
                      });
                  if (ctx.mounted) Navigator.pop(ctx);
                  await _load();
                } catch (e) {
                  if (mounted) {
                    ScaffoldMessenger.of(context)
                        .showSnackBar(SnackBar(content: Text(e.toString())));
                  }
                }
              },
              child: const Text('حفظ'),
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _addMemberDialog() async {
    final emailCtrl = TextEditingController();
    var role = 'moderator';
    await showDialog<void>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('إضافة عضو إدارة'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: emailCtrl,
              keyboardType: TextInputType.emailAddress,
              decoration: const InputDecoration(labelText: 'بريد العضو'),
            ),
            DropdownButtonFormField<String>(
              initialValue: role,
              decoration: const InputDecoration(labelText: 'الدور'),
              items: const [
                DropdownMenuItem(value: 'admin', child: Text('أدمن')),
                DropdownMenuItem(value: 'moderator', child: Text('مشرف')),
                DropdownMenuItem(value: 'editor', child: Text('محرر')),
              ],
              onChanged: (v) => role = v ?? 'moderator',
            ),
            const SizedBox(height: 8),
            const Text('لو العضو لسه ما سجلش، الدعوة تتفعّل تلقائيًا أول ما يسجل بنفس البريد.'),
          ],
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('إلغاء')),
          FilledButton(
            onPressed: () async {
              try {
                await widget.api.request('/api/admin/members', method: 'POST',
                    body: {'email': emailCtrl.text.trim(), 'admin_role': role});
                if (ctx.mounted) Navigator.pop(ctx);
                await _load();
              } catch (e) {
                if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
              }
            },
            child: const Text('إضافة'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator());
    final bookings = (_dash?['bookings'] as List<dynamic>? ?? []);
    final isPhotog = widget.user['role'] == 'photographer';
    final myPhotographer =
        Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {});
    final stats = Map<String, dynamic>.from((_dash?['stats'] as Map?) ?? {});
    final adminPhotographers = (_dash?['photographers'] as List<dynamic>? ?? []);
    final adminReviews = (_dash?['reviews'] as List<dynamic>? ?? []);
    Widget statCard(String section, Object? count, String label, {int badge = 0}) {
      final active = _adminSection == section;
      final scheme = Theme.of(context).colorScheme;
      return Card(
        color: active ? scheme.primaryContainer : null,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
          side: BorderSide(color: active ? scheme.primary : scheme.outlineVariant, width: active ? 2 : 1),
        ),
        child: InkWell(
          borderRadius: BorderRadius.circular(12),
          onTap: () async {
            setState(() => _adminSection = section);
            if (section == 'accounts') {
              // Opening the accounts list marks new accounts seen on
              // the server, so the red badge clears right away.
              try {
                final accounts = await widget.api.request('/api/admin/accounts');
                if (mounted) {
                  setState(() {
                    _accounts = accounts;
                    final statsMap = _dash?['stats'];
                    if (statsMap is Map) statsMap['new_accounts'] = 0;
                  });
                }
              } catch (_) {}
            }
          },
          child: Stack(
            children: [
              Padding(
                padding: const EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Text('${count ?? 0}', style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800)),
                    Text(label, style: TextStyle(fontWeight: active ? FontWeight.w700 : FontWeight.w400)),
                  ],
                ),
              ),
              // Red badge: how many accounts registered since the
              // admin last opened the accounts list.
              if (badge > 0)
                PositionedDirectional(
                  top: 8,
                  end: 8,
                  child: CircleAvatar(
                    radius: 12,
                    backgroundColor: Colors.red,
                    child: Text(badge > 99 ? '99+' : '$badge',
                        style: const TextStyle(color: Colors.white, fontSize: 12)),
                  ),
                ),
            ],
          ),
        ),
      );
    }

    void scrollToKey(GlobalKey key) {
      final ctx = key.currentContext;
      if (ctx != null) {
        Scrollable.ensureVisible(ctx,
            duration: const Duration(milliseconds: 400), alignment: 0.05);
      }
    }

    // Photographer («أعمالي») stat squares are clickable too: each
    // square opens its own section, same as the website.
    Widget myStatCard(String section, String count, String label, VoidCallback onTap) {
      final active = _mySection == section;
      final scheme = Theme.of(context).colorScheme;
      return Card(
        color: active ? scheme.primaryContainer : null,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
          side: BorderSide(color: active ? scheme.primary : scheme.outlineVariant, width: active ? 2 : 1),
        ),
        child: InkWell(
          borderRadius: BorderRadius.circular(12),
          onTap: () {
            setState(() => _mySection = section);
            onTap();
          },
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text(count, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800)),
                Text(label, style: TextStyle(fontWeight: active ? FontWeight.w700 : FontWeight.w400)),
              ],
            ),
          ),
        ),
      );
    }

    Widget mySectionSquare(String section, String label, IconData icon, GlobalKey key) {
      final active = _mySection == section;
      final scheme = Theme.of(context).colorScheme;
      return Card(
        color: active ? scheme.primaryContainer : null,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
          side: BorderSide(color: active ? scheme.primary : scheme.outlineVariant, width: active ? 2 : 1),
        ),
        child: InkWell(
          borderRadius: BorderRadius.circular(12),
          onTap: () {
            setState(() => _mySection = section);
            scrollToKey(key);
          },
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(icon, color: active ? scheme.primary : null),
                const SizedBox(height: 6),
                Text(label, textAlign: TextAlign.center,
                    style: TextStyle(fontWeight: active ? FontWeight.w800 : FontWeight.w600)),
              ],
            ),
          ),
        ),
      );
    }

    return RefreshIndicator(
      onRefresh: _load,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          // Centered dashboard banner; the account photo and name
          // now live up in the app bar beside the Kadr logo.
          Container(
            width: double.infinity,
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 16),
            decoration: BoxDecoration(
              gradient: const LinearGradient(
                colors: [Color(0x47D9A056), Color(0x1FB87C32)],
              ),
              border: Border.all(color: const Color(0x73D9A056)),
              borderRadius: BorderRadius.circular(14),
            ),
            child: Text(
              isPhotog ? 'لوحة تحكم المصور' : (_isStaff ? 'لوحة الإدارة' : 'أعمالي'),
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w800),
            ),
          ),
          if (isPhotog) ...[
            if (!_photoNoteDismissed) ...[
              const SizedBox(height: 12),
              Container(
                width: double.infinity,
                padding: const EdgeInsets.fromLTRB(16, 14, 16, 14),
                decoration: BoxDecoration(
                  gradient: const LinearGradient(
                    colors: [Color(0x59D9A056), Color(0x26B87C32)],
                  ),
                  border: Border.all(color: const Color(0x8CD9A056)),
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Expanded(
                          child: Text(
                            '📸 ملحوظة: يُفضّل تضيف صور من شغلك',
                            style: TextStyle(fontSize: 16, fontWeight: FontWeight.w800),
                          ),
                        ),
                        IconButton(
                          icon: const Icon(Icons.close, size: 20),
                          tooltip: 'إغلاق الملحوظة',
                          visualDensity: VisualDensity.compact,
                          onPressed: _dismissPhotoNote,
                        ),
                      ],
                    ),
                    const Text(
                      'صور شغلك بتظهر في السلايدر اللي فوق بروفايلك، وبتخلي العملاء يشوفوا مستواك ويثقوا فيك ويحجزوا أسرع.',
                    ),
                    const SizedBox(height: 10),
                    FilledButton(
                      onPressed: () {
                        setState(() => _mySection = 'photos');
                        scrollToKey(_myPhotosKey);
                      },
                      child: const Text('ضيف صور شغلك'),
                    ),
                  ],
                ),
              ),
            ],
            const SizedBox(height: 12),
            Builder(builder: (context) {
              final me = Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {});
              final pending = bookings.where((b) => (b as Map)['status'] == 'pending').length;
              void openMyProfile() {
                if (me.isEmpty) return;
                Navigator.of(context).push(MaterialPageRoute<void>(
                  builder: (_) => ProfileScreen(
                    api: widget.api,
                    summary: me,
                    formatPrice: widget.formatPrice,
                    currentUser: widget.user,
                    onDataChanged: _load,
                  ),
                ));
              }

              return GridView.count(
                crossAxisCount: 2,
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                mainAxisSpacing: 14,
                crossAxisSpacing: 14,
                childAspectRatio: 1.8,
                children: [
                  myStatCard(
                      'reviews',
                      '${(me['rating'] as num?)?.toStringAsFixed(1) ?? '0.0'} ★',
                      'تقييمك العام (${me['review_count'] ?? 0})',
                      openMyProfile),
                  myStatCard(
                      'packages',
                      '${((me['packages'] as List<dynamic>?) ?? []).length}',
                      'الباقات المنشورة',
                      () => scrollToKey(_myPackagesKey)),
                  myStatCard(
                      'photos',
                      '${((me['portfolio'] as List<dynamic>?) ?? []).length}',
                      'أعمال المعرض',
                      openMyProfile),
                  myStatCard('bookings', '$pending', 'حجوزات بانتظار التأكيد',
                      () => scrollToKey(_myBookingsKey)),
                  myStatCard(
                      'profile_visits',
                      '${((me['profile_visits'] as Map?)?['visitors'] as num?)?.toInt() ?? 0}',
                      '👁 زيارات بروفايلك (${((me['profile_visits'] as Map?)?['today_visitors'] as num?)?.toInt() ?? 0} النهاردة)',
                      openMyProfile),
                ],
              );
            }),
            const SizedBox(height: 12),
            GridView.count(
              crossAxisCount: 2,
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              mainAxisSpacing: 14,
              crossAxisSpacing: 14,
              childAspectRatio: 1.8,
              children: [
                mySectionSquare('profile', 'البيانات الأساسية', Icons.badge_outlined, _myProfileKey),
                mySectionSquare('packages', 'الباقات والأسعار', Icons.sell_outlined, _myPackagesKey),
                mySectionSquare('photos', 'رفع وإدارة الصور', Icons.photo_library_outlined, _myPhotosKey),
                mySectionSquare('availability', 'مواعيد التوفر', Icons.event_available_outlined, _myAvailabilityKey),
              ],
            ),
            const SizedBox(height: 8),
            Builder(builder: (context) {
              final me = Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {});
              return OutlinedButton.icon(
                onPressed: me.isEmpty ? null : () {
                  final base = widget.api.baseUrl.replaceAll(RegExp(r'/+$'), '');
                  final url = '$base/?photographer=${me['id']}';
                  showDialog<void>(
                    context: context,
                    builder: (ctx) => AlertDialog(
                      title: Text('باركود ${me['name']}'),
                      content: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Container(
                            color: Colors.white,
                            padding: const EdgeInsets.all(12),
                            child: QrImageView(data: url, size: 220),
                          ),
                          const SizedBox(height: 10),
                          const Text('امسح الباركود بكاميرا الموبايل وهيفتح بروفايلك على كادر.',
                              textAlign: TextAlign.center),
                        ],
                      ),
                      actions: [
                        TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('إغلاق')),
                        FilledButton.icon(
                          onPressed: () async {
                            Navigator.pop(ctx);
                            await downloadQrBarcode(context, url, me['id']);
                          },
                          icon: const Icon(Icons.download),
                          label: const Text('تنزيل الباركود'),
                        ),
                      ],
                    ),
                  );
                },
                icon: const Icon(Icons.qr_code_2),
                label: const Text('الباركود'),
              );
            }),
            const SizedBox(height: 12),
            Builder(builder: (context) {
              final me = Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {});
              final hasAvatar = (me['avatar_url']?.toString() ?? '').isNotEmpty;
              return Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('صورة البروفايل',
                      style: TextStyle(fontWeight: FontWeight.w800)),
                  const SizedBox(height: 6),
                  Wrap(spacing: 8, children: [
                    OutlinedButton.icon(
                      onPressed: _changeAvatar,
                      icon: const Icon(Icons.photo_camera_outlined, size: 18),
                      label: Text(hasAvatar ? 'تغيير الصورة' : 'رفع صورة'),
                    ),
                    if (hasAvatar)
                      TextButton.icon(
                        onPressed: _removeAvatar,
                        icon: const Icon(Icons.delete_outline, size: 18),
                        label: const Text('حذف الصورة'),
                      ),
                  ]),
                ],
              );
            }),
            const SizedBox(height: 8),
            KeyedSubtree(
              key: _myProfileKey,
              child: OutlinedButton.icon(
              onPressed: _editProfileDialog,
              icon: const Icon(Icons.edit_outlined),
              label: const Text('تعديل التخصصات والمنطقة'),
              ),
            ),
            const SizedBox(height: 8),
            FilledButton.icon(
              onPressed: () => _addPackageDialog(),
              icon: const Icon(Icons.add),
              label: const Text('إضافة باقة سعرية (تظهر فوراً على الموقع)'),
            ),
            const SizedBox(height: 14),
            Text('رفع وإدارة الصور والفيديو', key: _myPhotosKey,
                style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800)),
            Text(
                'مساحتك الإجمالية: ${(Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {})['storage_used_mb'] as num?) ?? 0} من ${(Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {})['storage_limit_mb'] as num?)?.toInt() ?? 50} ميجابايت (المتبقي ${(Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {})['storage_remaining_mb'] as num?) ?? 50})',
                style: const TextStyle(fontSize: 12)),
            const SizedBox(height: 8),
            Row(children: [
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: () => _uploadPortfolioMedia(video: false),
                  icon: const Icon(Icons.photo_library_outlined),
                  label: const Text('رفع صورة'),
                ),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: () => _uploadPortfolioMedia(video: true),
                  icon: const Icon(Icons.video_library_outlined),
                  label: const Text('رفع فيديو'),
                ),
              ),
            ]),
            const SizedBox(height: 8),
            SizedBox(
              width: double.infinity,
              child: FilledButton.icon(
                onPressed: _openVideoMontage,
                style: FilledButton.styleFrom(
                  backgroundColor: const Color(0xFFB87C32),
                  foregroundColor: const Color(0xFF181816),
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(16)),
                  elevation: 4,
                ),
                icon: const Icon(Icons.movie_creation, size: 32),
                label: const Text('Kadr Cut',
                    style:
                        TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
              ),
            ),
            const Text(
                'محرر الفيديو بتاع كادر: قص ودمج وكتابة وفلاتر، وبعدين ارفع النتيجة لمعرضك.',
                style: TextStyle(fontSize: 12)),
            Builder(builder: (context) {
              final me = Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {});
              final items = (me['portfolio'] as List<dynamic>?) ?? [];
              if (items.isEmpty) {
                return const Padding(
                  padding: EdgeInsets.only(top: 8),
                  child: Text('لسه ما رفعتش صور أو فيديو في معرضك.'),
                );
              }
              return Padding(
                padding: const EdgeInsets.only(top: 8),
                child: Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: items.map((raw) {
                    final item = Map<String, dynamic>.from(raw as Map);
                    final url = widget.api.resolveMediaUrl(item['src']?.toString());
                    final isVideo = item['media_type'] == 'video' ||
                        RegExp(r'\.(mp4|webm|mov)(\?|$)', caseSensitive: false)
                            .hasMatch(url);
                    return Stack(
                      children: [
                        GestureDetector(
                          onTap: isVideo
                              ? () => showDialog<void>(
                                    context: context,
                                    builder: (_) => PortfolioVideoDialog(url: url),
                                  )
                              : null,
                          child: ClipRRect(
                            borderRadius: BorderRadius.circular(12),
                            child: isVideo
                                ? Container(
                                    width: 104,
                                    height: 84,
                                    color: const Color(0xFF181816),
                                    child: const Column(
                                      mainAxisAlignment: MainAxisAlignment.center,
                                      children: [
                                        Icon(Icons.play_circle_fill,
                                            color: Color(0xFFD9A056), size: 34),
                                        Text('▶ فيديو',
                                            style: TextStyle(
                                                color: Colors.white,
                                                fontSize: 11,
                                                fontWeight: FontWeight.w800)),
                                      ],
                                    ),
                                  )
                                : Image.network(url,
                                    width: 104,
                                    height: 84,
                                    fit: BoxFit.cover,
                                    errorBuilder: (_, _, _) => Container(
                                          width: 104,
                                          height: 84,
                                          color: Theme.of(context)
                                              .colorScheme
                                              .surfaceContainerHighest,
                                          child: const Icon(Icons.image),
                                        )),
                          ),
                        ),
                        Positioned(
                          top: 2,
                          left: 2,
                          child: IconButton(
                            icon: const Icon(Icons.delete, color: Colors.red, size: 20),
                            tooltip: 'حذف',
                            onPressed: () async {
                              if (await _confirmDialog('حذف من المعرض',
                                  'تحذف ${isVideo ? 'الفيديو' : 'الصورة'} دي من معرضك؟', 'حذف')) {
                                await _accountAction(
                                    '/api/me/portfolio/${item['id']}',
                                    'DELETE',
                                    'تم الحذف من المعرض');
                              }
                            },
                          ),
                        ),
                      ],
                    );
                  }).toList(),
                ),
              );
            }),
            const SizedBox(height: 14),
            Text('إدارة نشر بروفايلك وباقاتك',
                key: _myPackagesKey,
                style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800)),
            const SizedBox(height: 8),
            Builder(builder: (context) {
              final me = Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {});
              final published = me['is_published'] != false;
              final myPackages = (me['packages'] as List<dynamic>?) ?? [];
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(published
                      ? 'بروفايلك منشور وظاهر للعملاء.'
                      : 'بروفايلك موقوف مؤقتًا ومش ظاهر للعملاء دلوقتي.'),
                  const SizedBox(height: 8),
                  Row(children: [
                    Expanded(
                      child: FilledButton.icon(
                        onPressed: () => _accountAction(
                            '/api/me/photographer/republish', 'POST', 'تمت إعادة نشر بروفايلك!'),
                        icon: const Icon(Icons.publish_outlined),
                        label: const Text('إعادة نشر بروفايلي'),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: () async {
                          if (published &&
                              !await _confirmDialog('إيقاف مؤقت',
                                  'توقف بروفايلك مؤقتًا؟ مش هيظهر للعملاء لحد ما تعيد نشره.',
                                  'إيقاف')) {
                            return;
                          }
                          try {
                            await widget.api.request('/api/me/photographer/visibility',
                                method: 'PUT', body: {'is_published': !published});
                            await _load();
                            await widget.onRefreshCatalog();
                          } catch (e) {
                            if (mounted) {
                              ScaffoldMessenger.of(context)
                                  .showSnackBar(SnackBar(content: Text(e.toString())));
                            }
                          }
                        },
                        icon: Icon(published ? Icons.visibility_off_outlined : Icons.visibility_outlined),
                        label: Text(published ? 'إيقاف مؤقت (إخفاء)' : 'إظهار البروفايل'),
                      ),
                    ),
                  ]),
                  const SizedBox(height: 10),
                  if (myPackages.isEmpty)
                    const Text('لسه ما ضفتش باقات.')
                  else
                    ...myPackages.map((raw) {
                      final pk = Map<String, dynamic>.from(raw as Map);
                      final active = pk['is_active'] != false;
                      return Card(
                        child: ListTile(
                          title: Text(pk['name'].toString(),
                              style: const TextStyle(fontWeight: FontWeight.w700)),
                          subtitle: Text(
                              '${widget.formatPrice((pk['price_egp'] as num?)?.toInt() ?? 0)} · ${pk['duration']}${active ? '' : ' · مخفية عن العملاء'}'),
                          trailing: PopupMenuButton<String>(
                            tooltip: 'إدارة الباقة',
                            onSelected: (action) async {
                              if (action == 'edit') {
                                _addPackageDialog(pk);
                              } else if (action == 'duplicate') {
                                _accountAction('/api/me/packages/${pk['id']}/duplicate',
                                    'POST', 'اتعملت نسخة من الباقة');
                              } else if (action == 'toggle') {
                                try {
                                  await widget.api.request(
                                      '/api/me/packages/${pk['id']}/visibility',
                                      method: 'PUT',
                                      body: {'is_published': !active});
                                  await _load();
                                  await widget.onRefreshCatalog();
                                } catch (e) {
                                  if (mounted) {
                                    ScaffoldMessenger.of(context)
                                        .showSnackBar(SnackBar(content: Text(e.toString())));
                                  }
                                }
                              } else if (action == 'delete') {
                                if (await _confirmDialog(
                                    'حذف الباقة', 'تحذف الباقة دي نهائيًا؟', 'حذف')) {
                                  _accountAction('/api/me/packages/${pk['id']}',
                                      'DELETE', 'تم حذف الباقة');
                                }
                              }
                            },
                            itemBuilder: (_) => [
                              const PopupMenuItem(value: 'edit', child: Text('تعديل')),
                              const PopupMenuItem(value: 'duplicate', child: Text('تكرار')),
                              PopupMenuItem(
                                  value: 'toggle', child: Text(active ? 'إخفاء' : 'إظهار')),
                              const PopupMenuItem(value: 'delete', child: Text('حذف الباقة')),
                            ],
                          ),
                        ),
                      );
                    }),
                ],
              );
            }),
            const SizedBox(height: 14),
            Text('مواعيد التوفر', key: _myAvailabilityKey,
                style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800)),
            Builder(builder: (context) {
              final me = Map<String, dynamic>.from((_dash?['photographer'] as Map?) ?? {});
              final avails = (me['availability'] as List<dynamic>?) ?? [];
              final statusByDate = <String, String>{
                for (final raw in avails)
                  (raw as Map)['date'].toString(): raw['status'].toString()
              };
              final freeDays = avails.where((a) => (a as Map)['status'] == 'available').toList();
              final busyDays = avails.where((a) => (a as Map)['status'] != 'available').toList();
              final daysInMonth = DateTime(_availMonth.year, _availMonth.month + 1, 0).day;
              final firstWeekday = DateTime(_availMonth.year, _availMonth.month, 1).weekday % 7;
              String iso(int d) =>
                  '${_availMonth.year}-${_availMonth.month.toString().padLeft(2, '0')}-${d.toString().padLeft(2, '0')}';
              return Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('حدد أيام كتير من التقويم وبعدين دوس متاح أو غير متاح، وكرر على قد ما تحب.'),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      IconButton(
                        icon: const Icon(Icons.chevron_left),
                        onPressed: () => setState(() =>
                            _availMonth = DateTime(_availMonth.year, _availMonth.month - 1)),
                      ),
                      Text('${_availMonth.year} / ${_availMonth.month}',
                          style: const TextStyle(fontWeight: FontWeight.w800)),
                      IconButton(
                        icon: const Icon(Icons.chevron_right),
                        onPressed: () => setState(() =>
                            _availMonth = DateTime(_availMonth.year, _availMonth.month + 1)),
                      ),
                    ],
                  ),
                  GridView.count(
                    crossAxisCount: 7,
                    shrinkWrap: true,
                    physics: const NeverScrollableScrollPhysics(),
                    mainAxisSpacing: 6,
                    crossAxisSpacing: 6,
                    children: [
                      for (int i = 0; i < firstWeekday; i++) const SizedBox(),
                      for (int d = 1; d <= daysInMonth; d++)
                        Builder(builder: (_) {
                          final date = iso(d);
                          final st = statusByDate[date];
                          final sel = _availSelected.contains(date);
                          return OutlinedButton(
                            style: OutlinedButton.styleFrom(
                              padding: EdgeInsets.zero,
                              backgroundColor: sel
                                  ? const Color(0xFFE8B34B)
                                  : st == 'available'
                                      ? Colors.green.withOpacity(0.25)
                                      : st != null
                                          ? Colors.red.withOpacity(0.25)
                                          : null,
                              foregroundColor: sel ? const Color(0xFF181816) : null,
                            ),
                            onPressed: () => setState(() {
                              if (sel) {
                                _availSelected.remove(date);
                              } else {
                                _availSelected.add(date);
                              }
                            }),
                            child: Text('$d'),
                          );
                        }),
                    ],
                  ),
                  const SizedBox(height: 10),
                  Wrap(spacing: 8, runSpacing: 8, crossAxisAlignment: WrapCrossAlignment.center, children: [
                    Text('${_availSelected.length} يوم محدد',
                        style: const TextStyle(fontWeight: FontWeight.w800)),
                    FilledButton(
                      onPressed: () => _applyAvailability('available'),
                      child: const Text('✅ متاح'),
                    ),
                    FilledButton(
                      style: FilledButton.styleFrom(backgroundColor: Colors.red),
                      onPressed: () => _applyAvailability('busy'),
                      child: const Text('⛔ غير متاح'),
                    ),
                  ]),
                  const SizedBox(height: 14),
                  const Text('الأيام الفاضية (متاح)',
                      style: TextStyle(fontSize: 15, fontWeight: FontWeight.w800)),
                  const SizedBox(height: 6),
                  if (freeDays.isEmpty)
                    const Text('لسه ما حددتش أيام فاضية')
                  else
                    Wrap(spacing: 8, runSpacing: 8, children: [
                      for (final raw in freeDays)
                        Chip(label: Text('${(raw as Map)['date']} · متاح')),
                    ]),
                  const SizedBox(height: 14),
                  const Text('الأيام المش فاضية (غير متاح)',
                      style: TextStyle(fontSize: 15, fontWeight: FontWeight.w800)),
                  const SizedBox(height: 6),
                  if (busyDays.isEmpty)
                    const Text('لسه ما حددتش أيام مش فاضية')
                  else
                    Wrap(spacing: 8, runSpacing: 8, children: [
                      for (final raw in busyDays)
                        Chip(label: Text(
                            "${(raw as Map)['date']} · ${raw['status'] == 'booked' ? 'محجوز' : 'مشغول'}")),
                    ]),
                ],
              );
            }),
            if (_featured?['enabled'] == true) ...[
              const SizedBox(height: 8),
              Card(
                child: ListTile(
                  leading: const Icon(Icons.star, color: Colors.amber),
                  title: const Text('المصور المميز'),
                  subtitle: Text(_featured?['is_featured'] == true
                      ? 'مميز حاليًا حتى ${(_featured?['featured_until'] ?? '').toString().substring(0, 10)}'
                      : 'اظهر في أول نتائج البحث مع شارة مصور مميز'),
                  trailing: FilledButton(
                    onPressed: _featuredOrderDialog,
                    child: const Text('طلب التمييز'),
                  ),
                ),
              ),
              for (final raw in ((_featured?['orders'] as List<dynamic>?) ?? []))
                Builder(builder: (_) {
                  final o = Map<String, dynamic>.from(raw as Map);
                  const labels = {
                    'approved': 'معتمد',
                    'rejected': 'مرفوض',
                    'pending': 'قيد المراجعة'
                  };
                  return Card(
                    child: ListTile(
                      title: Text('${o['days']} يوم · ${widget.formatPrice((o['price_egp'] as num).toInt())}'),
                      subtitle: Text(labels[o['status']] ?? '${o['status']}'),
                    ),
                  );
                }),
            ],
          ],
          const SizedBox(height: 14),
          if (_isStaff) ...[
            GridView.count(
              crossAxisCount: 2,
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              mainAxisSpacing: 14,
              crossAxisSpacing: 14,
              childAspectRatio: 1.8,
              children: [
                if (_can('accounts')) statCard('accounts', stats['users_count'], 'إجمالي الحسابات', badge: (stats['new_accounts'] as num?)?.toInt() ?? 0),
                statCard('photographers', stats['photographers_count'], 'المصورون المسجلون'),
                statCard('clients', ((_visitors?['registered'] as Map?)?['total']) ?? 0, 'العملاء المسجلون (${((_visitors?['registered'] as Map?)?['today']) ?? 0} النهاردة)'),
                statCard('bookings', stats['bookings_count'], 'كل الحجوزات (${stats['pending_bookings'] ?? 0} جديد)'),
                statCard('reviews', stats['reviews_count'], 'إجمالي التقييمات'),
                statCard('visitors', _visitors?['now'] ?? 0, 'الزوار الآن'),
                if (_can('support')) statCard('support', _support?['unread_total'] ?? stats['support_unread'] ?? 0, 'شات الدعم'),
                if (_can('team'))
                  statCard('team', ((_team?['members'] as List<dynamic>?) ?? []).length + ((_team?['invites'] as List<dynamic>?) ?? []).length, 'فريق الإدارة'),
                if (_can('featured'))
                  statCard('featured', stats['featured_pending'] ?? 0,
                      stats['featured_enabled'] == true ? 'المصور المميز' : 'المصور المميز (مقفولة)'),
              ],
            ),
            const SizedBox(height: 14),
          ],
          if (_isStaff && _adminSection == 'clients') ...[
            // Registered clients have their own section (separate from
            // visitors now): tapping the card shows client profiles.
            Builder(builder: (context) {
              final clients = ((_accounts?['accounts'] as List<dynamic>?) ?? [])
                  .map((raw) => Map<String, dynamic>.from(raw as Map))
                  .where((a) => a['account_role'] == 'client' && a['archived'] != true)
                  .toList();
              return Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text('بروفايلات العملاء المسجلين (${clients.length})',
                      style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
                  const SizedBox(height: 8),
                  if (clients.isEmpty)
                    const Card(child: Padding(padding: EdgeInsets.all(16), child: Text('لا يوجد عملاء مسجلون بعد')))
                  else
                    for (final a in clients)
                      Card(
                        child: ListTile(
                          leading: CircleAvatar(
                            child: Text(a['name'].toString().trim().isEmpty
                                ? '؟'
                                : a['name'].toString().trim().characters.first),
                          ),
                          title: Text('${a['name']}'),
                          subtitle: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              if (a['email'] != null) Text('${a['email']}'),
                              if (a['phone'] != null && a['phone'].toString().isNotEmpty)
                                Text('الموبايل: ${a['phone']}'),
                              Text('تاريخ التسجيل: ${a['created_at'] ?? ''}'),
                              Text(a['email_verified'] == true ? '✅ إيميل مؤكد' : '✉️ إيميل غير مؤكد'),
                              Text(presenceLabel(a),
                                  style: TextStyle(
                                      fontWeight: FontWeight.w700,
                                      color: a['online'] == true ? const Color(0xFF1E9E57) : null)),
                              if (a['email'] != null)
                                Wrap(spacing: 6, children: [
                                  TextButton.icon(
                                    onPressed: () {
                                      Clipboard.setData(ClipboardData(text: '${a['email']}'));
                                      ScaffoldMessenger.of(context).showSnackBar(
                                        SnackBar(content: Text('تم نسخ الإيميل: ${a['email']}')),
                                      );
                                    },
                                    icon: const Icon(Icons.copy, size: 16),
                                    label: const Text('نسخ الإيميل'),
                                  ),
                                ]),
                            ],
                          ),
                          isThreeLine: true,
                        ),
                      ),
                ],
              );
            }),
            const SizedBox(height: 14),
          ],
          if (_isStaff && _adminSection == 'visitors') ...[
            const Text('إحصائيات الزوار', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
            const SizedBox(height: 8),
            Card(
              child: ListTile(
                title: Text('الزوار الآن: ${_visitors?['now'] ?? 0}'),
                subtitle: const Text('نشطون الآن لحظيًا'),
              ),
            ),
            for (final period in const [
              ['today', 'اليوم'],
              ['week', 'الأسبوع (آخر 7 أيام)'],
              ['month', 'الشهر (آخر 30 يوم)'],
              ['year', 'السنة (آخر 365 يوم)'],
            ])
              Card(
                child: ListTile(
                  title: Text('${period[1]}: ${((_visitors?[period[0]] as Map?)?['unique_visitors']) ?? 0} زائر فريد'),
                  subtitle: Text('عدد الزيارات: ${((_visitors?[period[0]] as Map?)?['visits']) ?? 0}'),
                ),
              ),
            const Padding(
              padding: EdgeInsets.symmetric(vertical: 6),
              child: Text('الأرقام من أول تفعيل الإحصائيات، وتتحسب بمعرف عشوائي على الجهاز من غير تخزين IP أو بيانات شخصية.'),
            ),
            const SizedBox(height: 14),
          ],
          if (_isStaff && _adminSection == 'support') ...[
            Text('شات الدعم${(_support?['unread_total'] ?? 0) != 0 ? ' (${_support?['unread_total']} غير مقروءة)' : ''}',
                style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
            const SizedBox(height: 8),
            if (((_support?['conversations'] as List<dynamic>?) ?? []).isEmpty)
              const Card(child: Padding(padding: EdgeInsets.all(16), child: Text('لا توجد محادثات دعم بعد')))
            else
              ...((_support?['conversations'] as List<dynamic>?) ?? []).map((raw) {
                final c = Map<String, dynamic>.from(raw as Map);
                final unread = (c['unread_admin'] as num?)?.toInt() ?? 0;
                return Card(
                  child: ListTile(
                    title: Text('${c['display_name'] ?? 'زائر'}'),
                    subtitle: Text('${c['is_guest'] == true ? 'زائر' : 'حساب مسجل'} · ${c['status'] == 'closed' ? 'مغلقة' : 'مفتوحة'}${[c['contact_phone'], c['contact_email']].map((v) => (v ?? '').toString()).where((v) => v.isNotEmpty).isEmpty ? '' : '\n${[c['contact_phone'], c['contact_email']].map((v) => (v ?? '').toString()).where((v) => v.isNotEmpty).join(' · ')}'}\n${c['last_body'] ?? ''}'),
                    isThreeLine: true,
                    trailing: unread > 0
                        ? CircleAvatar(radius: 12, backgroundColor: Colors.red, child: Text('$unread', style: const TextStyle(color: Colors.white, fontSize: 12)))
                        : null,
                    onTap: () async {
                      await Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (_) => AdminSupportThreadScreen(
                            api: widget.api,
                            conversationId: (c['id'] as num).toInt(),
                            title: '${c['display_name'] ?? 'زائر'}',
                          ),
                        ),
                      );
                      await _load();
                    },
                  ),
                );
              }),
            const SizedBox(height: 14),
          ],
          if (_isStaff && _adminSection == 'featured' && _can('featured')) ...[
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Text('المصور المميز (المدفوع)',
                    style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
                FilledButton.icon(
                  onPressed: _featuredConfigDialog,
                  icon: const Icon(Icons.settings_outlined),
                  label: const Text('الإعدادات'),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Card(
              child: ListTile(
                title: Text(
                    ((_adminFeatured?['config'] as Map?)?['enabled'] == true)
                        ? 'مفعّلة'
                        : 'غير مفعّلة — مش ظاهرة للزوار'),
                subtitle: const Text(
                    'التفعيل محتاج KADR_FEATURED_PHOTOGRAPHERS=1 على السيرفر وتشغيل الإعداد وتسعير خطة.'),
              ),
            ),
            if (((_adminFeatured?['orders'] as List<dynamic>?) ?? []).isEmpty)
              const Card(
                  child: Padding(
                      padding: EdgeInsets.all(16),
                      child: Text('لا توجد طلبات تمييز بعد')))
            else
              ...((_adminFeatured?['orders'] as List<dynamic>?) ?? []).map((raw) {
                final o = Map<String, dynamic>.from(raw as Map);
                const labels = {
                  'approved': 'معتمد',
                  'rejected': 'مرفوض',
                  'pending': 'قيد المراجعة — أكّد الدفع الأول'
                };
                return Card(
                  child: ListTile(
                    title: Text('${o['photographer_name']}'),
                    subtitle: Text(
                        '${o['days']} يوم · ${widget.formatPrice((o['price_egp'] as num).toInt())} · ${labels[o['status']] ?? o['status']}${(o['payment_note'] ?? '').toString().isEmpty ? '' : '\n${o['payment_note']}'}'),
                    isThreeLine: true,
                    trailing: o['status'] == 'pending'
                        ? PopupMenuButton<String>(
                            onSelected: (value) async {
                              if (value == 'approve' &&
                                  !await _confirmDialog('اعتماد التمييز',
                                      'أكّدت استلام الدفع؟ الاعتماد هيبدأ التمييز فورًا.',
                                      'اعتماد')) {
                                return;
                              }
                              try {
                                await widget.api.request(
                                    '/api/admin/featured/orders/${o['id']}/$value',
                                    method: 'POST');
                                await _load();
                                await widget.onRefreshCatalog();
                              } catch (e) {
                                if (mounted) {
                                  ScaffoldMessenger.of(context).showSnackBar(
                                      SnackBar(content: Text(e.toString())));
                                }
                              }
                            },
                            itemBuilder: (_) => const [
                              PopupMenuItem(
                                  value: 'approve',
                                  child: Text('اعتماد بعد تأكيد الدفع')),
                              PopupMenuItem(value: 'reject', child: Text('رفض')),
                            ],
                          )
                        : null,
                  ),
                );
              }),
            for (final raw in ((_adminFeatured?['active'] as List<dynamic>?) ?? []))
              Builder(builder: (_) {
                final a = Map<String, dynamic>.from(raw as Map);
                return Card(
                  child: ListTile(
                    leading: const Icon(Icons.star, color: Colors.amber),
                    title: Text('${a['name']}'),
                    subtitle: Text(
                        'مميز حتى ${(a['featured_until'] ?? '').toString().substring(0, 10)}'),
                    trailing: TextButton(
                      onPressed: () async {
                        await widget.api.request(
                            '/api/admin/featured/revoke/${a['id']}',
                            method: 'POST');
                        await _load();
                        await widget.onRefreshCatalog();
                      },
                      child: const Text('إلغاء التمييز'),
                    ),
                  ),
                );
              }),
            const SizedBox(height: 14),
          ],
          if (_isStaff && _adminSection == 'photographers') ...[
            const Text('المصورون', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
            const SizedBox(height: 8),
            if (adminPhotographers.isEmpty)
              const Card(child: Padding(padding: EdgeInsets.all(16), child: Text('لا يوجد مصورون حتى الآن.')))
            else
              ...adminPhotographers.map((raw) {
                final p = Map<String, dynamic>.from(raw as Map);
                final email = (p['email'] ?? '').toString();
                void openProfile() {
                  Navigator.of(context).push(MaterialPageRoute<void>(
                    builder: (_) => ProfileScreen(
                      api: widget.api,
                      summary: p,
                      formatPrice: widget.formatPrice,
                      currentUser: widget.user,
                      onDataChanged: _load,
                    ),
                  ));
                }

                return Card(
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(14, 10, 14, 12),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text('${p['name']}',
                            style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
                        const SizedBox(height: 2),
                        Text('${p['specialty_label'] ?? p['specialty'] ?? ''} · ${p['city'] ?? ''}${p['verified'] == true ? ' · موثّق' : ''}'),
                        if (email.isNotEmpty) ...[
                          const SizedBox(height: 2),
                          Directionality(
                            textDirection: TextDirection.ltr,
                            child: Align(
                              alignment: Alignment.centerRight,
                              child: Text(email),
                            ),
                          ),
                        ],
                        const SizedBox(height: 8),
                        Wrap(
                          spacing: 8,
                          runSpacing: 8,
                          children: [
                            if (email.isNotEmpty)
                              OutlinedButton.icon(
                                onPressed: () {
                                  Clipboard.setData(ClipboardData(text: email));
                                  ScaffoldMessenger.of(context).showSnackBar(
                                    SnackBar(content: Text('تم نسخ الإيميل: $email')),
                                  );
                                },
                                icon: const Icon(Icons.copy, size: 16),
                                label: const Text('نسخ الإيميل'),
                              ),
                            FilledButton.icon(
                              onPressed: openProfile,
                              icon: const Icon(Icons.person_outline, size: 16),
                              label: const Text('دخول البروفايل'),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                );
              }),
            const SizedBox(height: 14),
          ],
          if (_isStaff && _adminSection == 'reviews') ...[
            const Text('مراقبة التقييمات', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
            const SizedBox(height: 8),
            if (adminReviews.isEmpty)
              const Card(child: Padding(padding: EdgeInsets.all(16), child: Text('لا توجد تقييمات حتى الآن.')))
            else
              ...adminReviews.map((raw) {
                final r = Map<String, dynamic>.from(raw as Map);
                return Card(
                  child: ListTile(
                    title: Text('${r['author']} — ${r['rating']}★'),
                    subtitle: Text('${r['photographer_name'] ?? ''} · ${r['comment'] ?? ''}'),
                  ),
                );
              }),
            const SizedBox(height: 14),
          ],
          if (_can('accounts') && (!_isStaff || _adminSection == 'accounts')) ...[
            const SizedBox(height: 8),
            const Text('الحسابات', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
            const SizedBox(height: 8),
            // Accounts drawer: الكل / حسابات المصورين / حسابات الزوار
            // (visitors = client accounts; management shows under الكل).
            Builder(builder: (context) {
              final all = ((_accounts?['accounts'] as List<dynamic>?) ?? [])
                  .map((raw) => Map<String, dynamic>.from(raw as Map))
                  .toList();
              int countRole(String role) => all.where((a) => a['account_role'] == role).length;
              return SegmentedButton<String>(
                segments: [
                  ButtonSegment(value: 'all', label: Text('الكل (${all.length})')),
                  ButtonSegment(value: 'photographers', label: Text('حسابات المصورين (${countRole('photographer')})')),
                  ButtonSegment(value: 'visitors', label: Text('حسابات الزوار (${countRole('client')})')),
                ],
                selected: {_accountSection},
                onSelectionChanged: (values) => setState(() => _accountSection = values.first),
              );
            }),
            const SizedBox(height: 8),
            TextField(
              decoration: const InputDecoration(labelText: 'ابحث بالاسم أو الإيميل', prefixIcon: Icon(Icons.search)),
              onChanged: (v) => setState(() => _accountQuery = v.trim().toLowerCase()),
            ),
            const SizedBox(height: 8),
            ...((_accounts?['accounts'] as List<dynamic>?) ?? []).where((raw) {
              final a = Map<String, dynamic>.from(raw as Map);
              final sectionRole = {'photographers': 'photographer', 'visitors': 'client'}[_accountSection];
              if (sectionRole != null && a['account_role'] != sectionRole) return false;
              if (_accountQuery.isEmpty) return true;
              return a['name'].toString().toLowerCase().contains(_accountQuery) ||
                  (a['email']?.toString().toLowerCase().contains(_accountQuery) ?? false);
            }).map((raw) {
              final a = Map<String, dynamic>.from(raw as Map);
              const roleLabels = {'client': 'عميل / زائر', 'photographer': 'مصور', 'admin': 'مدير المنصة'};
              const adminLabels = {'owner': 'المالك', 'admin': 'أدمن', 'moderator': 'مشرف', 'editor': 'محرر'};
              final parts = <String>[
                roleLabels[a['account_role']] ?? '${a['account_role']}',
                if (a['admin_role'] != null) adminLabels[a['admin_role']] ?? '${a['admin_role']}',
                if (a['email'] != null) '${a['email']}',
                if (a['phone'] != null && a['phone'].toString().isNotEmpty) 'الموبايل: ${a['phone']}',
                'تاريخ التسجيل: ${a['created_at'] ?? ''}',
              ];
              final deleted = a['archived'] == true;
              final canDelete = _can('delete_account') &&
                  a['admin_role'] != 'owner' &&
                  a['id'] != widget.user['id'];
              return Card(
                child: ListTile(
                  title: Row(
                    children: [
                      Expanded(
                        child: Row(children: [
                          Flexible(child: Text('${a['name']}')),
                          if (a['cooperative'] == true) ...[
                            const SizedBox(width: 6),
                            CooperativeBadge(
                              label: (a['cooperative_label'] ?? 'متعاون').toString(),
                              color: (a['cooperative_color'] ?? 'yellow').toString(),
                            ),
                          ],
                        ]),
                      ),
                      if (deleted)
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                          decoration: BoxDecoration(
                            color: const Color(0xFFC0392B),
                            borderRadius: BorderRadius.circular(999),
                          ),
                          child: const Text('محذوف',
                              style: TextStyle(color: Colors.white, fontSize: 12, fontWeight: FontWeight.w700)),
                        ),
                    ],
                  ),
                  subtitle: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(parts.join(' · ')),
                      Text(
                          a['email_verified'] == true
                              ? '✅ إيميل مؤكد'
                              : '✉️ إيميل غير مؤكد',
                          style: TextStyle(
                              fontWeight: FontWeight.w700,
                              color: a['email_verified'] == true
                                  ? const Color(0xFF1E9E57)
                                  : null)),
                      Text(presenceLabel(a),
                          style: TextStyle(
                              fontWeight: FontWeight.w700,
                              color: a['online'] == true
                                  ? const Color(0xFF1E9E57)
                                  : null)),
                      Wrap(
                        spacing: 6,
                        children: [
                          if (_can('support') && !deleted)
                            TextButton(
                              onPressed: () => _sendWelcome(a),
                              child: const Text('رسالة ترحيب'),
                            ),
                        ],
                      ),
                      if (canDelete)
                        Wrap(
                          spacing: 6,
                          children: [
                            if (!deleted)
                              TextButton(
                                onPressed: () async {
                                  if (await _confirmDialog(
                                      'حذف الحساب',
                                      'حذف حساب «${a['name']}»؟ هيتشال من قائمة المصورين والموقع العام والبحث والحجز ومش هيقدر يسجل دخول ولا يسجل تاني بنفس الإيميل أو الموبايل، ويفضل ظاهر هنا بعلامة حمراء «محذوف» وتقدر تسترجعه.',
                                      'حذف الحساب')) {
                                    await _accountAction('/api/admin/accounts/${a['id']}', 'DELETE',
                                        'تم حذف الحساب، ولسه موجود في المستخدمين بعلامة محذوف');
                                  }
                                },
                                child: const Text('حذف الحساب'),
                              )
                            else ...[
                              TextButton(
                                onPressed: () => _accountAction(
                                    '/api/admin/archive/accounts/${a['id']}/restore', 'POST', 'تم استرجاع الحساب'),
                                child: const Text('استرجاع'),
                              ),
                              TextButton(
                                onPressed: () async {
                                  if (await _confirmDialog(
                                      'حذف نهائي',
                                      'حذف نهائي لحساب «${a['name']}»؟ ده حذف كامل لا يمكن التراجع عنه، والحجوزات التاريخية هتفضل محفوظة بشكل مجهول.',
                                      'حذف نهائي')) {
                                    await _accountAction('/api/admin/archive/accounts/${a['id']}', 'DELETE',
                                        'تم حذف الحساب نهائيًا');
                                  }
                                },
                                child: const Text('حذف نهائي'),
                              ),
                            ],
                          ],
                        ),
                    ],
                  ),
                ),
              );
            }),
            const SizedBox(height: 14),
          ],
          if (_can('team') && (!_isStaff || _adminSection == 'team')) ...[
            const SizedBox(height: 8),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Text('فريق الإدارة', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
                FilledButton.icon(
                  onPressed: _addMemberDialog,
                  icon: const Icon(Icons.person_add_alt),
                  label: const Text('إضافة عضو'),
                ),
              ],
            ),
            const SizedBox(height: 8),
            ...[...((_team?['members'] as List<dynamic>?) ?? []), ...((_team?['invites'] as List<dynamic>?) ?? [])].map((raw) {
              final m = Map<String, dynamic>.from(raw as Map);
              const labels = {'owner': 'المالك', 'admin': 'أدمن', 'moderator': 'مشرف', 'editor': 'محرر'};
              final isOwner = m['is_owner'] == true;
              return Card(
                child: ListTile(
                  title: Text('${m['name']?.toString().isNotEmpty == true ? m['name'] : m['email']}'),
                  subtitle: Text('${m['email']} · ${labels[m['admin_role']] ?? m['admin_role']}${m['pending'] == true ? ' · دعوة معلقة' : ''}'),
                  trailing: isOwner
                      ? const Icon(Icons.lock)
                      : PopupMenuButton<String>(
                          onSelected: (value) async {
                            try {
                              if (value == 'remove') {
                                await widget.api.request('/api/admin/members/${Uri.encodeComponent(m['email'].toString())}', method: 'DELETE');
                              } else {
                                await widget.api.request('/api/admin/members/${Uri.encodeComponent(m['email'].toString())}',
                                    method: 'PUT', body: {'email': m['email'], 'admin_role': value});
                              }
                              await _load();
                            } catch (e) {
                              if (mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
                            }
                          },
                          itemBuilder: (_) => const [
                            PopupMenuItem(value: 'admin', child: Text('جعله أدمن')),
                            PopupMenuItem(value: 'moderator', child: Text('جعله مشرف')),
                            PopupMenuItem(value: 'editor', child: Text('جعله محرر')),
                            PopupMenuItem(value: 'remove', child: Text('إزالة من الإدارة')),
                          ],
                        ),
                ),
              );
            }),
            const SizedBox(height: 14),
          ],
          if (!_isStaff || _adminSection == 'bookings') ...[
          Text('الحجوزات', key: _myBookingsKey, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
          const SizedBox(height: 8),
          if (bookings.isEmpty)
            const Card(child: Padding(padding: EdgeInsets.all(16), child: Text('لا توجد حجوزات حتى الآن.')))
          else
            ...bookings.map((raw) {
              final b = Map<String, dynamic>.from(raw as Map);
              return Card(
                child: ListTile(
                  title: Text('${b['client_name'] ?? b['photographer_name']} — ${b['package_name']}${((b['client_account_deleted'] ?? 0) != 0 || (b['photographer_account_deleted'] ?? 0) != 0) ? ((b['client_account_deleted'] == 2 || b['photographer_account_deleted'] == 2) ? ' · حساب محذوف نهائي' : ' · حساب محذوف مؤقت') : ''}'),
                  subtitle: Text('${b['booking_date']} · ${widget.formatPrice((b['price_egp'] as num).toInt())} · ${b['status']}'),
                  trailing: isPhotog && b['status'] == 'pending'
                      ? TextButton(
                          onPressed: () async {
                            await widget.api.request('/api/bookings/${b['id']}/status', method: 'PUT', body: {'status': 'confirmed'});
                            await _load();
                          },
                          child: const Text('تأكيد'),
                        )
                      : null,
                ),
              );
            }),
          ],
        ],
      ),
    );
  }
}


