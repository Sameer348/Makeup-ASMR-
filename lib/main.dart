import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'app.dart';
import 'models.dart';
import 'services/progress.dart';
import 'services/sound.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await SystemChrome.setPreferredOrientations([DeviceOrientation.portraitUp, DeviceOrientation.portraitDown]);
  LicenseRegistry.addLicense(() async* {
    yield LicenseEntryWithLineBreaks(['Plus Jakarta Sans'], await rootBundle.loadString('assets/fonts/OFL.txt'));
  });
  PaintingBinding.instance.imageCache.maximumSizeBytes = 220 << 20; // a dressed portrait is ~15 full layers
  data = await GameData.load();
  progress = Progress(data, await SharedPreferences.getInstance());
  sound = Sound(progress);
  sound.start();
  runApp(const VelvetGlow());
}
