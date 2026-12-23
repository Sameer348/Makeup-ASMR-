import 'dart:math';
import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter/scheduler.dart';
import 'package:flutter/services.dart';

import '../app.dart';
import '../mechanics.dart';
import '../models.dart';

/// Decoded images for one level. Disposed when the level closes.
class ArtCache {
  final _images = <String, ui.Image>{};
  bool _closed = false;
  ui.Image? operator [](String k) => _images[k];

  Future<void> load(Iterable<String> paths) => Future.wait(
    paths.where((p) => !_images.containsKey(p)).map((p) async {
      final buffer = await rootBundle.loadBuffer('assets/art/$p.webp');
      final codec = await ui.instantiateImageCodecFromBuffer(buffer);
      final image = (await codec.getNextFrame()).image;
      codec.dispose();
      if (_closed || _images.containsKey(p)) {
        image.dispose();
      } else {
        _images[p] = image;
      }
    }),
  );

  void dispose() {
    _closed = true;
    for (final i in _images.values) {
      i.dispose();
    }
    _images.clear();
  }

  static Iterable<String> forStage(Level l, String stage) => {
    'client/${l.client}/$stage',
    for (final s in data.stepsOf(l).where((s) => s.stage == stage)) ...[
      for (final c in s.clears) 'layer/$c',
      if (s.adds != null) 'layer/${s.adds}',
      if (s.tool != null) 'tool/${s.tool}',
      if (s.spots != null)
        for (final q in data.spots[s.spots]!) 'sprite/${q.sprite}',
    ],
  };
}

/// Quarter-size alpha mask that strokes are baked into.
class StrokeMask {
  static const scale = .25;
  ui.Image? image;

  void bake(List<Segment> fresh, double radius) {
    if (fresh.isEmpty) return;
    final rec = ui.PictureRecorder();
    final c = Canvas(rec);
    if (image != null) c.drawImage(image!, Offset.zero, Paint());
    c.scale(scale);
    final p = Paint()
      ..strokeWidth = radius * 1.75
      ..strokeCap = StrokeCap.round
      ..style = PaintingStyle.stroke
      ..maskFilter = MaskFilter.blur(BlurStyle.normal, radius * .16);
    for (final (a, b) in fresh) {
      c.drawLine(a, a == b ? b + const Offset(.1, 0) : b, p);
    }
    fresh.clear();
    final pic = rec.endRecording();
    final next = pic.toImageSync((canvasW * scale).round(), (canvasH * scale).round());
    pic.dispose();
    image?.dispose();
    image = next;
  }

  void dispose() => image?.dispose();
}

const _all = Rect.fromLTWH(0, 0, canvasW, canvasH);

/// Draws [art] through (or minus) the mask.
void drawMasked(Canvas c, ui.Image art, StrokeMask mask, {required bool keep, double opacity = 1, Color? tint}) {
  final src = Rect.fromLTWH(0, 0, art.width.toDouble(), art.height.toDouble());
  if (keep && mask.image == null) return;
  c.saveLayer(_all, Paint()..color = Color.fromRGBO(0, 0, 0, opacity));
  c.drawImageRect(
    art,
    src,
    _all,
    Paint()
      ..filterQuality = FilterQuality.medium
      ..colorFilter = tint == null ? null : ColorFilter.mode(tint, BlendMode.modulate),
  );
  if (mask.image case final m?) {
    c.drawImageRect(
      m,
      Rect.fromLTWH(0, 0, m.width.toDouble(), m.height.toDouble()),
      _all,
      Paint()
        ..filterQuality = FilterQuality.medium
        ..blendMode = keep ? BlendMode.dstIn : BlendMode.dstOut,
    );
  }
  c.restore();
}

class _Bit {
  _Bit(this.at, this.v, this.r, this.life, this.color, this.star);
  Offset at, v;
  final double r, life;
  double age = 0;
  final Color color;
  final bool star;
}

/// Interactive close-up for one treatment step.
class TreatStage extends StatefulWidget {
  const TreatStage({super.key, required this.level, required this.index, required this.art, required this.onProgress, required this.onDone, required this.onBonus, this.showHint = false});
  final Level level;
  final int index;
  final ArtCache art;
  final ValueChanged<double> onProgress;
  final VoidCallback onDone, onBonus;
  final bool showHint;
  @override
  State<TreatStage> createState() => TreatStageState();
}

