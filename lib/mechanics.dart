import 'dart:math';
import 'dart:ui';

import 'models.dart';

/// Coarse grid of the cells a tool still has to touch.
class Coverage {
  Coverage(Iterable<String> layers) : assert(layers.isNotEmpty) {
    for (final l in layers) {
      for (var i = 0; i < l.length; i++) {
        if (l.codeUnitAt(i) == 0x31) _todo.add(i);
      }
    }
    total = _todo.length;
  }
  static const w = 36, h = 48, cell = canvasW / w;
  final _todo = <int>{};
  late final int total;

  double get progress => total == 0 ? 1 : 1 - _todo.length / total;
  Offset centre(int i) => Offset((i % w + .5) * cell, (i ~/ w + .5) * cell);

  /// A stable cell for the hidden sparkle.
  Offset pick(int seed) => _todo.isEmpty ? const Offset(canvasW / 2, canvasH / 2) : centre(_todo.elementAt(seed * 7919 % _todo.length));

  void touch(Offset a, Offset b, double r) {
    final box = Rect.fromPoints(a, b).inflate(r);
    final d = b - a, len2 = d.distanceSquared;
    for (var y = max(0, box.top ~/ cell); y <= min(h - 1, box.bottom ~/ cell); y++) {
      for (var x = max(0, box.left ~/ cell); x <= min(w - 1, box.right ~/ cell); x++) {
        final c = centre(y * w + x);
        final t = len2 == 0 ? 0.0 : (((c - a).dx * d.dx + (c - a).dy * d.dy) / len2).clamp(0.0, 1.0);
        if ((c - (a + d * t)).distance <= r) _todo.remove(y * w + x);
      }
    }
  }
}

/// A touch tool. Positions are in canvas units (1080x1440). Pure logic, no drawing.
abstract class Mechanic {
  double get progress;
  bool get done => progress >= 1;

  /// True while the tool is working, which drives sound and particles.
  bool get working;
  void down(int id, Offset p);
  void move(int id, Offset p);
  void up(int id);
  void tick(double dt) {}

  /// Finishes the step without a gesture (the Finish button).
  void finish();

  static Mechanic of(StepDef s, GameData data) => switch (s.mechanic) {
    'rub' || 'paint' => Rub(
      Coverage([
        for (final l in [...s.clears, ?s.adds]) data.coverage[l]!,
      ]),
      76,
    ),
    'spray' => Rub(
      Coverage([
        for (final l in [...s.clears, ?s.adds]) data.coverage[l]!,
      ]),
      104,
      holds: true,
    ),
    'peel' => Peel(),
    'squeeze' => Squeeze(data.spots[s.spots]!),
    'pluck' => Pluck(data.spots[s.spots]!),
    'peel_spots' => Pluck(data.spots[s.spots]!, reach: 210),
    'place' => Place(data.spots[s.spots]!),
    _ => throw ArgumentError('Unknown mechanic ${s.mechanic}'),
  };
}

typedef Segment = (Offset, Offset);

class Rub extends Mechanic {
  Rub(this.coverage, this.radius, {this.holds = false});
  static const enough = .92;

  /// The working point sits up and left of the finger so the finger does not hide it.
  static const reachOffset = Offset(-46, -62);
  final Coverage coverage;
  final double radius;
  final bool holds; // spray keeps working while held still
  final fresh = <Segment>[]; // strokes not yet drawn into the mask
  int? _id;
  Offset? tip;
  double _idle = 1;
  bool _finished = false;

  @override
  double get progress => _finished ? 1 : min(1, coverage.progress / enough);
  @override
  bool get working => _id != null && (holds || _idle < .12);

  void _stroke(Offset a, Offset b) {
    fresh.add((a, b));
    coverage.touch(a, b, radius);
  }

  @override
  void down(int id, Offset p) {
    if (_id != null) return;
    _id = id;
    _idle = 0;
    tip = p + reachOffset;
    _stroke(tip!, tip!);
  }

  @override
  void move(int id, Offset p) {
    if (id != _id) return;
    final to = p + reachOffset;
    if ((to - tip!).distance < 2) return;
    _idle = 0;
    _stroke(tip!, to);
    tip = to;
  }

  @override
  void up(int id) {
    if (id == _id) _id = null;
  }

  @override
  void tick(double dt) => _idle += dt;
  @override
  void finish() => _finished = true;
}

/// Pull a whole layer off. It follows the finger, springs back if let go early.
class Peel extends Mechanic {
  static const release = 620.0;
  int? _id;
  Offset? start;
  Offset drag = Offset.zero;
  bool _off = false;

  @override
  double get progress => _off ? 1 : min(.99, drag.distance / release);
  @override
  bool get working => _id != null && drag.distance > 20;
  @override
  void down(int id, Offset p) {
    if (_id != null || _off) return;
    _id = id;
    start = p - drag;
  }

  @override
  void move(int id, Offset p) {
    if (id != _id || _off) return;
    drag = p - start!;
    if (drag.distance >= release) _off = true;
  }

  @override
  void up(int id) {
    if (id == _id) _id = null;
  }

