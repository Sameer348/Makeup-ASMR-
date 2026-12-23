import 'dart:convert';

import 'package:flutter/services.dart';

const canvasW = 1080.0, canvasH = 1440.0;

class StepDef {
  StepDef(this.id, Map<String, dynamic> j)
    : stage = j['stage'],
      mechanic = j['mechanic'],
      tool = j['tool'],
      adds = j['adds'],
      clears = List<String>.from(j['clears']),
      spots = j['spots'],
      sound = j['sound'];
  final String id, stage, mechanic, sound;
  final String? tool, adds, spots;
  final List<String> clears;
}

class Level {
  Level(Map<String, dynamic> j) : id = j['id'], client = j['client'], hair = j['hair'], steps = List<String>.from(j['steps']);
  final int id;
  final String client, hair;
  final List<String> steps;
}

class Item {
  Item(Map<String, dynamic> j) : id = j['id'], price = j['price'], color = j['color'] == null ? null : hexColor(j['color']);
  final String id;
  final int price;
  final Color? color;
}

class SpotDef {
  SpotDef(Map<String, dynamic> j)
    : sprite = j['sprite'],
      at = Offset((j['x'] as num).toDouble(), (j['y'] as num).toDouble()),
      scale = (j['scale'] as num).toDouble(),
      rot = (j['rot'] as num).toDouble(),
      flip = j['flip'];
  final String sprite;
  final Offset at;
  final double scale, rot;
  final bool flip;
}

Color hexColor(String h) => Color(0xFF000000 | int.parse(h.substring(1), radix: 16));

const makeupCats = ['lipstick', 'shadow', 'blush', 'liner', 'lashes'];
const dressCats = ['hair', 'outfit', 'earrings', 'necklace', 'glasses', 'headwear', 'background'];

/// Categories the client always wears something from.
const requiredCats = {'hair', 'outfit', 'background'};

/// Everything the player chose for a client, by category.
class Look {
  Look({Map<String, String>? items, Map<String, double>? strength}) : items = items ?? {'hair': 'bun', 'outfit': 'tee', 'background': 'salon'}, strength = strength ?? {};
  final Map<String, String> items;
  final Map<String, double> strength;

  double strengthOf(String cat) => strength[cat] ?? .8;
  int get makeupCount => makeupCats.where(items.containsKey).length;
  Look copy() => Look(items: {...items}, strength: {...strength});
  Map<String, dynamic> toJson() => {'items': items, 'strength': strength};

  static Look fromJson(Object? j, GameData data) {
    final look = Look();
    if (j is! Map) return look;
    if (j['items'] case final Map m) {
      m.forEach((k, v) {
        if (data.catalog[k]?.any((i) => i.id == v) ?? false) look.items[k as String] = v as String;
      });
    }
    if (j['strength'] case final Map m) {
      m.forEach((k, v) {
        if (makeupCats.contains(k) && v is num) look.strength[k as String] = v.toDouble().clamp(.2, 1);
      });
    }
    return look;
  }
}

class GameData {
  GameData({required this.steps, required this.levels, required this.clients, required this.catalog, required this.coverage, required this.crops, required this.spots});

  final Map<String, StepDef> steps;
  final List<Level> levels;
  final Map<String, Color> clients; // id -> hair colour
  final Map<String, List<Item>> catalog;
  final Map<String, String> coverage; // layer -> 36x48 grid of '0'/'1'
  final Map<String, List<double>> crops; // stage -> x, y, width on the portrait
  final Map<String, List<SpotDef>> spots;

  static Future<GameData> load() async {
    Future<dynamic> read(String n) async => jsonDecode(await rootBundle.loadString('assets/data/$n.json'));
    final steps = await read('steps') as Map<String, dynamic>;
    final anchors = await read('anchors');
    return GameData(
      steps: steps.map((k, v) => MapEntry(k, StepDef(k, v))),
      levels: [for (final l in await read('levels')) Level(l)],
      clients: {for (final c in await read('clients')) c['id']: hexColor(c['hairColor'])},
      catalog: (await read('catalog') as Map<String, dynamic>).map((k, v) => MapEntry(k, [for (final i in v) Item(i)])),
      coverage: Map<String, String>.from(anchors['coverage']),
      crops: (anchors['crops'] as Map<String, dynamic>).map((k, v) => MapEntry(k, [for (final n in v) (n as num).toDouble()])),
      spots: (anchors['spots'] as Map<String, dynamic>).map((k, v) => MapEntry(k, [for (final s in v['items']) SpotDef(s)])),
    );
  }

  List<StepDef> stepsOf(Level l) => [for (final s in l.steps) steps[s]!];

  /// Layers visible on [stage] before the step at [index]; index = steps.length gives the finished stage.
  Set<String> layersAt(Level l, int index, String stage) {
    final all = stepsOf(l);
    final added = {for (final s in all) ?s.adds};
    final out = {
      for (final s in all)
        if (s.stage == stage) ...s.clears.where((c) => !added.contains(c)),
    };
    for (final s in all.take(index).where((s) => s.stage == stage)) {
      out.removeAll(s.clears);
      if (s.adds != null) out.add(s.adds!);
    }
    return out;
  }

  /// Client order of first appearance; a client is available in free play once their level is reached.
  List<String> clientsUpTo(int level) => {for (final l in levels.take(level)) l.client}.toList();
}

/// 1 for finishing, 1 for three kinds of makeup, 1 for half of the hidden sparkles.
int starsFor({required int makeupCount, required int bonus, required int steps}) => 1 + (makeupCount >= 3 ? 1 : 0) + (bonus * 2 >= steps ? 1 : 0);

int coinsFor({required bool firstTime, required int steps, required int bonus}) => firstTime ? 40 + 10 * steps + 10 * bonus : 20 + 5 * bonus;