class TreatStageState extends State<TreatStage> with SingleTickerProviderStateMixin {
  late final StepDef step = data.steps[widget.level.steps[widget.index]]!;
  late final Mechanic mech = Mechanic.of(step, data);
  late final layers = data.layersAt(widget.level, widget.index, step.stage);
  late final Ticker _ticker = createTicker(_tick);
  late final Offset sparkleAt;
  final mask = StrokeMask();
  final frame = ValueNotifier(0);
  final bits = <_Bit>[];
  final _rnd = Random(4);
  final gone = <Spot, double>{}; // seconds since a spot was finished
  Offset? finger;
  double time = 0, outro = 0, _shown = 0;
  bool sparkleTaken = false, _touched = false, _reported = false;
  Duration _last = Duration.zero;

  bool get hint => widget.showHint && !_touched;
  bool get sparkleVisible => !sparkleTaken && !mech.done && (mech is! Rub || mech.progress > .25);

  @override
  void initState() {
    super.initState();
    final seed = widget.level.id * 13 + widget.index;
    sparkleAt = switch (mech) {
      Rub(:final coverage) => coverage.pick(seed),
      _ => Offset(250 + (seed * 211 % 580), 420 + (seed * 317 % 620)),
    };
    _ticker.start();
  }

  @override
  void dispose() {
    _ticker.dispose();
    sound.work(null, false);
    mask.dispose();
    frame.dispose();
    super.dispose();
  }

  void _tick(Duration t) {
    final dt = min(.05, (t - _last).inMicroseconds / 1e6);
    _last = t;
    time += dt;
    mech.tick(dt);
    if (mech.working && !mech.done) _spray(dt);
    for (final b in bits) {
      b.age += dt;
      b.at += b.v * dt;
      b.v += Offset(0, b.star ? 60 : 900) * dt;
    }
    bits.removeWhere((b) => b.age > b.life);
    if (mech case SpotMechanic(:final spots)) {
      for (final s in spots.where((s) => s.done)) {
        if (!gone.containsKey(s)) _popped(s);
        gone[s] = (gone[s] ?? 0) + dt;
      }
    }
    if ((mech.progress - _shown).abs() > .01 || (mech.done && _shown < 1)) {
      _shown = mech.progress;
      widget.onProgress(_shown);
    }
    if (mech.done) {
      outro = min(1, outro + dt / .55);
      if (!_reported) {
        _reported = true;
        sound.play('chime');
        sound.thud();
        _burst(mech is Rub ? (mech as Rub).tip ?? const Offset(540, 720) : const Offset(540, 720), 26);
      }
      if (outro >= 1 && _reported && !_finished) {
        _finished = true;
        widget.onDone();
      }
    }
    sound.work(step.sound, mech is! SpotMechanic && mech.working && !mech.done);
    frame.value++;
  }

  bool _finished = false;

  void _popped(Spot s) {
    sound.play(step.sound == 'peel' ? 'pluck' : step.sound);
    sound.bump();
    _burst(s.def.at + (mech is Place ? Offset.zero : s.offset), 8);
  }

  void _burst(Offset at, int n) {
    if (calm(context)) return;
    for (var i = 0; i < n; i++) {
      final a = _rnd.nextDouble() * 2 * pi, v = 120 + _rnd.nextDouble() * 420;
      bits.add(_Bit(at, Offset(cos(a), sin(a)) * v, 8 + _rnd.nextDouble() * 12, .5 + _rnd.nextDouble() * .5, i.isEven ? const Color(0xFFFFF4D2) : gold, true));
    }
  }

  void _spray(double dt) {
    final at = switch (mech) {
      Rub(:final tip) => tip,
      _ => null,
    };
    if (at == null || calm(context) || bits.length > 90) return;
    final color = switch (step.sound) {
      'spray' => const Color(0xFFD8F1F7),
      'steam' => const Color(0x88FFFFFF),
      'foam' || 'brush' => const Color(0xEEFFFFFF),
      'scrape' || 'scrub' => const Color(0xFFD9BE94),
      _ => null,
    };
    if (color == null) return;
    for (var i = 0; i < (step.sound == 'spray' ? 3 : 1); i++) {
      final a = _rnd.nextDouble() * 2 * pi;
      final up = step.sound == 'steam';
      bits.add(_Bit(at + Offset(cos(a), sin(a)) * 40, Offset(cos(a) * 160, up ? -420 : sin(a) * 160 - 160), (up ? 26 : 5) + _rnd.nextDouble() * 8, .45, color, false));
    }
  }

  void _sparkle(Offset p) {
    if (!sparkleVisible || (p - sparkleAt).distance > 100) return;
    sparkleTaken = true;
    _burst(sparkleAt, 16);
    sound.play('bonus');
    sound.thud();
    widget.onBonus();
  }

