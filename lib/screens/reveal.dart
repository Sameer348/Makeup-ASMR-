import 'package:flutter/material.dart';

import '../app.dart';
import '../models.dart';
import '../text.dart';
import '../widgets/portrait.dart';
import '../widgets/stage.dart';
import '../widgets/ui.dart';
import 'level.dart';

class RevealScreen extends StatefulWidget {
  const RevealScreen({super.key, required this.level, required this.look, required this.stars, required this.coins, required this.bonus});
  final Level level;
  final Look look;
  final int stars, coins, bonus;
  @override
  State<RevealScreen> createState() => _RevealScreenState();
}

class _RevealScreenState extends State<RevealScreen> with SingleTickerProviderStateMixin {
  late final AnimationController _wipe = AnimationController(vsync: this, duration: const Duration(milliseconds: 1500));
  double _split = 1; // share of the picture that shows "before"
  String _view = 'portrait';
  Level get level => widget.level;
  late final views = [
    'portrait',
    for (final s in const ['ear', 'teeth', 'feet'])
      if (data.stepsOf(level).any((q) => q.stage == s)) s,
  ];

  @override
  void initState() {
    super.initState();
    _wipe.addListener(() => setState(() => _split = 1 - const Cubic(.77, 0, .175, 1).transform(_wipe.value) * .92));
    WidgetsBinding.instance.addPostFrameCallback((_) async {
      await Future<void>.delayed(const Duration(milliseconds: 500));
      if (!mounted) return;
      sound.play('reveal');
      sound.thud();
      calm(context) ? setState(() => _split = .08) : _wipe.forward();
    });
  }

  @override
  void dispose() {
    _wipe.dispose();
    super.dispose();
  }

