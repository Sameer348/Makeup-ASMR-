// ignore_for_file: invalid_use_of_visible_for_testing_member
// Renders real screens to PNG without a device: flutter test tool/shots/shots_test.dart
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:velvet_glow/app.dart';
import 'package:velvet_glow/models.dart';
import 'package:velvet_glow/screens/collection.dart';
import 'package:velvet_glow/screens/home.dart';
import 'package:velvet_glow/screens/level.dart';
import 'package:velvet_glow/screens/levels.dart';
import 'package:velvet_glow/screens/reveal.dart';
import 'package:velvet_glow/screens/settings.dart';
import 'package:velvet_glow/screens/studio.dart';
import 'package:velvet_glow/services/progress.dart';
import 'package:velvet_glow/services/sound.dart';
import 'package:velvet_glow/widgets/stage.dart';

final out = Platform.environment['SHOTS'] ?? 'build/shots';
final size = switch (Platform.environment['SIZE']) {
  'small' => const Size(320, 568),
  'tablet' => const Size(834, 1194),
  // Store sizes: 1080x2160, 1320x2868 and 2064x2752 pixels.
  'play' => const Size(360, 720),
  'iphone' => const Size(440, 956),
  'ipad' => const Size(1032, 1376),
  _ => const Size(402, 874),
};

final dpr = switch (Platform.environment['SIZE']) {
  'play' || 'iphone' => 3.0,
  _ => 2.0,
};

void main() {
  final look = Look(
    items: {
      'hair': 'braid',
      'outfit': 'wrap',
      'background': 'garden',
      'earrings': 'pearl',
      'necklace': 'pendant',
      'headwear': 'flowers',
      'lipstick': 'coral',
      'shadow': 'gold',
      'blush': 'rose',
      'liner': 'wing',
      'lashes': 'doll',
    },
  );
  Widget level(int id, Phase phase, int step, {Look? l}) {
    progress.session = Session(
      id,
      phase: phase,
      step: step,
      bonus: 1,
      look: l ?? Look(items: {'hair': data.levels[id - 1].hair, 'outfit': 'tee', 'background': 'salon'}),
    );
    return LevelScreen(level: data.levels[id - 1]);
  }

  final pages = <String, Widget Function()>{
    'home': () => const HomeScreen(),
    'levels': () => const LevelsScreen(),
    'collection': () => const CollectionScreen(),
    'settings': () => const SettingsScreen(),
    'free': () => const FreePlayScreen(),
    'intro1': () => level(1, Phase.intro, 0),
    'foam': () => level(1, Phase.treat, 0),
    'pimples': () => level(1, Phase.treat, 2),
    'unmask': () => level(2, Phase.treat, 3),
    'brows': () => level(3, Phase.treat, 2),
    'flakes': () => level(4, Phase.treat, 0),
    'wax': () => level(5, Phase.treat, 1),
    'jewels': () => level(10, Phase.treat, 2),
    'scale': () => level(6, Phase.treat, 1),
    'pumice': () => level(7, Phase.treat, 2),
    'trim': () => level(12, Phase.treat, 1),
    'makeup': () => level(1, Phase.makeup, 0, l: look.copy()),
    'dress': () => level(1, Phase.dress, 0, l: look.copy()),
    'reveal': () => Scaffold(
      body: RevealScreen(level: data.levels[0], look: look, stars: 3, coins: 120, bonus: 3),
    ),
  };

  setUpAll(() async {
    final f = FontLoader('Jakarta');
    for (final w in const [500, 700, 800]) {
      f.addFont(rootBundle.load('assets/fonts/PlusJakartaSans-$w.ttf'));
    }
    await f.load();
    final icons = FontLoader('MaterialIcons')..addFont(rootBundle.load('fonts/MaterialIcons-Regular.otf'));
    await icons.load();
  });

  final only = Platform.environment['ONLY']?.split(',');
  for (final MapEntry(:key, :value) in pages.entries.where((e) => only == null || only.contains(e.key))) {
    testWidgets(key, (tester) async {
      tester.view.physicalSize = size * dpr;
      tester.view.devicePixelRatio = dpr;
      addTearDown(tester.view.reset);
      SharedPreferences.setMockInitialValues({});
      await tester.runAsync(() async {
        data = await GameData.load();
        progress = Progress(data, await SharedPreferences.getInstance());
      });
      progress
        ..coins = 260
        ..stars = {1: 3, 2: 2, 3: 3, 4: 1};
      sound = Sound(progress, silent: true);
      await tester.pumpWidget(const VelvetGlow());
      if (key != 'home') tester.state<NavigatorState>(find.byType(Navigator)).push(PageRouteBuilder<void>(pageBuilder: (_, _, _) => value(), transitionDuration: Duration.zero));
      Future<void> settle(int n) async {
        for (var i = 0; i < n; i++) {
          await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 12)));
          await tester.pump(const Duration(milliseconds: 40));
        }
      }

      await settle(25);
      // Work the tool a little so the picture shows it in use.
      final stage = find.byType(TreatStage);
      TestGesture? g;
      if (stage.evaluate().isNotEmpty) {
        final r = tester.getRect(stage), s = tester.state<TreatStageState>(stage);
        final k = r.width / canvasW * 1.0;
        Offset at(double x, double y) => r.center + Offset(x - 540, y - 720) * (k * 1.12);
        switch (s.step.mechanic) {
          case 'rub' || 'spray':
            g = await tester.startGesture(at(360, 460));
            for (var y = 460.0; y < 900; y += 60) {
              await g.moveTo(at(740, y));
              await settle(1);
              await g.moveTo(at(360, y + 30));
              await settle(1);
            }
          case 'peel':
            g = await tester.startGesture(at(540, 1050));
            await g.moveTo(at(640, 640));
          case 'pluck' || 'peel_spots':
            final q = data.spots[s.step.spots]!.first.at;
            g = await tester.startGesture(at(q.dx, q.dy));
            await g.moveTo(at(q.dx + 60, q.dy - 90));
          case 'squeeze':
            final q = data.spots[s.step.spots]!.first.at;
            g = await tester.startGesture(at(q.dx, q.dy));
            await settle(12);
        }
        await settle(2);
      }
      if (key == 'reveal') {
        await settle(60);
        await tester.tapAt(Offset(size.width * .5, size.height * .3));
        await settle(5);
      }
      final ro = tester.renderObject<RenderView>(find.byType(View).evaluate().isEmpty ? find.byType(MaterialApp) : find.byType(View)) as RenderObject;
      await tester.runAsync(() async {
        final layer = ro.debugLayer! as OffsetLayer;
        final img = await layer.toImage(Offset.zero & size * dpr, pixelRatio: 1);
        final png = await img.toByteData(format: ui.ImageByteFormat.png);
        File('$out/$key.png')
          ..createSync(recursive: true)
          ..writeAsBytesSync(png!.buffer.asUint8List());
      });
      await g?.up();
      await tester.pumpWidget(const SizedBox());
    });
  }
}