  void finishForMe() => mech.finish();

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, box) {
      final size = box.biggest;
      // Fill the space, but never crop more than a little off the picture.
      final fit = min(size.width / canvasW, size.height / canvasH), cover = max(size.width / canvasW, size.height / canvasH);
      final k = min(cover, fit * 1.33);
      final origin = Offset((size.width - canvasW * k) / 2, min(0, (size.height - canvasH * k) / 2));
      Offset at(PointerEvent e) => (e.localPosition - origin) / k;
      return Semantics(
        label: '${step.stage} close-up',
        child: Listener(
          behavior: HitTestBehavior.opaque,
          onPointerDown: (e) {
            _touched = true;
            finger = at(e);
            if (!mech.done) mech.down(e.pointer, finger!);
            _sparkle(finger!);
            if (mech case Rub(:final tip?)) _sparkle(tip);
          },
          onPointerMove: (e) {
            finger = at(e);
            if (!mech.done) mech.move(e.pointer, finger!);
            if (mech case Rub(:final tip?)) _sparkle(tip);
          },
          onPointerUp: (e) => _up(e.pointer),
          onPointerCancel: (e) => _up(e.pointer),
          child: ClipRect(
            child: CustomPaint(size: size, painter: _StagePainter(this, k, origin)),
          ),
        ),
      );
    },
  );

  void _up(int id) {
    mech.up(id);
    finger = null;
  }
}

class _StagePainter extends CustomPainter {
  _StagePainter(this.s, this.k, this.origin) : super(repaint: s.frame);
  final TreatStageState s;
  final double k;
  final Offset origin;

  @override
  bool shouldRepaint(_StagePainter o) => o.k != k || o.origin != origin || o.s != s;

  @override
  void paint(Canvas canvas, Size size) {
    final art = s.widget.art, mech = s.mech, step = s.step;
    final out = Curves.easeOut.transform(s.outro);
    final base = art['client/${s.widget.level.client}/${step.stage}'];
    if (base != null && (origin.dx > 1 || size.height - origin.dy - canvasH * k > 1)) {
      // Soft continuation of the picture behind any space it does not fill.
      final fill = max(size.width / canvasW, size.height / canvasH) * 1.1;
      canvas.drawImageRect(
        base,
        Rect.fromLTWH(0, 0, base.width.toDouble(), base.height.toDouble()),
        Rect.fromCenter(center: size.center(Offset.zero), width: canvasW * fill, height: canvasH * fill),
        Paint()..imageFilter = ui.ImageFilter.blur(sigmaX: 22, sigmaY: 22, tileMode: TileMode.clamp),
      );
    }
    canvas.translate(origin.dx, origin.dy);
    canvas.scale(k);
    paintLayer(canvas, base);
    if (mech case Rub(:final fresh, :final radius)) s.mask.bake(fresh, radius);

    for (final l in s.layers) {
      if (!step.clears.contains(l)) {
        paintLayer(canvas, art['layer/$l']);
      } else if (mech is Rub) {
        if (art['layer/$l'] case final a? when out < 1) drawMasked(canvas, a, s.mask, keep: false, opacity: 1 - out);
      } else if (mech is Peel) {
        if (art['layer/$l'] case final a?) _peel(canvas, a, mech, out);
      }
    }
    if (step.adds != null && mech is Rub) {
      if (art['layer/${step.adds}'] case final a?) {
        drawMasked(canvas, a, s.mask, keep: true);
        if (out > 0) paintLayer(canvas, a, opacity: out);
      }
    }
    if (mech is SpotMechanic) _spots(canvas, art, mech);
    if (s.sparkleVisible) _sparkle(canvas, s.sparkleAt);
    if (step.tool != null && !mech.done) _tool(canvas, art['tool/${step.tool}'], mech);
    for (final b in s.bits) {
      final f = 1 - b.age / b.life;
      final p = Paint()..color = b.color.withValues(alpha: b.color.a * f);
      b.star ? canvas.drawPath(_star(b.at, b.r * (.4 + f * .6)), p) : canvas.drawCircle(b.at, b.r, p);
    }
    if (s.hint) _hint(canvas, mech);
  }

  static void paintLayer(Canvas c, ui.Image? a, {double opacity = 1}) {
    if (a == null) return;
    c.drawImageRect(
      a,
      Rect.fromLTWH(0, 0, a.width.toDouble(), a.height.toDouble()),
      _all,
      Paint()
        ..filterQuality = FilterQuality.medium
        ..color = Color.fromRGBO(0, 0, 0, opacity),
    );
  }

