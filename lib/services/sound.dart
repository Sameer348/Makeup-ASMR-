import 'dart:async';
import 'dart:math';

import 'package:audioplayers/audioplayers.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';

import 'progress.dart';

/// Music, tool loops, one-shots and haptics. Audio trouble never interrupts play.
class Sound {
  Sound(this._p, {this.silent = false}) {
    _p.addListener(_syncMusic);
  }
  final Progress _p;
  final bool silent; // tests have no audio plugin
  final _rnd = Random();
  final _shots = <AudioPlayer>[];
  AudioPlayer? _music, _loop;
  String? _loopName;
  bool _looping = false, _paused = false, _musicOn = false;
  int _next = 0;

  Future<void> _try(Future<void> Function() f) async {
    if (silent) return;
    try {
      await f();
    } catch (e) {
      debugPrint('Audio: $e');
    }
  }

  Future<void> start() => _try(() async {
    await AudioPlayer.global.setAudioContext(AudioContextConfig(focus: AudioContextConfigFocus.mixWithOthers, respectSilence: true).build());
    _music = AudioPlayer();
    _loop = AudioPlayer();
    for (var i = 0; i < 4; i++) {
      _shots.add(AudioPlayer());
    }
    await _music!.setReleaseMode(ReleaseMode.loop);
    await _loop!.setReleaseMode(ReleaseMode.loop);
    await _music!.setSource(AssetSource('audio/music.wav'));
    await _music!.setVolume(.35);
    _syncMusic();
  });

  void _syncMusic() {
    final on = _p.music && !_paused;
    if (on == _musicOn || _music == null) return;
    _musicOn = on;
    _try(() => on ? _music!.resume() : _music!.pause());
    if (!_p.sfx) work(null, false);
  }

  void play(String name, {double volume = .8}) {
    if (!_p.sfx || _paused || _shots.isEmpty) return;
    final a = _shots[_next++ % _shots.length];
    _try(() async {
      await a.stop();
      await a.play(AssetSource('audio/$name.wav'), volume: volume * (.9 + _rnd.nextDouble() * .1));
    });
  }

  /// Runs the tool's loop while [on]; each stroke gets a slightly different pitch and level.
  void work(String? name, bool on) {
    on = on && _p.sfx && !_paused && name != null;
    if (_loop == null || (on == _looping && (!on || name == _loopName))) return;
    _looping = on;
    if (!on) {
      _try(_loop!.pause);
      return;
    }
    _try(() async {
      if (name != _loopName) {
        _loopName = name;
        await _loop!.setSource(AssetSource('audio/$name.wav'));
      }
      await _loop!.setVolume(.55 + _rnd.nextDouble() * .2);
      await _loop!.setPlaybackRate(.94 + _rnd.nextDouble() * .12);
      if (_looping) await _loop!.resume();
    });
  }

  void pause(bool paused) {
    _paused = paused;
    if (paused) work(null, false);
    _syncMusic();
  }

  void tick() => _p.haptics ? HapticFeedback.selectionClick() : null;
  void bump() => _p.haptics ? HapticFeedback.lightImpact() : null;
  void thud() => _p.haptics ? HapticFeedback.mediumImpact() : null;
}
