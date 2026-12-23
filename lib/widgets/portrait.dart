import 'dart:math';

import 'package:flutter/material.dart';

import '../app.dart';
import '../models.dart';

/// A client from the chest up, built from aligned full-canvas layers.
class Portrait extends StatelessWidget {
  const Portrait({super.key, required this.client, required this.look, this.skin = const [], this.spots = const [], this.width = 1080, this.crop, this.paintOver = const {}});
  final String client;
  final Look look;

  /// Extra skin layers (problems before treatment, glow after).
  final List<String> skin;
  final List<String> spots;

  /// Decode width in pixels; small thumbnails should not decode full layers.
  final int width;

  /// Stage crop, or null for the whole portrait.
  final String? crop;

  /// Replaces a makeup layer while it is being painted on.
  final Map<String, Widget> paintOver;

  @override
  Widget build(BuildContext context) {
    final it = look.items;
    final hair = data.clients[client]!;
    Color? colorOf(String cat) => data.catalog[cat]!.where((i) => i.id == it[cat]).firstOrNull?.color;

    Widget img(String p, {Color? tint}) => Positioned.fill(
      child: Image.asset(
        'assets/art/$p.webp',
        fit: BoxFit.fill,
        cacheWidth: width,
        gaplessPlayback: true,
        color: tint,
        colorBlendMode: tint == null ? null : BlendMode.modulate,
        excludeFromSemantics: true,
      ),
    );
    Widget makeup(String cat, String layer) =>
        paintOver.containsKey(cat) ? Positioned.fill(child: paintOver[cat]!) : img('client/$client/$layer', tint: colorOf(cat)!.withValues(alpha: look.strengthOf(cat)));

    final layers = <Widget>[
      if (it['background'] != null) img('background/${it['background']}'),
      img('hair/${it['hair']}_back', tint: hair),
      img('client/$client/portrait'),
      for (final s in skin) img('layer/${s}_portrait'),
      for (final s in spots) ..._spots(s),
      if (it['shadow'] != null) ...[makeup('shadow', 'shadow'), img('client/$client/lashbase')],
      if (it['blush'] != null) makeup('blush', 'blush'),
      if (it['liner'] != null) img('client/$client/liner_${it['liner']}'),
      if (it['lashes'] != null) img('client/$client/lashes_${it['lashes']}'),
      if (it['lipstick'] != null) makeup('lipstick', 'lip'),
      img('outfit/${it['outfit']}'),
      if (it['necklace'] != null) img('accessory/${it['necklace']}'),
      img('hair/${it['hair']}_front', tint: hair),
      if (it['headwear'] != null) img('accessory/${it['headwear']}'),
      if (it['earrings'] != null) img('accessory/${it['earrings']}'),
      if (it['glasses'] != null) img('accessory/${it['glasses']}'),
    ];
    final c = data.crops[crop ?? 'portrait']!;
    final k = canvasW / c[2];
    return RepaintBoundary(
      child: ClipRect(
        child: FittedBox(
          fit: BoxFit.cover,
          alignment: Alignment.topCenter,
          child: SizedBox(
            width: canvasW,
            height: canvasH,
            child: Transform(
              transform: Matrix4.diagonal3Values(k, k, 1)..setTranslationRaw(-c[0] * k, -c[1] * k, 0),
              child: Stack(children: layers),
            ),
          ),
        ),
      ),
    );
  }

  /// Target sprites are stored in stage units; map them back onto the portrait.
  Iterable<Widget> _spots(String key) {
    final stage = data.steps.values.firstWhere((s) => s.spots == key).stage;
    final c = data.crops[stage]!;
    final k = c[2] / canvasW;
    return data.spots[key]!.map((s) {
      final size = 240 * s.scale * k;
      return Positioned(
        left: c[0] + s.at.dx * k - size / 2,
        top: c[1] + s.at.dy * k - size / 2,
        width: size,
        height: size,
        child: Transform.flip(
          flipX: s.flip,
          child: Transform.rotate(angle: s.rot * pi / 180, child: Image.asset('assets/art/sprite/${s.sprite}.webp', excludeFromSemantics: true)),
        ),
      );
    });
  }
}

/// How the client looks when they walk in.
Portrait beforePortrait(Level l, {int width = 1080, String background = 'salon'}) {
  final all = data.stepsOf(l).where((s) => data.crops.containsKey(s.stage)).toList();
  return Portrait(
    client: l.client,
    width: width,
    look: Look(items: {'hair': l.hair, 'outfit': 'tee', 'background': background}),
    skin: [
      for (final st in const ['face', 'eyes', 'lips']) ...data.layersAt(l, 0, st),
    ],
    spots: [for (final s in all) ?s.spots],
  );
}

/// Skin layers that stay after treatment. Steam droplets dry off before makeup.
List<String> finishedSkin(Level l) => [
  for (final st in const ['face', 'eyes', 'lips']) ...data.layersAt(l, l.steps.length, st).where((q) => q != 'dew'),
];
