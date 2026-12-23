import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:velvet_glow/app.dart';
import 'package:velvet_glow/models.dart';
import 'package:velvet_glow/services/progress.dart';
import 'package:velvet_glow/services/sound.dart';
import 'package:velvet_glow/text.dart';
import 'package:velvet_glow/widgets/stage.dart';

Future<void> press(WidgetTester tester, Finder f) async {
  await tester.ensureVisible(f);
  await tester.pump();
  await tester.tap(f);
  await tester.pump(const Duration(milliseconds: 300));
}

void main() {
  // The default test font is far wider than the real one.
  setUpAll(() async {
    final f = FontLoader('Jakarta');
    for (final w in const [500, 700, 800]) {
      f.addFont(rootBundle.load('assets/fonts/PlusJakartaSans-$w.ttf'));
    }
    await f.load();
  });

  Future<void> boot(WidgetTester tester, Size size, {double text = 1}) async {
    tester.view.physicalSize = size * 2;
    tester.view.devicePixelRatio = 2;
    tester.platformDispatcher.textScaleFactorTestValue = text;
    addTearDown(tester.view.reset);
    addTearDown(tester.platformDispatcher.clearAllTestValues);
    SharedPreferences.setMockInitialValues({});
    await tester.runAsync(() async {
      data = await GameData.load();
      progress = Progress(data, await SharedPreferences.getInstance());
    });
    sound = Sound(progress, silent: true);
    await tester.pumpWidget(const VelvetGlow());
    await tester.pump(const Duration(seconds: 1));
  }

  // Real image decoding needs real time; the stage also animates for ever, so pumpAndSettle cannot be used.
  Future<void> until(WidgetTester tester, bool Function() ok) async {
    for (var i = 0; i < 200 && !ok(); i++) {
      await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 15)));
      await tester.pump(const Duration(milliseconds: 50));
    }
    expect(ok(), isTrue);
  }

  for (final (name, size, text) in [('small phone, large text', const Size(320, 568), 1.5), ('phone', const Size(402, 874), 1.0), ('tablet', const Size(834, 1194), 1.0)]) {
    testWidgets('plays level 1 from intro to reveal on a $name', (tester) async {
      await boot(tester, size, text: text);
      await tester.tap(find.text('Play'));
      await tester.pump(const Duration(seconds: 1));
      await tester.pump(const Duration(seconds: 1));
      expect(find.text(levelText[0].$1), findsOneWidget);
      await press(tester, find.text('Start'));
      await tester.pump(const Duration(seconds: 1));

      for (var i = 0; i < 4; i++) {
        await until(tester, () => find.byType(TreatStage).evaluate().isNotEmpty);
        expect(progress.session!.step, i);
        await tester.tap(find.text('Finish'));
        await until(tester, () => progress.session!.step > i || progress.session!.phase == Phase.makeup);
      }
      await tester.pump(const Duration(seconds: 1));

      for (final (cat, item) in const [('Lips', 'Coral'), ('Blush', 'Rose'), ('Liner', 'Wing')]) {
        await press(tester, find.text(cat));
        await tester.scrollUntilVisible(find.bySemanticsLabel(item), 60, scrollable: find.byType(Scrollable).at(2));
        await press(tester, find.bySemanticsLabel(item));
      }
      expect(progress.session!.look.makeupCount, 3);
      await press(tester, find.text('Next: dress up'));
      await tester.pump(const Duration(seconds: 1));
      await press(tester, find.text('Reveal'));
      await tester.pump(const Duration(seconds: 1));
      await tester.pump(const Duration(seconds: 2));
      expect(find.text('After'), findsOneWidget);
      expect(progress.stars[1], 2);
      expect(progress.session, isNull);
      await press(tester, find.text('Next client'));
      await tester.pump(const Duration(seconds: 1));
      await tester.pump(const Duration(seconds: 1));
      expect(find.text(levelText[1].$1), findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets('rubbing by hand moves the step forward', (tester) async {
    await boot(tester, const Size(402, 874));
    progress.update(() => progress.session = Session(1, phase: Phase.treat));
    await tester.tap(find.text('Play').evaluate().isEmpty ? find.text('Continue client 1') : find.text('Play'));
    await tester.pump(const Duration(seconds: 1));
    await until(tester, () => find.byType(TreatStage).evaluate().isNotEmpty);
    final box = tester.getRect(find.byType(TreatStage));
    final g = await tester.startGesture(box.center);
    for (var y = box.top + 20; y < box.bottom - 5 && progress.session!.step == 0; y += 22) {
      await g.moveTo(Offset(box.right - 5, y));
      await tester.pump(const Duration(milliseconds: 16));
      await g.moveTo(Offset(box.left + 5, y + 11));
      await tester.pump(const Duration(milliseconds: 16));
    }
    await g.up();
    await until(tester, () => progress.session!.step == 1);
  });

  testWidgets('every other screen lays out without overflow', (tester) async {
    for (final (size, text) in [(const Size(320, 568), 1.5), (const Size(1024, 1366), 1.0)]) {
      await boot(tester, size, text: text);
      for (final page in ['Clients', 'Free play', 'Collection', 'Settings']) {
        await press(tester, find.bySemanticsLabel(page));
        await tester.pump(const Duration(seconds: 1));
        await tester.pump(const Duration(seconds: 1));
        expect(tester.takeException(), isNull, reason: page);
        expect(find.bySemanticsLabel('Back'), findsOneWidget, reason: '$page at $size');
        await tester.tap(find.bySemanticsLabel('Back'));
        await tester.pump(const Duration(seconds: 1));
        await tester.pump(const Duration(seconds: 1));
      }
      await tester.pumpWidget(const SizedBox());
    }
  });

  testWidgets('free play: a new look can start while a colour is half painted', (tester) async {
    await boot(tester, const Size(402, 874));
    await press(tester, find.bySemanticsLabel('Free play'));
    await tester.pump(const Duration(seconds: 1));
    await press(tester, find.bySemanticsLabel('Mira'));
    await press(tester, find.bySemanticsLabel('Coral'));
    expect(find.textContaining('Brush it on'), findsOneWidget);
    await press(tester, find.text('Start a new look'));
    expect(find.textContaining('Brush it on'), findsNothing);
    expect(tester.takeException(), isNull);
  });
}
