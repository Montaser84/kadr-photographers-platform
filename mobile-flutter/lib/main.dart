import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

void main() {
  runApp(const KadrApp());
}

/// إعدادات العملات المدعومة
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

const Map<String, CurrencyOption> kCurrencies = {
  'EGP': CurrencyOption(code: 'EGP', symbol: 'ج.م', label: 'جنيه مصري', rateFromEgp: 1.0),
  'SAR': CurrencyOption(code: 'SAR', symbol: 'ر.س', label: 'ريال سعودي', rateFromEgp: 0.076),
  'AED': CurrencyOption(code: 'AED', symbol: 'د.إ', label: 'درهم إماراتي', rateFromEgp: 0.074),
};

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

class ApiClient {
  String baseUrl;
  String? token;

  ApiClient({this.baseUrl = 'http://10.0.2.2:4173'});

  Future<Map<String, dynamic>> request(
    String path, {
    String method = 'GET',
    Map<String, dynamic>? body,
  }) async {
    final client = HttpClient();
    client.connectionTimeout = const Duration(seconds: 6);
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
        throw Exception(data['detail'] ?? 'حدث خطأ في الاتصال بالسيرفر');
      }
      return data;
    } finally {
      client.close();
    }
  }
}

class KadrApp extends StatefulWidget {
  const KadrApp({super.key});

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
            if (dark != null) darkMode = dark;
          });
        },
        onUserChanged: (user) => setState(() => currentUser = user),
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

class _HomeShellState extends State<HomeShell> {
  int _tab = 0;
  bool _loading = true;
  bool _offlineFallback = false;
  String _category = 'all';
  String _query = '';
  List<Map<String, dynamic>> _photographers = [];

  @override
  void initState() {
    super.initState();
    _loadData();
  }

  List<Map<String, dynamic>> _sampleFallback() => [
        {
          'id': 'youssef-mansoury',
          'name': 'يوسف المنصوري',
          'specialty': 'weddings',
          'specialty_label': 'أفراح ومناسبات',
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
      widget.onSettingsChanged(
        brand: settings['brand_name'] as String?,
        currency: settings['currency'] as String?,
        theme: settings['theme'] as String?,
      );
      final res = await widget.api.request('/api/photographers?category=$_category&q=${Uri.encodeComponent(_query)}');
      final list = (res['photographers'] as List<dynamic>)
          .map((e) => Map<String, dynamic>.from(e as Map))
          .toList();
      if (!mounted) return;
      setState(() {
        _photographers = list;
        _offlineFallback = false;
        _loading = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _photographers = _sampleFallback().where((p) {
          final matchCat = _category == 'all' || p['specialty'] == _category;
          final matchQ = _query.isEmpty || p['name'].toString().contains(_query);
          return matchCat && matchQ;
        }).toList();
        _offlineFallback = true;
        _loading = false;
      });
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
        ),
      ),
    );
  }

  Widget _buildExploreTab() {
    return Column(
      children: [
        if (_offlineFallback)
          Container(
            width: double.infinity,
            margin: const EdgeInsets.fromLTRB(16, 12, 16, 0),
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
            decoration: BoxDecoration(
              color: Theme.of(context).colorScheme.secondaryContainer,
              borderRadius: BorderRadius.circular(12),
            ),
            child: const Text(
              'وضع المعاينة المحلي: شغّل السيرفر وحدّث رابط API من الإعدادات للربط المباشر بقاعدة البيانات.',
              style: TextStyle(fontSize: 12),
            ),
          ),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 12, 16, 8),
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
                      return Card(
                        margin: const EdgeInsets.only(bottom: 12),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(18)),
                        child: InkWell(
                          borderRadius: BorderRadius.circular(18),
                          onTap: () => _openProfile(p),
                          child: Padding(
                            padding: const EdgeInsets.all(14),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Row(
                                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                  children: [
                                    Expanded(
                                      child: Text(
                                        p['name'].toString(),
                                        style: const TextStyle(fontSize: 17, fontWeight: FontWeight.w800),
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
                                  '${p['specialty_label']} · ${p['city']}',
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
                              ],
                            ),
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
    if (widget.currentUser == null) {
      return LoginPromptView(api: widget.api, onLoggedIn: widget.onUserChanged);
    }
    return DashboardScreen(
      api: widget.api,
      user: widget.currentUser!,
      formatPrice: widget.formatPrice,
      onLogout: () async {
        try {
          await widget.api.request('/api/auth/logout', method: 'POST');
        } catch (_) {}
        widget.api.token = null;
        widget.onUserChanged(null);
      },
    );
  }

  Widget _buildSettingsTab() {
    final brandCtrl = TextEditingController(text: widget.brandName);
    final urlCtrl = TextEditingController(text: widget.api.baseUrl);
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        const Text('تخصيص الاسم والألوان والعملة', style: TextStyle(fontSize: 18, fontWeight: FontWeight.w800)),
        const SizedBox(height: 14),
        TextField(
          controller: brandCtrl,
          decoration: const InputDecoration(labelText: 'اسم المنصة', border: OutlineInputBorder()),
          onSubmitted: (v) => widget.onSettingsChanged(brand: v.trim()),
        ),
        const SizedBox(height: 14),
        DropdownButtonFormField<String>(
          initialValue: widget.currencyCode,
          decoration: const InputDecoration(labelText: 'العملة', border: OutlineInputBorder()),
          items: kCurrencies.values
              .map((c) => DropdownMenuItem(value: c.code, child: Text('${c.label} (${c.symbol})')))
              .toList(),
          onChanged: (v) async {
            if (v == null) return;
            widget.onSettingsChanged(currency: v);
            try {
              await widget.api.request('/api/settings', method: 'PUT', body: {'currency': v});
            } catch (_) {}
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
              onTap: () => widget.onSettingsChanged(theme: entry.key),
              child: Container(
                width: 48,
                height: 48,
                decoration: BoxDecoration(
                  color: entry.value,
                  shape: BoxShape.circle,
                  border: selected ? Border.all(width: 3, color: Theme.of(context).colorScheme.onSurface) : null,
                ),
              ),
            );
          }).toList(),
        ),
        const SizedBox(height: 14),
        SwitchListTile(
          title: const Text('الوضع الداكن'),
          value: widget.darkMode,
          onChanged: (v) => widget.onSettingsChanged(dark: v),
        ),
        const Divider(height: 28),
        TextField(
          controller: urlCtrl,
          decoration: const InputDecoration(
            labelText: 'رابط السيرفر (FastAPI API URL)',
            helperText: 'للمحاكي Android: http://10.0.2.2:4173',
            border: OutlineInputBorder(),
          ),
        ),
        const SizedBox(height: 12),
        FilledButton(
          onPressed: () {
            widget.api.baseUrl = urlCtrl.text.trim();
            widget.onSettingsChanged(brand: brandCtrl.text.trim());
            _loadData();
            ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('تم حفظ الإعدادات وتحديث البيانات')));
          },
          child: const Text('حفظ وتحديث'),
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) {
    final pages = [_buildExploreTab(), _buildDashboardTab(), _buildSettingsTab()];
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.brandName, style: const TextStyle(fontWeight: FontWeight.w800)),
        actions: [
          Padding(
            padding: const EdgeInsets.only(left: 12),
            child: Chip(label: Text(kCurrencies[widget.currencyCode]?.symbol ?? 'ج.م')),
          ),
        ],
      ),
      body: pages[_tab],
      bottomNavigationBar: NavigationBar(
        selectedIndex: _tab,
        onDestinationSelected: (i) => setState(() => _tab = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.camera_alt_outlined), label: 'المصورون'),
          NavigationDestination(icon: Icon(Icons.dashboard_outlined), label: 'حسابي ولوحتي'),
          NavigationDestination(icon: Icon(Icons.palette_outlined), label: 'الهوية والعملة'),
        ],
      ),
    );
  }
}