  void _drag(double x, double w) {
    _wipe.stop();
    setState(() => _split = (x / w).clamp(.02, .98));
  }

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final last = level.id == data.levels.length;
    final face = _view == 'portrait';
    return Column(
      children: [
        Expanded(
          child: LayoutBuilder(
            builder: (context, box) => Semantics(
              slider: true,
              label: 'Before and after',
              value: '${(100 - _split * 100).round()} percent after',
              increasedValue: 'more after',
              decreasedValue: 'more before',
              onIncrease: () => _drag((_split - .2) * box.maxWidth, box.maxWidth),
              onDecrease: () => _drag((_split + .2) * box.maxWidth, box.maxWidth),
              child: GestureDetector(
                behavior: HitTestBehavior.opaque,
                excludeFromSemantics: true,
                onHorizontalDragStart: (d) => _drag(d.localPosition.dx, box.maxWidth),
                onHorizontalDragUpdate: (d) => _drag(d.localPosition.dx, box.maxWidth),
                onTapDown: (d) => _drag(d.localPosition.dx, box.maxWidth),
                child: ExcludeSemantics(
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      face ? Portrait(client: level.client, look: widget.look, skin: finishedSkin(level)) : StillStage(level: level, stage: _view, after: true),
                      ClipRect(
                        clipper: _Left(_split),
                        child: face ? beforePortrait(level) : StillStage(level: level, stage: _view, after: false),
                      ),
                      Positioned(
                        left: box.maxWidth * _split - 24,
                        top: 0,
                        bottom: 0,
                        width: 48,
                        child: Stack(
                          alignment: Alignment.center,
                          children: [
                            Container(width: 4, color: Colors.white),
                            Container(
                              width: 48,
                              height: 48,
                              decoration: BoxDecoration(
                                color: Colors.white,
                                shape: BoxShape.circle,
                                boxShadow: [BoxShadow(color: plum.withValues(alpha: .3), blurRadius: 12)],
                              ),
                            ),
                            const Row(
                              mainAxisAlignment: MainAxisAlignment.center,
                              children: [
                                Icon(Icons.chevron_left_rounded, size: 22, color: plum),
                                Icon(Icons.chevron_right_rounded, size: 22, color: plum),
                              ],
                            ),
                          ],
                        ),
                      ),
                      SafeArea(
                        bottom: false,
                        child: Padding(
                          padding: const EdgeInsets.all(14),
                          child: Row(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              AnimatedOpacity(opacity: _split > .25 ? 1 : 0, duration: const Duration(milliseconds: 180), child: _tag(context, 'Before')),
                              const Spacer(),
                              AnimatedOpacity(opacity: _split < .75 ? 1 : 0, duration: const Duration(milliseconds: 180), child: _tag(context, 'After')),
                            ],
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        ),
        Container(
          width: double.infinity,
          constraints: BoxConstraints(maxHeight: MediaQuery.sizeOf(context).height * .55),
          decoration: const BoxDecoration(
            color: cream,
            borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
          ),
          child: SafeArea(
            top: false,
            child: SingleChildScrollView(
              child: Narrow(
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(20, 18, 20, 12),
                  child: Column(
                    children: [
                      if (views.length > 1)
                        Padding(
                          padding: const EdgeInsets.only(bottom: 14),
                          child: Wrap(
                            spacing: 8,
                            children: [
                              for (final v in views)
                                ChoiceChip(
                                  label: Text(const {'portrait': 'Look', 'ear': 'Ear', 'teeth': 'Teeth', 'feet': 'Feet'}[v]!),
                                  selected: v == _view,
                                  selectedColor: const Color(0xFFF0CDB9),
                                  backgroundColor: paper,
                                  side: const BorderSide(color: sand),
                                  labelStyle: t.labelLarge!.copyWith(fontSize: 14),
                                  onSelected: (_) => setState(() {
                                    _view = v;
                                    if (_split < .1) _split = .5;
                                  }),
                                ),
                            ],
                          ),
                        ),
                      Text(thanksText[level.id % thanksText.length], textAlign: TextAlign.center, style: t.headlineSmall),
                      const SizedBox(height: 10),
                      Wrap(
                        alignment: WrapAlignment.center,
                        crossAxisAlignment: WrapCrossAlignment.center,
                        spacing: 16,
                        runSpacing: 6,
                        children: [
                          Stars(widget.stars, size: 40),
                          Coins(widget.coins, prefix: '+'),
                        ],
                      ),
                      if (widget.stars < 3)
                        Padding(
                          padding: const EdgeInsets.only(top: 8),
                          child: Text(
                            [
                              if (widget.look.makeupCount < 3) 'Use three kinds of makeup',
                              if (widget.bonus * 2 < level.steps.length) 'Find ${(level.steps.length / 2).ceil()} hidden sparkles',
                            ].join('. '),
                            textAlign: TextAlign.center,
                            style: t.bodyMedium!.copyWith(color: inkSoft),
                          ),
                        ),
                      const SizedBox(height: 16),
                      Row(
                        children: [
                          Expanded(flex: 2, child: PillButton('Home', quiet: true, onTap: () => Navigator.of(context).popUntil((r) => r.isFirst))),
                          if (!last) ...[
                            const SizedBox(width: 10),
                            Expanded(
                              flex: 3,
                              child: PillButton(
                                'Next client',
                                onTap: () => Navigator.pushReplacement(context, MaterialPageRoute<void>(builder: (_) => LevelScreen(level: data.levels[level.id]))),
                              ),
                            ),
                          ],
                        ],
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }

  Widget _tag(BuildContext context, String s) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
    decoration: BoxDecoration(color: plum.withValues(alpha: .86), borderRadius: BorderRadius.circular(12)),
    child: Text(s, style: Theme.of(context).textTheme.labelLarge!.copyWith(color: Colors.white, fontSize: 14)),
  );
}

class _Left extends CustomClipper<Rect> {
  _Left(this.f);
  final double f;
  @override
  Rect getClip(Size s) => Rect.fromLTWH(0, 0, s.width * f, s.height);
  @override
  bool shouldReclip(_Left o) => o.f != f;
}
