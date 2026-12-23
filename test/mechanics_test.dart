import 'package:flutter_test/flutter_test.dart';
import 'package:velvet_glow/mechanics.dart';
import 'package:velvet_glow/models.dart';

SpotDef spot(double x, double y) => SpotDef({'sprite': 'pimple', 'x': x, 'y': y, 'scale': 1, 'rot': 0, 'flip': false});
String grid(bool Function(int x, int y) on) => [
  for (var y = 0; y < Coverage.h; y++)
    for (var x = 0; x < Coverage.w; x++) on(x, y) ? '1' : '0',
].join();

void main() {
  final square = grid((x, y) => x >= 10 && x < 20 && y >= 10 && y < 20);

  test('coverage rises only over target cells', () {
    final c = Coverage([square]);
    expect(c.total, 100);
    c.touch(const Offset(900, 1300), const Offset(1000, 1300), 60);
    expect(c.progress, 0);
    c.touch(const Offset(300, 450), const Offset(600, 450), 200);
    expect(c.progress, 1);
  });

  test('coverage joins layers and an empty target is already complete', () {
    expect(Coverage([square, grid((x, y) => x == 0 && y == 0)]).total, 101);
    expect(Coverage([grid((_, _) => false)]).progress, 1);
  });

  test('rub finishes at 92% and ignores a second finger', () {
    final r = Rub(Coverage([square]), 60);
    r.down(1, const Offset(300, 300) - Rub.reachOffset);
    r.down(2, const Offset(900, 900));
    expect(r.tip, const Offset(300, 300));
    expect(r.working, isTrue);
    for (var y = 300.0; y <= 600 && !r.done; y += 50) {
      r.move(1, Offset(600, y) - Rub.reachOffset);
      r.move(1, Offset(300, y + 25) - Rub.reachOffset);
    }
    expect(r.done, isTrue);
    expect(r.coverage.progress, greaterThanOrEqualTo(Rub.enough));
    r.up(1);
    expect(r.working, isFalse);
  });

  test('a still finger stops a rub but not a spray', () {
    final rub = Rub(Coverage([square]), 60), spray = Rub(Coverage([square]), 60, holds: true);
    for (final m in [rub, spray]) {
      m.down(1, const Offset(400, 400));
      m.tick(.5);
    }
    expect(rub.working, isFalse);
    expect(spray.working, isTrue);
  });

  test('peel springs back when let go early and comes off past the release point', () {
    final p = Peel()..down(1, const Offset(500, 1000));
    p.move(1, const Offset(500, 700));
    expect(p.progress, closeTo(300 / Peel.release, .001));
    p.up(1);
    for (var i = 0; i < 120; i++) {
      p.tick(1 / 60);
    }
    expect(p.drag, Offset.zero);
    p.down(2, const Offset(500, 1000));
    p.move(2, const Offset(500, 370));
    expect(p.done, isTrue);
  });

  test('squeeze works with one held finger', () {
    final s = Squeeze([spot(200, 200), spot(800, 800)])..down(1, const Offset(210, 190));
    s.tick(.3);
    expect(s.spots.first.done, isFalse);
    s.tick(.5);
    expect(s.spots.first.done, isTrue);
    expect(s.progress, .5);
  });

  test('squeeze works with a pinch and releases when interrupted', () {
    final s = Squeeze([spot(500, 500)])
      ..down(1, const Offset(400, 500))
      ..down(2, const Offset(600, 500));
    s.move(1, const Offset(430, 500));
    s.up(1);
    s.up(2);
    expect(s.held, isNull);
    s.tick(1);
    expect(s.spots.first.force, 0);
    s
      ..down(3, const Offset(400, 500))
      ..down(4, const Offset(600, 500))
      ..move(3, const Offset(495, 500));
    expect(s.done, isTrue);
  });

  test('pluck resists, returns when dropped, then pops free', () {
    final p = Pluck([spot(500, 500)])..down(1, const Offset(500, 500));
    p.move(1, const Offset(500, 420));
    expect(p.spots.first.offset.dy, closeTo(-24, .01));
    p.up(1);
    for (var i = 0; i < 120; i++) {
      p.tick(1 / 60);
    }
    expect(p.spots.first.offset, Offset.zero);
    p.down(1, const Offset(500, 500));
    p.move(1, const Offset(500, 340));
    expect(p.done, isTrue);
  });

  test('place snaps pieces in order', () {
    final p = Place([spot(300, 300), spot(600, 300)]);
    for (final target in const [Offset(300, 300), Offset(600, 300)]) {
      p.down(1, Place.tray);
      p.move(1, target + const Offset(0, 120));
      p.up(1);
    }
    expect(p.done, isTrue);
    expect(p.spots.every((s) => s.offset == Offset.zero), isTrue);
  });

  test('every mechanic can be finished without a gesture', () {
    for (final m in [
      Rub(Coverage([square]), 60),
      Peel(),
      Squeeze([spot(1, 1)]),
      Pluck([spot(1, 1)]),
      Place([spot(1, 1)]),
    ]) {
      m.finish();
      expect(m.done, isTrue, reason: '${m.runtimeType}');
    }
  });
}
