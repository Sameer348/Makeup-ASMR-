import 'package:flutter/material.dart';

import '../app.dart';

/// Anything tappable: dips on press, clicks, and is announced as a button.
class Press extends StatefulWidget {
  const Press({super.key, required this.child, required this.onTap, this.label, this.selected, this.soundName = 'tap'});
  final Widget child;
  final VoidCallback? onTap;
  final String? label;
  final bool? selected;
  final String? soundName;
  @override
  State<Press> createState() => _PressState();
}

class _PressState extends State<Press> {
  bool _down = false;
  void _set(bool v) => mounted ? setState(() => _down = v) : null;

  void _tap() {
    if (widget.soundName != null) sound.play(widget.soundName!);
    sound.tick();
    widget.onTap!();
  }

  @override
  Widget build(BuildContext context) {
    final on = widget.onTap != null;
    return Semantics(
      container: true,
      button: true,
      enabled: on,
      selected: widget.selected,
      label: widget.label,
      excludeSemantics: widget.label != null,
      onTap: on ? _tap : null,
      child: GestureDetector(
        behavior: HitTestBehavior.opaque,
        excludeFromSemantics: true,
        onTapDown: on ? (_) => _set(true) : null,
        onTapCancel: () => _set(false),
        onTapUp: (_) => _set(false),
        onTap: on ? _tap : null,
        child: AnimatedScale(scale: _down && !calm(context) ? .96 : 1, duration: const Duration(milliseconds: 140), curve: easeOut, child: widget.child),
      ),
    );
  }
}

class PillButton extends StatelessWidget {
  const PillButton(this.text, {super.key, required this.onTap, this.icon, this.quiet = false});
  final String text;
  final VoidCallback? onTap;
  final IconData? icon;
  final bool quiet;
  @override
  Widget build(BuildContext context) {
    final fg = quiet ? plum : Colors.white;
    return Opacity(
      opacity: onTap == null ? .45 : 1,
      child: Press(
        onTap: onTap,
        label: text,
        child: Container(
          constraints: const BoxConstraints(minHeight: 56),
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
          decoration: BoxDecoration(
            color: quiet ? paper : terracotta,
            borderRadius: BorderRadius.circular(18),
            border: quiet ? Border.all(color: sand, width: 1.5) : null,
            boxShadow: quiet ? null : [BoxShadow(color: plum.withValues(alpha: .22), blurRadius: 14, offset: const Offset(0, 6))],
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              if (icon != null) ...[Icon(icon, color: fg, size: 22), const SizedBox(width: 8)],
              Flexible(
                child: Text(
                  text,
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.labelLarge!.copyWith(color: fg),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class RoundButton extends StatelessWidget {
  const RoundButton(this.icon, this.label, {super.key, required this.onTap});
  final IconData icon;
  final String label;
  final VoidCallback? onTap;
  @override
  Widget build(BuildContext context) => Press(
    onTap: onTap,
    label: label,
    child: Container(
      width: 48,
      height: 48,
      decoration: BoxDecoration(
        color: paper.withValues(alpha: .94),
        shape: BoxShape.circle,
        boxShadow: [BoxShadow(color: plum.withValues(alpha: .16), blurRadius: 10, offset: const Offset(0, 3))],
      ),
      child: Icon(icon, color: plum, size: 24),
    ),
  );
}

class Coins extends StatelessWidget {
  const Coins(this.n, {super.key, this.prefix = ''});
  final int n;
  final String prefix;
  @override
  Widget build(BuildContext context) => Semantics(
    label: '$prefix$n coins',
    excludeSemantics: true,
    child: Container(
      constraints: const BoxConstraints(minHeight: 40),
      padding: const EdgeInsets.fromLTRB(8, 6, 14, 6),
      decoration: BoxDecoration(color: paper.withValues(alpha: .94), borderRadius: BorderRadius.circular(20)),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          const CoinDot(size: 24),
          const SizedBox(width: 7),
          Text('$prefix$n', style: Theme.of(context).textTheme.labelLarge!.copyWith(fontFeatures: const [FontFeature.tabularFigures()])),
        ],
      ),
    ),
  );
}

class CoinDot extends StatelessWidget {
  const CoinDot({super.key, this.size = 16});
  final double size;
  @override
  Widget build(BuildContext context) => Container(
    width: size,
    height: size,
    decoration: BoxDecoration(
      shape: BoxShape.circle,
      gradient: const LinearGradient(begin: Alignment.topLeft, end: Alignment.bottomRight, colors: [Color(0xFFFFE9AE), gold, Color(0xFF9A6420)]),
      border: Border.all(color: const Color(0xFF9A6420), width: size / 20),
    ),
    child: Icon(Icons.spa_rounded, size: size * .6, color: const Color(0xFF7A4A12)),
  );
}

class Stars extends StatelessWidget {
  const Stars(this.n, {super.key, this.size = 18});
  final int n;
  final double size;
  @override
  Widget build(BuildContext context) => Semantics(
    label: '$n of 3 stars',
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [for (var i = 0; i < 3; i++) Icon(i < n ? Icons.star_rounded : Icons.star_outline_rounded, size: size, color: i < n ? gold : const Color(0xFFB79E8D))],
    ),
  );
}

class TopBar extends StatelessWidget {
  const TopBar(this.title, {super.key, this.trailing});
  final String title;
  final Widget? trailing;
  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.fromLTRB(16, 8, 16, 8),
    child: Row(
      children: [
        RoundButton(Icons.arrow_back_rounded, 'Back', onTap: () => Navigator.maybePop(context)),
        const SizedBox(width: 14),
        Expanded(
          child: Semantics(header: true, child: Text(title, style: Theme.of(context).textTheme.headlineSmall)),
        ),
        ?trailing,
      ],
    ),
  );
}

/// Centres content on tablets.
class Narrow extends StatelessWidget {
  const Narrow({super.key, required this.child, this.width = 620});
  final Widget child;
  final double width;
  @override
  Widget build(BuildContext context) => Align(
    alignment: Alignment.topCenter,
    heightFactor: 1,
    child: ConstrainedBox(
      constraints: BoxConstraints(maxWidth: width),
      child: child,
    ),
  );
}

Future<bool> confirm(BuildContext context, {required String title, required String body, required String yes, String no = 'Cancel'}) async =>
    await showModalBottomSheet<bool>(
      context: context,
      backgroundColor: cream,
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(28))),
      isScrollControlled: true,
      builder: (c) => SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(24, 26, 24, 16),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(title, style: Theme.of(c).textTheme.headlineSmall),
              const SizedBox(height: 8),
              Text(body),
              const SizedBox(height: 22),
              PillButton(yes, onTap: () => Navigator.pop(c, true)),
              const SizedBox(height: 10),
              PillButton(no, quiet: true, onTap: () => Navigator.pop(c, false)),
            ],
          ),
        ),
      ),
    ) ??
    false;

/// Controls floating along the top edge of a picture.
class Overhead extends StatelessWidget {
  const Overhead({super.key, required this.children});
  final List<Widget> children;
  @override
  Widget build(BuildContext context) => Align(
    alignment: Alignment.topCenter,
    child: SafeArea(
      bottom: false,
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: children),
      ),
    ),
  );
}
