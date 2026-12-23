import 'package:flutter/material.dart';

import '../app.dart';
import '../widgets/ui.dart';

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    Widget toggle(String title, bool value, void Function(bool) set, {String? sub}) => SwitchListTile(
      contentPadding: const EdgeInsets.symmetric(horizontal: 20, vertical: 2),
      title: Text(title, style: t.titleMedium),
      subtitle: sub == null ? null : Text(sub, style: t.bodyMedium!.copyWith(color: inkSoft)),
      value: value,
      onChanged: (v) => progress.update(() => set(v)),
    );
    return Scaffold(
      body: SafeArea(
        child: ListenableBuilder(
          listenable: progress,
          builder: (context, _) => Narrow(
            child: ListView(
              children: [
                const TopBar('Settings'),
                toggle('Music', progress.music, (v) => progress.music = v),
                toggle('Sound effects', progress.sfx, (v) => progress.sfx = v),
                toggle('Vibration', progress.haptics, (v) => progress.haptics = v),
                toggle('Hints', progress.hints, (v) => progress.hints = v, sub: 'Show how each new tool moves'),
                const Divider(color: sand, height: 28, indent: 20, endIndent: 20),
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 20),
                  child: Text('Your privacy', style: t.titleMedium),
                ),
                Padding(
                  padding: const EdgeInsets.fromLTRB(20, 4, 20, 18),
                  child: Text('Velvet Glow collects no data, shows no ads and works offline. Your progress stays on this device.', style: t.bodyMedium!.copyWith(color: inkSoft)),
                ),
                Padding(
                  padding: const EdgeInsets.symmetric(horizontal: 20),
                  child: PillButton(
                    'Licences',
                    quiet: true,
                    onTap: () => showLicensePage(context: context, applicationName: 'Velvet Glow'),
                  ),
                ),
                const SizedBox(height: 10),
                Padding(
                  padding: const EdgeInsets.fromLTRB(20, 0, 20, 24),
                  child: PillButton(
                    'Reset progress',
                    quiet: true,
                    icon: Icons.restart_alt_rounded,
                    onTap: () async {
                      if (await confirm(
                        context,
                        title: 'Reset all progress?',
                        body: 'This erases your ${progress.totalStars} stars, ${progress.coins} coins and every unlocked item. It cannot be undone.',
                        yes: 'Erase everything',
                        no: 'Keep my progress',
                      )) {
                        progress.reset();
                      }
                    },
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
