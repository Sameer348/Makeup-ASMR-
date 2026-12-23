import 'package:flutter/material.dart';

import '../app.dart';
import '../models.dart';
import '../services/progress.dart';
import '../text.dart';
import '../widgets/portrait.dart';
import '../widgets/stage.dart';
import '../widgets/ui.dart';
import 'reveal.dart';
import 'studio.dart';

/// One client visit: intro, treatment steps, makeup, dress up, reveal.
class LevelScreen extends StatefulWidget {
  const LevelScreen({super.key, required this.level});
  final Level level;
  @override
  State<LevelScreen> createState() => _LevelScreenState();
}

class _LevelScreenState extends State<LevelScreen> {
  late final Level level = widget.level;
  late final Session session;
  final art = ArtCache();
  GlobalKey<TreatStageState> _stage = GlobalKey();
  double _progress = 0;
  Object? _error;
  String? _ready; // stage whose art is loaded
  (int, int)? _result;

  @override
  void initState() {
    super.initState();
    final saved = progress.session;
    session = saved != null && saved.level == level.id ? saved : Session(level.id, look: Look(items: {'hair': level.hair, 'outfit': 'tee', 'background': 'salon'}));
    if (session.phase == Phase.treat) _load();
  }

  @override
  void dispose() {
    art.dispose();
    // Full-size layers of this client are not needed on the next screen.
    PaintingBinding.instance.imageCache.clear();
    super.dispose();
  }

  void _save(VoidCallback change) {
    setState(change);
    progress.update(() => progress.session = session);
  }