class ProfileScreen extends StatefulWidget {
  final ApiClient api;
  final Map<String, dynamic> summary;
  final String Function(int) formatPrice;
  final Map<String, dynamic>? currentUser;

  const ProfileScreen({
    super.key,
    required this.api,
    required this.summary,
    required this.formatPrice,
    required this.currentUser,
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
      if (!mounted) return;
      setState(() {
        _data = Map<String, dynamic>.from(res['photographer'] as Map);
        _loading = false;
      });
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _bookPackage(Map<String, dynamic> pkg) async {
    final nameCtrl = TextEditingController(text: widget.currentUser?['name']?.toString() ?? '');
    final phoneCtrl = TextEditingController(text: widget.currentUser?['phone']?.toString() ?? '');
    final dateCtrl = TextEditingController(text: '2027-01-20');

    await showDialog<void>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: Text('حجز: ${pkg['name']}'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(controller: nameCtrl, decoration: const InputDecoration(labelText: 'الاسم')),
            TextField(controller: phoneCtrl, decoration: const InputDecoration(labelText: 'رقم الموبايل')),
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
                  'package_id': pkg['id'],
                  'package_name': pkg['name'],
                  'price_egp': pkg['price_egp'],
                  'client_name': nameCtrl.text.trim(),
                  'client_phone': phoneCtrl.text.trim(),
                  'booking_date': dateCtrl.text.trim(),
                });
                if (ctx.mounted) Navigator.pop(ctx);
                if (mounted) {
                  ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('تم إرسال طلب الحجز بنجاح!')));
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

  @override
  Widget build(BuildContext context) {
    final packages = (_data['packages'] as List<dynamic>? ?? []);
    final reviews = (_data['reviews'] as List<dynamic>? ?? []);
    final avails = (_data['availability'] as List<dynamic>? ?? []);

    return Scaffold(
      appBar: AppBar(title: Text(_data['name'].toString())),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                Text(_data['bio']?.toString() ?? '', style: const TextStyle(fontSize: 15)),
                const SizedBox(height: 12),
                Card(
                  child: ListTile(
                    leading: const Icon(Icons.phone),
                    title: Directionality(
                      textDirection: TextDirection.ltr,
                      child: Text(_data['phone_display'].toString(), style: const TextStyle(fontWeight: FontWeight.w800)),
                    ),
                    subtitle: Text('${_data['city']} · التقييم ${_data['rating']} ★ (${_data['review_count']})'),
                  ),
                ),
                const SizedBox(height: 16),
                const Text('قائمة الأسعار', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w800)),
                const SizedBox(height: 8),
                ...packages.map((raw) {
                  final pk = Map<String, dynamic>.from(raw as Map);
                  return Card(
                    child: ListTile(
                      title: Text(pk['name'].toString(), style: const TextStyle(fontWeight: FontWeight.w700)),
                      subtitle: Text('${widget.formatPrice((pk['price_egp'] as num).toInt())} · ${pk['duration']}'),
                      trailing: FilledButton(
                        onPressed: () => _bookPackage(pk),
                        child: const Text('احجز'),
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
                const Text('تقييمات العملاء', style: TextStyle(fontSize: 17, fontWeight: FontWeight.w800)),
                const SizedBox(height: 6),
                ...reviews.map((raw) {
                  final r = Map<String, dynamic>.from(raw as Map);
                  return Card(
                    child: ListTile(
                      title: Text('${r['author']} (${r['rating']} ★)'),
                      subtitle: Text(r['comment'].toString()),
                    ),
                  );
                }),
              ],
            ),
    );
  }
}

class LoginPromptView extends StatefulWidget {
  final ApiClient api;
  final void Function(Map<String, dynamic>) onLoggedIn;

  const LoginPromptView({super.key, required this.api, required this.onLoggedIn});

  @override
  State<LoginPromptView> createState() => _LoginPromptViewState();
}

class _LoginPromptViewState extends State<LoginPromptView> {
  final _email = TextEditingController(text: 'youssef@kadr.demo');
  final _pass = TextEditingController(text: '123456');
  bool _busy = false;

  Future<void> _login() async {
    setState(() => _busy = true);
    try {
      final res = await widget.api.request('/api/auth/login', method: 'POST', body: {
        'email': _email.text.trim(),
        'password': _pass.text,
      });
      widget.api.token = res['token'] as String?;
      widget.onLoggedIn(Map<String, dynamic>.from(res['user'] as Map));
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
    return Padding(
      padding: const EdgeInsets.all(20),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          const Text('تسجيل الدخول إلى لوحة المصور', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w800)),
          const SizedBox(height: 16),
          TextField(controller: _email, decoration: const InputDecoration(labelText: 'البريد الإلكتروني', border: OutlineInputBorder())),
          const SizedBox(height: 10),
          TextField(controller: _pass, obscureText: true, decoration: const InputDecoration(labelText: 'كلمة المرور', border: OutlineInputBorder())),
          const SizedBox(height: 14),
          SizedBox(
            width: double.infinity,
            child: FilledButton(
              onPressed: _busy ? null : _login,
              child: Text(_busy ? 'جاري الدخول...' : 'دخول'),
            ),
          ),
        ],
      ),
    );
  }
}

class DashboardScreen extends StatefulWidget {
  final ApiClient api;
  final Map<String, dynamic> user;
  final String Function(int) formatPrice;
  final VoidCallback onLogout;

