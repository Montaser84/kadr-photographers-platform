import 'package:flutter_test/flutter_test.dart';
import 'package:kadr_app/main.dart';

void main() {
  testWidgets('KadrApp builds Arabic RTL shell', (WidgetTester tester) async {
    await tester.pumpWidget(const KadrApp());
    expect(find.text('كادر'), findsWidgets);
  });
}
