import 'package:flutter/material.dart';

import '../app.dart';
import '../text.dart';
import '../widgets/portrait.dart';
import '../widgets/ui.dart';
import 'home.dart';
import 'level.dart';

class LevelsScreen extends StatefulWidget {
  const LevelsScreen({super.key});
  @override
  State<LevelsScreen> createState() => _LevelsScreenState();
}

class _LevelsScreenState extends State<LevelsScreen> {
  ScrollController? _scroll;

  @override
  void dispose() {
    _scroll?.dispose();
    super.dispose();
  }

  Future<void> _open(int id) async {
    final s = progress.session;
    if (s != null && s.level != id) {
      final ok = await confirm(
        context,
        title: 'Leave client ${s.level}?',
        body: 'You are part way through another makeover. Starting this one clears that visit. Your stars, coins and items stay.',
        yes: 'Start client $id',
        no: 'Keep my place',
      );
      if (!ok || !mounted) return;
      progress.update(() => progress.session = null);
    }
    if (mounted) open(context, LevelScreen(level: data.levels[id - 1]));
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    body: SafeArea(
      bottom: false,
      child: ListenableBuilder(
        listenable: progress,
        builder: (context, _) => Column(
          children: [
            Narrow(
              width: 900,
              child: TopBar(
                'Clients',
                trailing: Row(
                  children: [
                    const Icon(Icons.star_rounded, color: gold),
                    const SizedBox(width: 4),
                    Text(
                      '${progress.totalStars}/${data.levels.length * 3}',
                      semanticsLabel: '${progress.totalStars} of ${data.levels.length * 3} stars',
                      style: Theme.of(context).textTheme.labelLarge,
                    ),
                  ],
                ),
              ),
            ),
            Expanded(
              child: LayoutBuilder(
                builder: (context, box) {
                  final w = box.maxWidth.clamp(0, 900) - 32;
                  final cols = (w / 200).floor().clamp(2, 4);
                  final h = (w - 14 * (cols - 1)) / cols * 1.36;
                  _scroll ??= ScrollController(initialScrollOffset: (((progress.reached - 1) ~/ cols - 1).clamp(0, 99) * (h + 14)).toDouble());
                  return Narrow(
                    width: 900,
                    child: GridView.builder(
                      controller: _scroll,
                      padding: EdgeInsets.fromLTRB(16, 8, 16, 24 + MediaQuery.paddingOf(context).bottom),
                      gridDelegate: SliverGridDelegateWithFixedCrossAxisCount(crossAxisCount: cols, mainAxisSpacing: 14, crossAxisSpacing: 14, mainAxisExtent: h),
                      itemCount: data.levels.length,
                      itemBuilder: (context, i) => _card(context, i + 1),
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    ),
  );

  Widget _card(BuildContext context, int id) {
    final l = data.levels[id - 1], isOpen = progress.isOpen(id), stars = progress.stars[id] ?? 0;
    final current = id == progress.reached && stars == 0;
    final name = clientText[l.client]!;
    final t = Theme.of(context).textTheme;
    return Press(
      label: isOpen ? 'Client $id, $name, $stars of 3 stars' : 'Client $id, locked',
      onTap: isOpen ? () => _open(id) : null,
      child: Container(
        clipBehavior: Clip.antiAlias,
        foregroundDecoration: BoxDecoration(
          borderRadius: BorderRadius.circular(22),
          border: Border.all(color: current ? terracotta : sand, width: current ? 3 : 1.5),
        ),
        decoration: BoxDecoration(color: paper, borderRadius: BorderRadius.circular(22)),
        child: Column(
          children: [
            Expanded(
              child: isOpen
                  ? SizedBox.expand(child: beforePortrait(l, width: 360, background: const ['salon', 'studio', 'garden', 'beach'][id % 4]))
                  : Container(
                      color: sand.withValues(alpha: .6),
                      alignment: Alignment.center,
                      child: Icon(Icons.lock_rounded, size: 34, color: plum.withValues(alpha: .55)),
                    ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(12, 8, 10, 10),
              child: Row(
                children: [
                  Expanded(
                    child: Text(isOpen ? '$id. $name' : '$id', maxLines: 1, overflow: TextOverflow.ellipsis, style: t.titleMedium!.copyWith(fontSize: 15)),
                  ),
                  if (isOpen) Stars(stars, size: 17),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
