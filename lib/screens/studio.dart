import 'package:flutter/material.dart';

import '../app.dart';
import '../mechanics.dart';
import '../models.dart';
import '../text.dart';
import '../widgets/portrait.dart';
import '../widgets/stage.dart';
import '../widgets/ui.dart';

const _layerOf = {'lipstick': 'lip', 'shadow': 'shadow', 'blush': 'blush'};
const _thumbOf = {'liner': 'liner_', 'lashes': 'lashes_', 'hair': 'hair_', 'outfit': 'outfit_', 'background': 'bg_'};

/// Portrait with a tray of items below. Used for makeup, dress up and free play.
class Studio extends StatefulWidget {
  const Studio({super.key, required this.client, required this.look, required this.cats, required this.action, required this.onAction, required this.onChanged, this.onBack, this.skin = const []});
  final String client, action;
  final Look look;
  final List<String> cats, skin;
  final VoidCallback onAction, onChanged;
  final VoidCallback? onBack;
  @override
  State<Studio> createState() => _StudioState();
}

class _StudioState extends State<Studio> {
  late String cat = widget.cats.first;

  /// Colour being painted on by hand; null once it covers its area.
  String? painting;
  Look get look => widget.look;

  Future<void> _pick(Item? i) async {
    if (i == null) {
      setState(() {
        look.items.remove(cat);
        painting = null;
      });
      return widget.onChanged();
    }
    if (!progress.owns(cat, i)) {
      final c = cat, name = itemName(i.id);
      if (progress.coins < i.price) {
        ScaffoldMessenger.of(context)
          ..clearSnackBars()
          ..showSnackBar(SnackBar(behavior: SnackBarBehavior.floating, backgroundColor: plum, content: Text('$name costs ${i.price} coins. You have ${progress.coins}. Finish clients to earn more.')));
        return;
      }
      final ok = await confirm(
        context,
        title: 'Unlock $name?',
        body: 'It costs ${i.price} of your ${progress.coins} salon coins, earned by playing. It stays unlocked for every client.',
        yes: 'Unlock',
      );
      if (!ok || !mounted || !progress.buy(c, i)) return;
      sound.play('coin');
    }
    setState(() {
      final first = !look.items.containsKey(cat);
      look.items[cat] = i.id;
      if (_layerOf.containsKey(cat) && first) painting = cat;
    });
    widget.onChanged();
  }

  void _painted() {
    if (painting == null) return;
    sound.play('chime', volume: .6);
    sound.bump();
    setState(() => painting = null);
  }