  /// Page curl: everything behind the fold is lifted and mirrored across it.
  void _peel(Canvas c, ui.Image a, Peel m, double out) {
    if (m.drag.distance < 2 || m.start == null) return paintLayer(c, a, opacity: 1 - out);
    if (out >= 1) return;
    final dir = m.drag / m.drag.distance;
    final len = m.drag.distance + 1500 * out;
    // The layer starts lifting from its far edge, not from under the finger.
    final fold = const Offset(540, 720) - dir * 640 + dir * (len * 1.1 + 40);
    final angle = atan2(dir.dy, dir.dx);
    final alpha = 1 - out;
    void side(bool front, VoidCallback draw) {
      c.save();
      c.translate(fold.dx, fold.dy);
      c.rotate(angle);
      c.clipRect(front ? const Rect.fromLTRB(0, -3000, 3000, 3000) : const Rect.fromLTRB(-3000, -3000, 0, 3000));
      c.rotate(-angle);
      c.translate(-fold.dx, -fold.dy);
      draw();
      c.restore();
    }

    side(true, () => paintLayer(c, a, opacity: alpha));
    c.save();
    c.translate(fold.dx, fold.dy);
    c.rotate(angle);
    c.clipRect(const Rect.fromLTRB(0, -3000, 3000, 3000));
    c.scale(-1, 1);
    c.rotate(-angle);
    c.translate(-fold.dx, -fold.dy);
    final src = Rect.fromLTWH(0, 0, a.width.toDouble(), a.height.toDouble());
    c.drawImageRect(
      a,
      src,
      _all.shift(dir * -14),
      Paint()
        ..colorFilter = ColorFilter.mode(Color.fromRGBO(30, 10, 20, .28 * alpha), BlendMode.srcIn)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 12),
    );
    c.drawImageRect(
      a,
      src,
      _all,
      Paint()
        ..filterQuality = FilterQuality.medium
        ..color = Color.fromRGBO(0, 0, 0, alpha)
        ..colorFilter = const ColorFilter.mode(Color(0x66F6EFE2), BlendMode.srcATop),
    );
    c.restore();
  }

  void _spots(Canvas c, ArtCache art, SpotMechanic m) {
    for (final q in m.spots) {
      final a = art['sprite/${q.def.sprite}'];
      if (a == null) continue;
      if (m is Place) {
        if (!q.done && q != m.next) continue;
        if (!q.done) {
          final pulse = .5 + .5 * sin(s.time * 4);
          c.drawCircle(
            q.def.at,
            62 + pulse * 8,
            Paint()
              ..style = PaintingStyle.stroke
              ..strokeWidth = 7
              ..color = const Color(0xFFFFF1C6).withValues(alpha: .6 + .4 * pulse),
          );
          c.drawCircle(Place.tray + const Offset(0, 6), 104, Paint()..color = plum.withValues(alpha: .22));
          c.drawCircle(Place.tray, 98, Paint()..color = paper.withValues(alpha: .92));
        }
        _sprite(c, a, q.def, q.def.at + q.offset, 1, q == m.held ? 1.15 : 1);
        continue;
      }
      final age = s.gone[q] ?? 0;
      if (q.done && age > .4) continue;
      final f = q.done ? 1 - age / .4 : 1.0;
      if (m is Squeeze) {
        if (!q.done && q.force > 0) {
          c.drawArc(
            Rect.fromCircle(center: q.def.at, radius: 86),
            -pi / 2,
            2 * pi * q.force,
            false,
            Paint()
              ..style = PaintingStyle.stroke
              ..strokeWidth = 9
              ..strokeCap = StrokeCap.round
              ..color = const Color(0xFFFFF1C6),
          );
        }
        final shake = q.done ? Offset.zero : Offset(sin(s.time * 60) * 3 * q.force, 0);
        _sprite(c, a, q.def, q.def.at + shake + (q.done ? Offset(0, -60 * age) : Offset.zero), f, q.done ? 1 + age * 1.6 : 1 + .22 * q.force);
      } else {
        _sprite(c, a, q.def, q.def.at + q.offset, f, 1 + .18 * q.force, turn: q.offset.dx * .0016);
      }
    }
  }

  void _sprite(Canvas c, ui.Image a, SpotDef d, Offset at, double opacity, double grow, {double turn = 0}) {
    c.save();
    c.translate(at.dx, at.dy);
    c.rotate(d.rot * pi / 180 + turn);
    c.scale(d.scale * grow * (d.flip ? -1 : 1), d.scale * grow);
    c.drawImage(
      a,
      Offset(-a.width / 2, -a.height / 2),
      Paint()
        ..filterQuality = FilterQuality.medium
        ..color = Color.fromRGBO(0, 0, 0, opacity.clamp(0, 1)),
    );
    c.restore();
  }

  void _tool(Canvas c, ui.Image? a, Mechanic m) {
    if (a == null) return;
    const rest = Offset(690, 1060);
    final f = s.finger;
    final at = switch (m) {
      _ when f == null => rest,
      Rub(:final tip?) => tip,
      Pluck(:final held?) => held.def.at + held.offset,
      Squeeze(:final held?) => held.def.at,
      _ => f + Rub.reachOffset,
    };
    c.save();
    c.translate(at.dx, at.dy);
    if (s.mech.working && s.step.sound != 'spray') c.rotate(sin(s.time * 22) * .018);
    c.drawImageRect(a, Rect.fromLTWH(0, 0, a.width.toDouble(), a.height.toDouble()), const Rect.fromLTWH(-76, -69, 483, 483), Paint()..filterQuality = FilterQuality.medium);
    c.restore();
  }

  static Path _star(Offset p, double r) {
    final path = Path();
    for (var i = 0; i < 8; i++) {
      final a = i * pi / 4 - pi / 2, q = i.isEven ? r : r * .32;
      final o = p + Offset(cos(a), sin(a)) * q;
      i == 0 ? path.moveTo(o.dx, o.dy) : path.lineTo(o.dx, o.dy);
    }
    return path..close();
  }

  void _sparkle(Canvas c, Offset p) {
    final b = .5 + .5 * sin(s.time * 3.4);
    c.drawCircle(
      p,
      52,
      Paint()
        ..color = const Color(0xFFFFE9AE).withValues(alpha: .35 + .2 * b)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 16),
    );
    c.drawPath(_star(p, 40 + 8 * b), Paint()..color = const Color(0xFFB9791F));
    c.drawPath(_star(p, 33 + 8 * b), Paint()..color = const Color(0xFFFFF6DC));
  }

  /// A ghost finger acting out the gesture until the first touch.
  void _hint(Canvas c, Mechanic m) {
    final t = (s.time % 1.8) / 1.8;
    final e = Curves.easeInOut.transform(t);
    var p = const Offset(540, 760);
    var press = 1.0;
    switch (m) {
      case Rub(:final coverage):
        final base = coverage.pick(3);
        p = base + Offset(sin(s.time * 4) * 110, cos(s.time * 2) * 40);
      case Peel():
        p = Offset(540, 1080 - 620 * e);
      case Place():
        p = Offset.lerp(Place.tray, m.next?.def.at ?? Place.tray, e)!;
      case Pluck(:final spots):
        p = spots.first.def.at + Offset(110, -130) * e;
      case Squeeze(:final spots):
        p = spots.first.def.at;
        press = .8 + .2 * cos(s.time * 5);
    }
    c.drawCircle(p, 66 * press, Paint()..color = plum.withValues(alpha: .28));
    c.drawCircle(p, 54 * press, Paint()..color = Colors.white.withValues(alpha: .88));
    c.drawCircle(
      p,
      54 * press,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 7
        ..color = terracotta,
    );
  }
}

