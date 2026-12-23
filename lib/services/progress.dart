import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../models.dart';

enum Phase { intro, treat, makeup, dress }

/// A level left half way.
class Session {
  Session(this.level, {this.phase = Phase.intro, this.step = 0, this.bonus = 0, Look? look}) : look = look ?? Look();
  final int level;
  Phase phase;
  int step, bonus;
  Look look;
  Map<String, dynamic> toJson() => {'level': level, 'phase': phase.name, 'step': step, 'bonus': bonus, 'look': look.toJson()};
}

/// Everything saved, on this device only.
class Progress extends ChangeNotifier {
  Progress(this.data, this._prefs) {
    _read();
  }
  static const _key = 'velvet_glow_v1';
  final GameData data;
  final SharedPreferences _prefs;

  int coins = 0;
  Map<int, int> stars = {};
  Set<String> owned = {};
  Set<String> hintsSeen = {};
  bool music = true, sfx = true, haptics = true, hints = true;
  Session? session;

  int get reached => (stars.length + 1).clamp(1, data.levels.length);
  bool isOpen(int level) => level <= reached;
  int get totalStars => stars.values.fold(0, (a, b) => a + b);

  bool owns(String cat, Item i) => i.price == 0 || owned.contains('$cat/${i.id}');

  bool buy(String cat, Item i) {
    if (owns(cat, i)) return true;
    if (coins < i.price) return false;
    coins -= i.price;
    owned.add('$cat/${i.id}');
    save();
    return true;
  }

  /// Records a finished level once and returns (stars, coins earned).
  (int, int) complete(Session s) {
    final n = data.levels[s.level - 1].steps.length;
    final got = starsFor(makeupCount: s.look.makeupCount, bonus: s.bonus, steps: n);
    final earned = coinsFor(firstTime: !stars.containsKey(s.level), steps: n, bonus: s.bonus);
    coins += earned;
    if (got > (stars[s.level] ?? 0)) stars[s.level] = got;
    session = null;
    save();
    return (got, earned);
  }

  void update(VoidCallback change) {
    change();
    save();
  }

  void reset() {
    coins = 0;
    stars = {};
    owned = {};
    hintsSeen = {};
    session = null;
    save();
  }

  void save() {
    notifyListeners();
    _prefs.setString(
      _key,
      jsonEncode({
        'coins': coins,
        'stars': stars.map((k, v) => MapEntry('$k', v)),
        'owned': owned.toList(),
        'hintsSeen': hintsSeen.toList(),
        'music': music,
        'sfx': sfx,
        'haptics': haptics,
        'hints': hints,
        'session': session?.toJson(),
      }),
    );
  }

  /// Reads each field on its own, so one damaged value never loses the rest.
  void _read() {
    Object? j;
    try {
      j = jsonDecode(_prefs.getString(_key) ?? '{}');
    } on FormatException {
      return;
    }
    if (j is! Map) return;
    bool flag(String k) => j is Map && j[k] is bool ? j[k] as bool : true;
    if (j['coins'] case final int c when c >= 0) coins = c;
    if (j['stars'] case final Map m) {
      // Levels open in order, so stop at the first gap.
      for (var i = 1; i <= data.levels.length; i++) {
        final v = m['$i'];
        if (v is! int || v < 1 || v > 3) break;
        stars[i] = v;
      }
    }
    if (j['owned'] case final List l) owned = l.whereType<String>().toSet();
    if (j['hintsSeen'] case final List l) hintsSeen = l.whereType<String>().toSet();
    music = flag('music');
    sfx = flag('sfx');
    haptics = flag('haptics');
    hints = flag('hints');
    if (j['session'] case {'level': final int level, 'phase': final String phase, 'step': final int step, 'bonus': final int bonus, 'look': final Object? look} when level >= 1 && isOpen(level)) {
      final n = data.levels[level - 1].steps.length;
      session = Session(level, phase: Phase.values.asNameMap()[phase] ?? Phase.intro, step: step.clamp(0, n - 1), bonus: bonus.clamp(0, n), look: Look.fromJson(look, data));
    }
  }
}
