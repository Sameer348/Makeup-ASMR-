# Spec: Velvet Glow: Makeover Salon — V1

## Objective
Relaxing offline makeover game. Client arrives with a problem, player treats it with touch tools, does makeup and dress up, then drags a before/after slider. No ads, purchases, network, accounts or data collection.

## Tech
Flutter 3.47 / Dart 3.13, CustomPainter. Dependencies: shared_preferences, audioplayers. English only.

## Commands
- Art: `python tool/make_art.py` (needs skia-python, numpy, pillow)
- Sound: `python tool/make_audio.py`
- Check: `flutter analyze` / `flutter test`
- Release: `flutter build appbundle --release` / `flutter build ios --release --no-codesign`

## Structure
- `lib/models.dart` data and rules, `lib/mechanics/` touch tools, `lib/screens/`, `lib/widgets/`, `lib/services/`
- `assets/data/` levels, steps, clients, catalogue, generated anchors
- `assets/art/` generated layers (see ART_GUIDE.md), `tool/` generators

## Testing
Unit tests for coverage, mechanics, stars, coins, unlocks, saves. Data test for every level and asset. Widget test for a whole level. Then simulator/emulator play.

## Boundaries
- Always: progress stays on the device; one-finger alternative for each gesture; every level completable.
- Never: network, ads, IAP, gore, needles, real brands, copied assets or names.

## Success criteria
- 20 levels, 6 stations, 8+ clients, 4–7 steps per level, playable start to reveal
- Catalogue: 12 lipsticks, 12 shadows, 8 blushes, 6 liners, 6 lashes, 12 hairstyles, 12 outfits, 20 accessories, 8 backgrounds
- App under 150 MB; no INTERNET permission in the release manifest; resume mid-level

## Out of scope
Photo saving, cloud sync, notifications, achievements.
