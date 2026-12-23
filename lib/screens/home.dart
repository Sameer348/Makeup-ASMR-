import 'package:flutter/material.dart';

import '../app.dart';
import '../models.dart';
import '../widgets/portrait.dart';
import '../widgets/ui.dart';
import 'collection.dart';
import 'level.dart';
import 'levels.dart';
import 'settings.dart';
import 'studio.dart';

final _cover = Look(
  items: {'hair': 'waves', 'outfit': 'kurta', 'background': 'salon', 'earrings': 'jhumka', 'lipstick': 'berry', 'shadow': 'copper', 'blush': 'rose', 'liner': 'wing', 'lashes': 'doll'},
  strength: {'blush': .6},
);

Future<void> open(BuildContext c, Widget page) => Navigator.push(c, MaterialPageRoute<void>(builder: (_) => page));

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  void _play(BuildContext context) {
    final s = progress.session;
    final next = s?.level ?? progress.reached;
    open(context, LevelScreen(level: data.levels[next - 1]));
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    body: ListenableBuilder(
      listenable: progress,
      builder: (context, _) {
        final t = Theme.of(context).textTheme;
        return LayoutBuilder(
          builder: (context, box) => Stack(
            fit: StackFit.expand,
            children: [
              Positioned(
                top: 0,
                left: 0,
                right: 0,
                height: box.maxHeight * .74,
                child: ExcludeSemantics(
                  child: Portrait(client: 'zoya', look: _cover, crop: null),
                ),
              ),
              Positioned(
                left: 0,
                right: 0,
                bottom: 0,
                child: Container(
                  constraints: BoxConstraints(maxHeight: box.maxHeight * .72),
                  decoration: BoxDecoration(
                    color: cream,
                    borderRadius: const BorderRadius.vertical(top: Radius.circular(34)),
                    boxShadow: [BoxShadow(color: plum.withValues(alpha: .25), blurRadius: 30)],
                  ),
                  child: SafeArea(
                    top: false,
                    child: Narrow(
                      width: 560,
                      child: SingleChildScrollView(
                        padding: const EdgeInsets.fromLTRB(24, 26, 24, 14),
                        child: Column(
                          mainAxisSize: MainAxisSize.min,
                          crossAxisAlignment: CrossAxisAlignment.stretch,
                          children: [
                            Semantics(header: true, child: Text('Velvet Glow', style: t.displaySmall)),
                            const SizedBox(height: 4),
                            Text('Take your time. Your next client is waiting.', style: t.bodyMedium!.copyWith(color: inkSoft)),
                            const SizedBox(height: 20),
                            PillButton(
                              progress.session != null ? 'Continue client ${progress.session!.level}' : (progress.stars.isEmpty ? 'Play' : 'Play client ${progress.reached}'),
                              icon: Icons.play_arrow_rounded,
                              onTap: () => _play(context),
                            ),
                            const SizedBox(height: 10),
                            Row(
                              children: [
                                _tile(context, Icons.groups_rounded, 'Clients', const LevelsScreen()),
                                const SizedBox(width: 10),
                                _tile(context, Icons.brush_rounded, 'Free play', const FreePlayScreen()),
                                const SizedBox(width: 10),
                                _tile(context, Icons.diamond_rounded, 'Collection', const CollectionScreen()),
                              ],
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
              ),
              Overhead(
                children: [
                  Coins(progress.coins),
                  RoundButton(Icons.tune_rounded, 'Settings', onTap: () => open(context, const SettingsScreen())),
                ],
              ),
            ],
          ),
        );
      },
    ),
  );

  Widget _tile(BuildContext context, IconData icon, String text, Widget page) => Expanded(
    child: Press(
      label: text,
      onTap: () => open(context, page),
      child: Container(
        constraints: const BoxConstraints(minHeight: 76),
        padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 10),
        decoration: BoxDecoration(
          color: paper,
          borderRadius: BorderRadius.circular(18),
          border: Border.all(color: sand, width: 1.5),
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(icon, color: terracotta, size: 24),
            const SizedBox(height: 5),
            FittedBox(
              fit: BoxFit.scaleDown,
              child: Text(text, style: Theme.of(context).textTheme.labelLarge!.copyWith(fontSize: 14)),
            ),
          ],
        ),
      ),
    ),
  );
}
