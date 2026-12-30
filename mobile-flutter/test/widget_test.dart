import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:kadr_app/main.dart';

Widget settingsView({required bool isAdmin}) {
  return MaterialApp(
    home: Scaffold(
      body: SettingsAndLinkView(
        api: ApiClient(),
        isAdmin: isAdmin,
        brandName: 'كادر',
        currencyCode: 'EGP',
        themeId: 'bronze',
        darkMode: false,
        connected: true,
        onSettingsChanged: ({brand, currency, theme, dark}) {},
        onReconnect: () async {},
      ),
    ),
  );
}

void main() {
  testWidgets('KadrApp builds Arabic RTL shell', (WidgetTester tester) async {
    await tester.pumpWidget(const KadrApp());
    expect(find.text('كادر'), findsWidgets);
  });

  testWidgets('non-admin does not see server link or platform name',
      (WidgetTester tester) async {
    await tester.pumpWidget(settingsView(isAdmin: false));
    expect(find.text('ربط التطبيق بالموقع (السيرفر الحي)'), findsNothing);
    expect(find.text('اسم المنصة'), findsNothing);
    expect(find.text('تخصيص الألوان والعملة'), findsOneWidget);
    expect(find.text('الوضع الداكن'), findsOneWidget);
  });

  testWidgets('admin sees server link and platform name',
      (WidgetTester tester) async {
    await tester.pumpWidget(settingsView(isAdmin: true));
    expect(find.text('ربط التطبيق بالموقع (السيرفر الحي)'), findsOneWidget);
    expect(find.text('اسم المنصة'), findsOneWidget);
  });
}