  Future<void> _load() async {
    final stage = data.steps[level.steps[session.step]]!.stage;
    if (_ready == stage) return;
    try {
      await art.load(ArtCache.forStage(level, stage));
      if (mounted) {
        setState(() {
          _ready = stage;
          _error = null;
        });
      }
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  void _stepDone() {
    if (!mounted) return;
    final id = level.steps[session.step];
    _progress = 0;
    _stage = GlobalKey(); // fresh tool state for the next step
    _save(() {
      progress.hintsSeen.add(data.steps[id]!.mechanic);
      if (session.step + 1 < level.steps.length) {
        session.step++;
      } else {
        session.phase = Phase.makeup;
      }
    });
    if (session.phase == Phase.treat) _load();
  }

  void _finish() {
    if (_result != null) return;
    setState(() => _result = progress.complete(session));
  }

  @override
  Widget build(BuildContext context) {
    final Widget page;
    if (_result case (final stars, final coins)) {
      page = RevealScreen(level: level, look: session.look, stars: stars, coins: coins, bonus: session.bonus);
    } else {
      page = switch (session.phase) {
        Phase.intro => _intro(context),
        Phase.treat => _treat(context),
        Phase.makeup => Studio(
          key: const ValueKey('makeup'),
          client: level.client,
          look: session.look,
          skin: finishedSkin(level),
          cats: makeupCats,
          action: 'Next: dress up',
          onChanged: () => _save(() {}),
          onAction: () => _save(() => session.phase = Phase.dress),
        ),
        Phase.dress => Studio(
          key: const ValueKey('dress'),
          client: level.client,
          look: session.look,
          skin: finishedSkin(level),
          cats: dressCats,
          action: 'Reveal',
          onChanged: () => _save(() {}),
          onBack: () => _save(() => session.phase = Phase.makeup),
          onAction: _finish,
        ),
      };
    }
    return Scaffold(
      body: AnimatedSwitcher(
        duration: Duration(milliseconds: calm(context) ? 150 : 320),
        switchInCurve: easeOut,
        child: KeyedSubtree(key: ValueKey(_result != null ? 'done' : session.phase.name), child: page),
      ),
    );
  }

  Widget _intro(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final (problem, wish) = levelText[level.id - 1];
    final stages = {for (final s in data.stepsOf(level)) s.stage};
    return Stack(
      fit: StackFit.expand,
      children: [
        Positioned.fill(
          bottom: MediaQuery.sizeOf(context).height * .16,
          child: ExcludeSemantics(child: beforePortrait(level)),
        ),
        SafeArea(
          child: Align(
            alignment: Alignment.topLeft,
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: RoundButton(Icons.arrow_back_rounded, 'Back', onTap: () => Navigator.maybePop(context)),
            ),
          ),
        ),
        Align(
          alignment: Alignment.bottomCenter,
          child: Container(
            constraints: BoxConstraints(maxWidth: 620, maxHeight: MediaQuery.sizeOf(context).height * .6),
            decoration: const BoxDecoration(
              color: cream,
              borderRadius: BorderRadius.vertical(top: Radius.circular(32)),
            ),
            child: SafeArea(
              top: false,
              child: SingleChildScrollView(
                padding: const EdgeInsets.fromLTRB(24, 24, 24, 14),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Semantics(header: true, child: Text(clientText[level.client]!, style: t.headlineSmall)),
                    const SizedBox(height: 12),
                    _bubble(context, problem),
                    const SizedBox(height: 8),
                    _bubble(context, wish),
                    const SizedBox(height: 14),
                    Text('${level.steps.length} steps: ${stages.join(', ')}', style: t.bodyMedium!.copyWith(color: inkSoft)),
                    const SizedBox(height: 14),
                    SizedBox(
                      width: double.infinity,
                      child: PillButton(
                        'Start',
                        onTap: () {
                          _save(() => session.phase = Phase.treat);
                          _load();
                        },
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }

  Widget _bubble(BuildContext context, String text) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
    decoration: const BoxDecoration(
      color: Color(0xFFF3E0CF),
      borderRadius: BorderRadius.only(topLeft: Radius.circular(6), topRight: Radius.circular(18), bottomLeft: Radius.circular(18), bottomRight: Radius.circular(18)),
    ),
    child: Text(text, style: Theme.of(context).textTheme.titleMedium),
  );

  Widget _treat(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final step = data.steps[level.steps[session.step]]!;
    final (title, hint) = stepText[step.id]!;
    return ColoredBox(
      color: const Color(0xFFE9CDB6),
      child: Column(
        children: [
          Expanded(
            child: Stack(
              fit: StackFit.expand,
              children: [
                if (_error != null)
                  Center(
                    child: Padding(
                      padding: const EdgeInsets.all(32),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Text('This picture did not open. Try again.', textAlign: TextAlign.center),
                          const SizedBox(height: 14),
                          PillButton('Try again', onTap: _load),
                        ],
                      ),
                    ),
                  )
                else if (_ready == step.stage)
                  TreatStage(
                    key: _stage,
                    level: level,
                    index: session.step,
                    art: art,
                    showHint: progress.hints && !progress.hintsSeen.contains(step.mechanic),
                    onProgress: (p) => setState(() => _progress = p),
                    onDone: _stepDone,
                    onBonus: () => _save(() => session.bonus++),
                  )
                else
                  const Center(child: CircularProgressIndicator(color: terracotta)),
                Overhead(
                  children: [
                    RoundButton(Icons.close_rounded, 'Leave, your place is saved', onTap: () => Navigator.maybePop(context)),

                    Semantics(
                      label: 'Sparkles found: ${session.bonus}',
                      excludeSemantics: true,
                      child: Container(
                        height: 40,
                        padding: const EdgeInsets.symmetric(horizontal: 12),
                        decoration: BoxDecoration(color: paper.withValues(alpha: .94), borderRadius: BorderRadius.circular(20)),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            const Icon(Icons.auto_awesome_rounded, size: 18, color: Color(0xFFB9791F)),
                            const SizedBox(width: 6),
                            Text('${session.bonus}', style: t.labelLarge),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
          Container(
            width: double.infinity,
            decoration: const BoxDecoration(
              color: cream,
              borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
            ),
            child: SafeArea(
              top: false,
              child: Narrow(
                child: Padding(
                  padding: const EdgeInsets.fromLTRB(20, 16, 16, 12),
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Semantics(
                        label: 'Step ${session.step + 1} of ${level.steps.length}, ${(_progress * 100).round()} percent',
                        child: Row(
                          children: [
                            for (var i = 0; i < level.steps.length; i++)
                              Expanded(
                                child: Container(
                                  height: 8,
                                  margin: const EdgeInsets.symmetric(horizontal: 2),
                                  clipBehavior: Clip.antiAlias,
                                  decoration: BoxDecoration(color: sand, borderRadius: BorderRadius.circular(4)),
                                  child: FractionallySizedBox(
                                    alignment: Alignment.centerLeft,
                                    widthFactor: i < session.step ? 1 : (i == session.step ? _progress.clamp(0, 1) : 0),
                                    child: const ColoredBox(color: terracotta),
                                  ),
                                ),
                              ),
                          ],
                        ),
                      ),
                      const SizedBox(height: 14),
                      Row(
                        children: [
                          Expanded(
                            child: Semantics(
                              liveRegion: true,
                              label: '$title. $hint',
                              excludeSemantics: true,
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text(title, style: t.headlineSmall!.copyWith(fontSize: 21)),
                                  const SizedBox(height: 2),
                                  Text(hint, style: t.bodyMedium!.copyWith(color: inkSoft)),
                                ],
                              ),
                            ),
                          ),
                          const SizedBox(width: 10),
                          Press(
                            label: 'Finish this step',
                            onTap: () => _stage.currentState?.finishForMe(),
                            child: Container(
                              constraints: const BoxConstraints(minHeight: 48),
                              padding: const EdgeInsets.symmetric(horizontal: 14),
                              alignment: Alignment.center,
                              decoration: BoxDecoration(
                                color: paper,
                                borderRadius: BorderRadius.circular(16),
                                border: Border.all(color: sand, width: 1.5),
                              ),
                              child: Row(
                                mainAxisSize: MainAxisSize.min,
                                children: [
                                  const Icon(Icons.auto_fix_high_rounded, size: 20, color: terracotta),
                                  const SizedBox(width: 6),
                                  Text('Finish', style: t.labelLarge!.copyWith(fontSize: 14)),
                                ],
                              ),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
