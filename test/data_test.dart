import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:velvet_glow/mechanics.dart';
import 'package:velvet_glow/models.dart';
import 'package:velvet_glow/services/progress.dart';
import 'package:velvet_glow/text.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late GameData data;
  setUpAll(() async => data = await GameData.load());

  void exists(String p) => expect(File('assets/$p').existsSync(), isTrue, reason: 'missing assets/$p');
  void art(String p) => exists('art/$p.webp');

  group('content', () {
    test('has the promised amounts', () {
      expect(data.levels, hasLength(20));
      expect(data.clients.length, greaterThanOrEqualTo(8));
      expect({for (final s in data.steps.values) s.stage}, {'face', 'eyes', 'lips', 'ear', 'teeth', 'feet'});
      final want = {'lipstick': 12, 'shadow': 12, 'blush': 8, 'liner': 6, 'lashes': 6, 'hair': 12, 'outfit': 12, 'background': 8};
      want.forEach((k, n) => expect(data.catalog[k], hasLength(n), reason: k));
      expect([
        for (final c in const ['earrings', 'necklace', 'glasses', 'headwear']) ...data.catalog[c]!,
      ], hasLength(20));
      expect(levelText, hasLength(20));
      expect({for (final l in data.levels) ...l.steps}, data.steps.keys.toSet(), reason: 'every step is used');
    });

    test('every level is valid and every asset it needs exists', () {
      for (final l in data.levels) {
        expect(l.steps.length, inInclusiveRange(4, 7), reason: 'level ${l.id}');
        expect(l.steps.toSet(), hasLength(l.steps.length), reason: 'level ${l.id} repeats a step');
        expect(data.clients, contains(l.client));
        expect(data.catalog['hair']!.map((i) => i.id), contains(l.hair));
        for (final s in data.stepsOf(l)) {
          expect(stepText, contains(s.id));
          art('client/${l.client}/${s.stage}');
          exists('audio/${s.sound}.wav');
          if (s.tool != null) art('tool/${s.tool}');
          for (final q in [...s.clears, ?s.adds]) {
            art('layer/$q');
            if (const ['face', 'eyes', 'lips'].contains(s.stage)) art('layer/${q}_portrait');
          }
          for (final q in data.spots[s.spots] ?? const <SpotDef>[]) {
            art('sprite/${q.sprite}');
          }
          final m = Mechanic.of(s, data);
          expect(m.done, isFalse, reason: 'level ${l.id} ${s.id} starts finished');
          m.finish();
          expect(m.done, isTrue);
        }
        // Foam, scrub and masks must be gone by the end.
        final left = {
          for (final st in const ['face', 'eyes', 'lips', 'ear', 'teeth', 'feet']) ...data.layersAt(l, l.steps.length, st),
        };
        expect(left.difference({'glow', 'gloss', 'polish', 'dew'}), isEmpty, reason: 'level ${l.id}');
      }
    });

    test('every catalogue item has its art', () {
      const dirs = {'liner': 'liner_', 'lashes': 'lashes_'};
      for (final c in data.clients.keys) {
        for (final f in const ['portrait', 'lip', 'shadow', 'blush', 'lashbase']) {
          art('client/$c/$f');
        }
        for (final MapEntry(key: k, value: p) in dirs.entries) {
          for (final i in data.catalog[k]!) {
            art('client/$c/$p${i.id}');
          }
        }
      }
      for (final i in data.catalog['hair']!) {
        art('hair/${i.id}_back');
        art('hair/${i.id}_front');
        art('thumb/hair_${i.id}');
      }
      for (final MapEntry(:key, :value) in const {
        'outfit': ('outfit/', 'outfit_'),
        'background': ('background/', 'bg_'),
        'earrings': ('accessory/', 'acc_'),
        'necklace': ('accessory/', 'acc_'),
        'glasses': ('accessory/', 'acc_'),
        'headwear': ('accessory/', 'acc_'),
      }.entries) {
        for (final i in data.catalog[key]!) {
          art('${value.$1}${i.id}');
          art('thumb/${value.$2}${i.id}');
        }
      }
      for (final items in data.catalog.values) {
        expect(items.where((i) => i.price == 0), isNotEmpty);
        expect(items.map((i) => i.id).toSet(), hasLength(items.length));
      }
      for (final s in const ['music', 'pop', 'pluck', 'clip', 'click', 'tap', 'chime', 'coin', 'bonus', 'reveal']) {
        exists('audio/$s.wav');
      }
    });
  });

  test('stars and coins', () {
    expect(starsFor(makeupCount: 0, bonus: 0, steps: 4), 1);
    expect(starsFor(makeupCount: 3, bonus: 1, steps: 4), 2);
    expect(starsFor(makeupCount: 2, bonus: 2, steps: 4), 2);
    expect(starsFor(makeupCount: 5, bonus: 3, steps: 5), 3);
    expect(coinsFor(firstTime: true, steps: 4, bonus: 2), 100);
    expect(coinsFor(firstTime: false, steps: 4, bonus: 2), 30);
  });

  group('progress', () {
    Future<Progress> load([Map<String, Object> v = const {}]) async {
      SharedPreferences.setMockInitialValues(v);
      return Progress(data, await SharedPreferences.getInstance());
    }

    Future<Progress> reload() async => Progress(data, await SharedPreferences.getInstance());

    test('finishing opens the next level, keeps best stars and pays replays less', () async {
      final p = await load();
      expect(p.isOpen(2), isFalse);
      final look = Look()..items.addAll({'lipstick': 'coral', 'blush': 'rose', 'liner': 'wing'});
      expect(p.complete(Session(1, bonus: 4, look: look)), (3, 120));
      expect(p.isOpen(2), isTrue);
      expect(p.complete(Session(1)), (1, 20));
      expect(p.stars[1], 3);
      expect((await reload()).coins, 140);
    });

    test('buying needs enough coins and is charged once', () async {
      final p = await load();
      final berry = data.catalog['lipstick']!.firstWhere((i) => i.id == 'berry');
      expect(p.buy('lipstick', berry), isFalse);
      p.coins = 50;
      expect(p.buy('lipstick', berry), isTrue);
      expect(p.buy('lipstick', berry), isTrue);
      expect(p.coins, 10);
      expect((await reload()).owns('lipstick', berry), isTrue);
    });

    test('a visit resumes at the same step with the same look', () async {
      final p = await load();
      p.update(() => p.session = Session(1, phase: Phase.treat, step: 2, bonus: 1, look: Look()..items['lipstick'] = 'coral'));
      final s = (await reload()).session!;
      expect((s.level, s.phase, s.step, s.bonus, s.look.items['lipstick']), (1, Phase.treat, 2, 1, 'coral'));
    });

    test('damaged saves never crash and keep what is readable', () async {
      for (final bad in ['', 'not json', '[]', '7', '{"coins":-5,"stars":{"x":1},"session":{"level":99}}']) {
        final p = await load({'velvet_glow_v1': bad});
        expect((p.coins, p.reached, p.session), (0, 1, null), reason: bad);
      }
      final p = await load({
        'velvet_glow_v1': jsonEncode({
          'coins': 70,
          'stars': {'1': 3, '2': 9, '3': 2},
          'music': 'yes',
          'sfx': false,
          'session': {
            'level': 2,
            'phase': 'gone',
            'step': 50,
            'bonus': -3,
            'look': {
              'items': {'hair': 'nope', 'lipstick': 'coral'},
              'strength': {'lipstick': 9},
            },
          },
        }),
      });
      expect(p.stars, {1: 3});
      expect((p.coins, p.music, p.sfx), (70, true, false));
      expect((p.session!.phase, p.session!.step, p.session!.bonus), (Phase.intro, data.levels[1].steps.length - 1, 0));
      expect((p.session!.look.items['hair'], p.session!.look.items['lipstick'], p.session!.look.strengthOf('lipstick')), ('bun', 'coral', 1));
    });

    test('reset clears progress but keeps settings', () async {
      final p = await load();
      p.update(() => p.music = false);
      p.complete(Session(1));
      p.reset();
      final q = await reload();
      expect((q.coins, q.stars.length, q.music), (0, 0, false));
    });
  });
}