  const DashboardScreen({
    super.key,
    required this.api,
    required this.user,
    required this.formatPrice,
    required this.onLogout,
  });

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  Map<String, dynamic>? _dash;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    if (widget.user['role'] != 'photographer') {
      setState(() => _loading = false);
      return;
    }
    try {
      final res = await widget.api.request('/api/me/photographer');
      if (mounted) {
        setState(() {
          _dash = res;
          _loading = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) return const Center(child: CircularProgressIndicator());
    final bookings = (_dash?['bookings'] as List<dynamic>? ?? []);
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text('أهلاً ${widget.user['name']}', style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800)),
            TextButton(onPressed: widget.onLogout, child: const Text('تسجيل خروج')),
          ],
        ),
        const SizedBox(height: 12),
        const Text('طلبات الحجز الواردة', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700)),
        const SizedBox(height: 8),
        if (bookings.isEmpty)
          const Card(child: Padding(padding: EdgeInsets.all(16), child: Text('لا توجد طلبات حجز حتى الآن.')))
        else
          ...bookings.map((raw) {
            final b = Map<String, dynamic>.from(raw as Map);
            return Card(
              child: ListTile(
                title: Text('${b['client_name']} — ${b['package_name']}'),
                subtitle: Text('${b['booking_date']} · ${widget.formatPrice((b['price_egp'] as num).toInt())} · ${b['status']}'),
              ),
            );
          }),
      ],
    );
  }
}