  @override
  void tick(double dt) {
    if (_id == null && !_off && drag != Offset.zero) {
      drag *= pow(.0015, dt).toDouble();
      if (drag.distance < 2) drag = Offset.zero;
    }
  }

  @override
  void finish() {
    start ??= const Offset(canvasW / 2, canvasH * .8);
    if (drag.distance < 1) drag = const Offset(0, -1);
    _off = true;
  }
}

class Spot {
  Spot(this.def);
  final SpotDef def;
  bool done = false;

  /// 0..1 squeeze pressure, or the pull distance for plucked and placed pieces.
  double force = 0;
  Offset offset = Offset.zero;
}

abstract class SpotMechanic extends Mechanic {
  SpotMechanic(List<SpotDef> defs) : spots = [for (final d in defs) Spot(d)];
  final List<Spot> spots;
  Spot? held;
  int? holder;

  @override
  double get progress => spots.where((s) => s.done).length / spots.length;
  @override
  bool get working => held != null;

  Spot? nearest(Offset p, double reach) {
    Spot? best;
    var d = reach;
    for (final s in spots.where((s) => !s.done)) {
      final q = (s.def.at + s.offset - p).distance;
      if (q < d) (best, d) = (s, q);
    }
    return best;
  }

  void complete(Spot s) {
    s.done = true;
    if (s == held) held = holder = null;
  }

  @override
  void finish() => spots.where((s) => !s.done).toList().forEach(complete);
}

/// Pinch with two fingers, or press and hold with one.
class Squeeze extends SpotMechanic {
  Squeeze(super.defs);
  static const holdSeconds = .7, pinch = 90.0;
  final _fingers = <int, Offset>{};
  double _span = 0;

  double _distance() => (_fingers.values.first - _fingers.values.last).distance;

  @override
  void down(int id, Offset p) {
    if (_fingers.length >= 2) return;
    _fingers[id] = p;
    if (_fingers.length == 2) {
      _span = _distance();
      held ??= nearest((_fingers.values.first + _fingers.values.last) / 2, 240);
    } else {
      held = nearest(p, 130);
    }
  }

  @override
  void move(int id, Offset p) {
    if (!_fingers.containsKey(id)) return;
    _fingers[id] = p;
    if (_fingers.length == 2) {
      _press((_span - _distance()) / pinch);
    } else if (held != null && (held!.def.at - p).distance > 190) {
      held = null;
    }
  }

  void _press(double f) {
    final s = held;
    if (s == null) return;
    s.force = max(s.force, f.clamp(0, 1));
    if (s.force >= 1) complete(s);
  }

  @override
  void up(int id) {
    _fingers.remove(id);
    if (_fingers.isEmpty) held = null;
  }

  @override
  void tick(double dt) {
    if (held != null && _fingers.length == 1) _press(held!.force + dt / holdSeconds);
    for (final s in spots) {
      if (!s.done && s != held && s.force > 0) s.force = max(0, s.force - dt * 3);
    }
  }
}

/// Drag a piece until it lets go. Until then it only stretches a little.
class Pluck extends SpotMechanic {
  Pluck(super.defs, {this.reach = 150});
  final double reach;
  Offset _from = Offset.zero;

  @override
  void down(int id, Offset p) {
    if (holder != null) return;
    held = nearest(p, 130);
    if (held == null) return;
    holder = id;
    _from = p;
  }

  @override
  void move(int id, Offset p) {
    final s = held;
    if (id != holder || s == null) return;
    final d = p - _from;
    s.force = min(1, d.distance / reach);
    s.offset = d * .3;
    if (d.distance >= reach) {
      s.offset = d;
      complete(s);
    }
  }

  @override
  void up(int id) {
    if (id == holder) held = holder = null;
  }

  @override
  void tick(double dt) {
    for (final s in spots) {
      if (!s.done && s != held && s.offset != Offset.zero) {
        s.offset *= pow(.0004, dt).toDouble();
        s.force = s.offset.distance / (reach * .3);
        if (s.offset.distance < 1) {
          s.offset = Offset.zero;
          s.force = 0;
        }
      }
    }
  }
}

/// Drag pieces from the tray to their snap points, one at a time.
class Place extends SpotMechanic {
  Place(super.defs) {
    for (final s in spots) {
      s.offset = tray - s.def.at;
    }
  }
  static const tray = Offset(850, 1240), snap = 110.0;

  Spot? get next => spots.where((s) => !s.done).firstOrNull;

  @override
  void down(int id, Offset p) {
    final s = next;
    if (holder != null || s == null || (s.def.at + s.offset - p).distance > 170) return;
    held = s;
    holder = id;
  }

  @override
  void move(int id, Offset p) {
    final s = held;
    if (id != holder || s == null) return;
    s.offset = p + const Offset(0, -70) - s.def.at;
    if (s.offset.distance <= snap) complete(s);
  }

  @override
  void complete(Spot s) {
    s.offset = Offset.zero;
    super.complete(s);
  }

  @override
  void up(int id) {
    if (id == holder) held = holder = null;
  }

  @override
  void tick(double dt) {
    for (final s in spots) {
      if (!s.done && s != held) {
        final home = tray - s.def.at;
        s.offset = Offset.lerp(home, s.offset, pow(.0008, dt).toDouble())!;
      }
    }
  }
}
