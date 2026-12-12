
import 'package:flutter_test/flutter_test.dart';

import '../lib/main.dart';

void main() {
  testWidgets('Vérification de la page d’accueil', (tester) async {
    await tester.pumpWidget(const OrientationApp());

    expect(find.text('Orientation AI'), findsOneWidget);
    expect(find.text('Mon orientation'), findsOneWidget);
    expect(find.text('Construis ton avenir.'), findsOneWidget);
  });
}