  void _show(String c) => setState(() {
    painting = null;
    cat = c;
  });

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context).textTheme;
    final p = painting;
    final close = makeupCats.contains(cat);
    return LayoutBuilder(
      builder: (context, box) => Column(
        children: [
          Expanded(
            child: Stack(
              fit: StackFit.expand,
              children: [
                Portrait(
                  client: widget.client,
                  look: look,
                  skin: widget.skin,
                  crop: close ? 'face' : null,
                  paintOver: {
                    ?p: PaintOn(
                      key: ValueKey(p),
                      asset: 'client/${widget.client}/${_layerOf[p]}',
                      coverage: 'makeup_${_layerOf[p]}',
                      color: data.catalog[p]!.firstWhere((i) => i.id == look.items[p]).color!.withValues(alpha: look.strengthOf(p)),
                      onDone: _painted,
                    ),
                  },
                ),
                Overhead(
                  children: [
                    RoundButton(
                      widget.onBack != null ? Icons.arrow_back_rounded : Icons.close_rounded,
                      widget.onBack != null ? 'Back to makeup' : 'Leave, your place is saved',
                      onTap: widget.onBack ?? () => Navigator.maybePop(context),
                    ),

                    ListenableBuilder(listenable: progress, builder: (_, _) => Coins(progress.coins)),
                  ],
                ),
                if (p != null)
                  Align(
                    alignment: Alignment.bottomCenter,
                    child: Container(
                      margin: const EdgeInsets.all(14),
                      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                      decoration: BoxDecoration(color: plum.withValues(alpha: .92), borderRadius: BorderRadius.circular(16)),
                      child: Text(
                        'Brush it on with your finger, or tap to apply',
                        textAlign: TextAlign.center,
                        style: t.bodyMedium!.copyWith(color: Colors.white),
                      ),
                    ),
                  ),
              ],
            ),
          ),
          Container(
            width: double.infinity,
            constraints: BoxConstraints(maxHeight: box.maxHeight * .56),
            decoration: const BoxDecoration(
              color: cream,
              borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
            ),
            child: SafeArea(
              top: false,
              child: SingleChildScrollView(
                child: Narrow(
                  width: 760,
                  child: Column(
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      const SizedBox(height: 8),
                      SizedBox(
                        height: 48,
                        child: ListView(scrollDirection: Axis.horizontal, padding: const EdgeInsets.symmetric(horizontal: 12), children: [for (final c in widget.cats) _tab(context, c)]),
                      ),
                      ListenableBuilder(listenable: progress, builder: (context, _) => _tray(context)),
                      if (look.items[cat] != null && _layerOf.containsKey(cat))
                        Padding(
                          padding: const EdgeInsets.symmetric(horizontal: 20),
                          child: Row(
                            children: [
                              Text('Soft', style: t.labelSmall),
                              Expanded(
                                child: Slider(
                                  value: look.strengthOf(cat),
                                  min: .2,
                                  label: '${(look.strengthOf(cat) * 100).round()}%',
                                  semanticFormatterCallback: (v) => 'Intensity ${(v * 100).round()} percent',
                                  onChanged: (v) => setState(() => look.strength[cat] = v),
                                  onChangeEnd: (_) => widget.onChanged(),
                                ),
                              ),
                              Text('Bold', style: t.labelSmall),
                            ],
                          ),
                        ),
                      Padding(
                        padding: const EdgeInsets.fromLTRB(16, 6, 16, 10),
                        child: SizedBox(
                          width: double.infinity,
                          child: PillButton(widget.action, onTap: widget.onAction),
                        ),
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

  Widget _tab(BuildContext context, String c) {
    final on = c == cat;
    return Press(
      label: catText[c],
      selected: on,
      onTap: () => _show(c),
      child: Container(
        alignment: Alignment.center,
        padding: const EdgeInsets.symmetric(horizontal: 14),
        child: Container(
          padding: const EdgeInsets.symmetric(vertical: 5),
          decoration: BoxDecoration(
            border: Border(bottom: BorderSide(color: on ? terracotta : Colors.transparent, width: 3)),
          ),
          child: Text(catText[c]!, style: Theme.of(context).textTheme.labelLarge!.copyWith(fontSize: 15, color: on ? plum : inkSoft)),
        ),
      ),
    );
  }

  Widget _tray(BuildContext context) {
    final items = data.catalog[cat]!, optional = !requiredCats.contains(cat);
    return SizedBox(
      height: 104,
      child: ListView(
        key: PageStorageKey(cat),
        scrollDirection: Axis.horizontal,
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
        children: [
          if (optional) ItemTile(cat: cat, item: null, selected: look.items[cat] == null, onTap: () => _pick(null)),
          for (final i in items) ItemTile(cat: cat, item: i, selected: look.items[cat] == i.id, onTap: () => _pick(i)),
        ],
      ),
    );
  }
}

class ItemTile extends StatelessWidget {
  const ItemTile({super.key, required this.cat, required this.item, required this.selected, required this.onTap});
  final String cat;
  final Item? item;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final i = item;
    final owned = i == null || progress.owns(cat, i);
    return Press(
      label: i == null ? 'None' : '${itemName(i.id)}${owned ? '' : ', locked, ${i.price} coins'}',
      selected: selected,
      onTap: onTap,
      child: Container(
        width: 76,
        margin: const EdgeInsets.symmetric(horizontal: 4),
        clipBehavior: Clip.antiAlias,
        decoration: BoxDecoration(color: const Color(0xFFF1DFCD), borderRadius: BorderRadius.circular(18)),
        foregroundDecoration: BoxDecoration(
          borderRadius: BorderRadius.circular(18),
          border: Border.all(color: selected ? terracotta : Colors.transparent, width: 3),
        ),
        child: Stack(
          fit: StackFit.expand,
          children: [
            if (i == null)
              const Icon(Icons.block_rounded, color: inkSoft, size: 28)
            else if (i.color case final c?)
              Padding(
                padding: const EdgeInsets.all(12),
                child: DecoratedBox(
                  decoration: BoxDecoration(
                    shape: BoxShape.circle,
                    gradient: RadialGradient(
                      center: const Alignment(-.4, -.5),
                      radius: 1.1,
                      colors: [Color.lerp(c, Colors.white, .45)!, c, Color.lerp(c, Colors.black, .25)!],
                      stops: const [0, .4, 1],
                    ),
                  ),
                ),
              )
            else
              Image.asset('assets/art/thumb/${_thumbOf[cat] ?? 'acc_'}${i.id}.webp', fit: BoxFit.cover, excludeFromSemantics: true),
            if (selected)
              const Positioned(
                top: 6,
                right: 6,
                child: CircleAvatar(
                  radius: 9,
                  backgroundColor: terracotta,
                  child: Icon(Icons.check_rounded, size: 13, color: Colors.white),
                ),
              ),
            if (!owned)
              Align(
                alignment: Alignment.bottomCenter,
                child: Container(
                  width: double.infinity,
                  color: plum.withValues(alpha: .88),
                  padding: const EdgeInsets.symmetric(vertical: 4),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      const Icon(Icons.lock_rounded, size: 11, color: Colors.white),
                      const SizedBox(width: 3),
                      Text('${i.price}', style: Theme.of(context).textTheme.labelSmall!.copyWith(color: Colors.white)),
                    ],
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}

/// A makeup layer revealed by brushing. Lives in portrait coordinates.
class PaintOn extends StatefulWidget {
  const PaintOn({super.key, required this.asset, required this.coverage, required this.color, required this.onDone});
  final String asset, coverage;
  final Color color;
  final VoidCallback onDone;
  @override
  State<PaintOn> createState() => _PaintOnState();
}

class _PaintOnState extends State<PaintOn> {
  static const enough = .8, radius = 34.0;
  final art = ArtCache();
  final mask = StrokeMask();
  final frame = ValueNotifier(0);
  late final cover = Coverage([data.coverage[widget.coverage]!]);
  final fresh = <Segment>[];
  Offset? _last;
  int? _id;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      await art.load([widget.asset]);
      if (mounted) frame.value++;
    } catch (_) {
      if (mounted) widget.onDone(); // never block on a picture that will not open
    }
  }

  @override
  void dispose() {
    sound.work(null, false);
    art.dispose();
    mask.dispose();
    frame.dispose();
    super.dispose();
  }

  void _to(Offset p) {
    fresh.add((_last ?? p, p));
    cover.touch(_last ?? p, p, radius);
    _last = p;
    frame.value++;
    if (cover.progress >= enough) widget.onDone();
  }

  void _end(int id) {
    if (id != _id) return;
    _id = _last = null;
    sound.work(null, false);
  }

  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    label: 'Apply colour',
    onTap: widget.onDone,
    child: GestureDetector(
      behavior: HitTestBehavior.opaque,
      excludeFromSemantics: true,
      onTap: widget.onDone,
      child: Listener(
        behavior: HitTestBehavior.opaque,
        onPointerDown: (e) {
          if (_id != null) return;
          _id = e.pointer;
          _to(e.localPosition);
        },
        onPointerMove: (e) {
          if (e.pointer != _id) return;
          sound.work('cream', true);
          _to(e.localPosition);
        },
        onPointerUp: (e) => _end(e.pointer),
        onPointerCancel: (e) => _end(e.pointer),
        child: CustomPaint(size: Size.infinite, painter: _PaintOnPainter(this, widget.color)),
      ),
    ),
  );
}

class _PaintOnPainter extends CustomPainter {
  _PaintOnPainter(this.s, this.color) : super(repaint: s.frame);
  final _PaintOnState s;
  final Color color;
  @override
  bool shouldRepaint(_PaintOnPainter o) => o.color != color;
  @override
  void paint(Canvas canvas, Size size) {
    final a = s.art[s.widget.asset];
    if (a == null) return;
    s.mask.bake(s.fresh, _PaintOnState.radius);
    drawMasked(canvas, a, StrokeMask(), keep: false, opacity: .28, tint: color); // faint guide
    drawMasked(canvas, a, s.mask, keep: true, tint: color);
  }
}

class FreePlayScreen extends StatefulWidget {
  const FreePlayScreen({super.key});
  @override
  State<FreePlayScreen> createState() => _FreePlayScreenState();
}

class _FreePlayScreenState extends State<FreePlayScreen> {
  String? client;
  Look look = Look();

  @override
  void dispose() {
    PaintingBinding.instance.imageCache.clear();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final c = client;
    if (c != null) {
      return PopScope(
        canPop: false,
        onPopInvokedWithResult: (didPop, _) => didPop ? null : setState(() => client = null),
        child: Scaffold(
          body: Studio(
            key: ObjectKey(look), // a new look also drops any half-painted colour
            client: c,
            look: look,
            cats: const [...makeupCats, ...dressCats],
            action: 'Start a new look',
            onChanged: () {},
            onAction: () => setState(() => look = Look()),
          ),
        ),
      );
    }
    final open = data.clientsUpTo(progress.reached);
    return Scaffold(
      body: SafeArea(
        bottom: false,
        child: Column(
          children: [
            const Narrow(width: 900, child: TopBar('Free play')),
            Expanded(
              child: Narrow(
                width: 900,
                child: GridView.extent(
                  maxCrossAxisExtent: 230,
                  childAspectRatio: .74,
                  mainAxisSpacing: 14,
                  crossAxisSpacing: 14,
                  padding: EdgeInsets.fromLTRB(16, 8, 16, 24 + MediaQuery.paddingOf(context).bottom),
                  children: [
                    for (final id in data.clients.keys)
                      Press(
                        label: open.contains(id) ? clientText[id] : 'Locked client',
                        onTap: open.contains(id)
                            ? () => setState(() {
                                look = Look();
                                client = id;
                              })
                            : null,
                        child: Container(
                          clipBehavior: Clip.antiAlias,
                          decoration: BoxDecoration(
                            color: paper,
                            borderRadius: BorderRadius.circular(22),
                            border: Border.all(color: sand, width: 1.5),
                          ),
                          child: Column(
                            children: [
                              Expanded(
                                child: open.contains(id)
                                    ? SizedBox.expand(
                                        child: Portrait(
                                          client: id,
                                          look: Look(items: {'hair': data.levels.firstWhere((l) => l.client == id).hair, 'outfit': 'turtle', 'background': 'studio'}),
                                          width: 360,
                                        ),
                                      )
                                    : Center(child: Icon(Icons.lock_rounded, size: 34, color: plum.withValues(alpha: .55))),
                              ),
                              Padding(
                                padding: const EdgeInsets.all(10),
                                child: Text(
                                  open.contains(id) ? clientText[id]! : 'Meet them in Clients',
                                  textAlign: TextAlign.center,
                                  style: Theme.of(context).textTheme.titleMedium!.copyWith(fontSize: 14),
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
