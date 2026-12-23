import 'package:flutter/material.dart';

import '../app.dart';
import '../models.dart';
import '../text.dart';
import '../widgets/ui.dart';
import 'studio.dart';

class CollectionScreen extends StatelessWidget {
  const CollectionScreen({super.key});

  Future<void> _unlock(BuildContext context, String cat, Item i) async {
    final name = itemName(i.id);
    if (progress.owns(cat, i)) return;
    if (progress.coins < i.price) {
      ScaffoldMessenger.of(context)
        ..clearSnackBars()
        ..showSnackBar(SnackBar(behavior: SnackBarBehavior.floating, backgroundColor: plum, content: Text('$name costs ${i.price} coins. Finish clients to earn more.')));
      return;
    }
    if (await confirm(context, title: 'Unlock $name?', body: 'It costs ${i.price} of your ${progress.coins} salon coins, earned by playing.', yes: 'Unlock') && progress.buy(cat, i)) {
      sound.play('coin');
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    body: SafeArea(
      bottom: false,
      child: ListenableBuilder(
        listenable: progress,
        builder: (context, _) => Column(
          children: [
            Narrow(width: 900, child: TopBar('Collection', trailing: Coins(progress.coins))),
            Expanded(
              child: Narrow(
                width: 900,
                child: ListView(
                  padding: EdgeInsets.only(bottom: 24 + MediaQuery.paddingOf(context).bottom),
                  children: [
                    for (final MapEntry(key: cat, value: items) in data.catalog.entries) ...[
                      Padding(
                        padding: const EdgeInsets.fromLTRB(20, 16, 20, 2),
                        child: Row(
                          children: [
                            Expanded(
                              child: Semantics(header: true, child: Text(catText[cat]!, style: Theme.of(context).textTheme.titleMedium)),
                            ),
                            Text('${items.where((i) => progress.owns(cat, i)).length}/${items.length}', style: Theme.of(context).textTheme.bodyMedium!.copyWith(color: inkSoft)),
                          ],
                        ),
                      ),
                      SizedBox(
                        height: 104,
                        child: ListView(
                          scrollDirection: Axis.horizontal,
                          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
                          children: [for (final i in items) ItemTile(cat: cat, item: i, selected: false, onTap: () => _unlock(context, cat, i))],
                        ),
                      ),
                    ],
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    ),
  );
}
