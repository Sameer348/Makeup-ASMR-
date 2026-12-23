import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'models.dart';
import 'screens/home.dart';
import 'services/progress.dart';
import 'services/sound.dart';

late GameData data;
late Progress progress;
late Sound sound;

const cream = Color(0xFFFBF3E9), paper = Color(0xFFFFFBF5), sand = Color(0xFFEBD9C4), terracotta = Color(0xFFAF4F36), plum = Color(0xFF46182F), gold = Color(0xFFD3A24C), inkSoft = Color(0xFF75515A);
const easeOut = Cubic(.23, 1, .32, 1);

/// True when the system asks for less movement.
bool calm(BuildContext c) => MediaQuery.disableAnimationsOf(c);

class VelvetGlow extends StatefulWidget {
  const VelvetGlow({super.key});
  @override
  State<VelvetGlow> createState() => _VelvetGlowState();
}

class _VelvetGlowState extends State<VelvetGlow> {
  late final _life = AppLifecycleListener(onStateChange: (s) => sound.pause(s != AppLifecycleState.resumed));

  @override
  void initState() {
    super.initState();
    _life;
  }

  @override
  void dispose() {
    _life.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'Velvet Glow',
    debugShowCheckedModeBanner: false,
    theme: ThemeData(
      fontFamily: 'Jakarta',
      scaffoldBackgroundColor: cream,
      colorScheme: ColorScheme.fromSeed(seedColor: terracotta, primary: terracotta, onPrimary: Colors.white, surface: cream, onSurface: plum),
      textTheme: const TextTheme(
        displaySmall: TextStyle(fontSize: 40, height: 1.02, fontWeight: FontWeight.w800, letterSpacing: -1.4),
        headlineSmall: TextStyle(fontSize: 25, height: 1.15, fontWeight: FontWeight.w800, letterSpacing: -.6),
        titleMedium: TextStyle(fontSize: 17, height: 1.25, fontWeight: FontWeight.w700, letterSpacing: -.2),
        bodyMedium: TextStyle(fontSize: 15, height: 1.4, fontWeight: FontWeight.w500),
        labelLarge: TextStyle(fontSize: 16, fontWeight: FontWeight.w700),
        labelSmall: TextStyle(fontSize: 12, fontWeight: FontWeight.w700, letterSpacing: 0),
      ).apply(bodyColor: plum, displayColor: plum),
    ),
    // Very large system text is honoured up to 1.5x so tool trays stay usable.
    builder: (c, child) => AnnotatedRegion(
      value: const SystemUiOverlayStyle(
        statusBarColor: Colors.transparent,
        statusBarIconBrightness: Brightness.dark,
        statusBarBrightness: Brightness.light,
        systemNavigationBarColor: cream,
        systemNavigationBarIconBrightness: Brightness.dark,
      ),
      child: MediaQuery.withClampedTextScaling(maxScaleFactor: 1.5, child: child!),
    ),
    home: const HomeScreen(),
  );
}