/// A finished or untouched close-up, used by the before/after slider.
class StillStage extends StatelessWidget {
  const StillStage({super.key, required this.level, required this.stage, required this.after});
  final Level level;
  final String stage;
  final bool after;

  @override
  Widget build(BuildContext context) {
    final l = level;
    Widget img(String p) => Positioned.fill(child: Image.asset('assets/art/$p.webp', fit: BoxFit.fill, excludeFromSemantics: true));
    return ClipRect(
      child: FittedBox(
        fit: BoxFit.cover,
        child: SizedBox(
          width: canvasW,
          height: canvasH,
          child: Stack(
            children: [
              img('client/${l.client}/$stage'),
              for (final q in data.layersAt(l, after ? l.steps.length : 0, stage)) img('layer/$q'),
              for (final s in data.stepsOf(l).where((s) => s.stage == stage && s.spots != null && (s.mechanic == 'place') == after))
                for (final q in data.spots[s.spots]!)
                  Positioned(
                    left: q.at.dx - 120 * q.scale,
                    top: q.at.dy - 120 * q.scale,
                    width: 240 * q.scale,
                    height: 240 * q.scale,
                    child: Transform.rotate(angle: q.rot * pi / 180, child: Image.asset('assets/art/sprite/${q.sprite}.webp', excludeFromSemantics: true)),
                  ),
            ],
          ),
        ),
      ),
    );
  }
}
