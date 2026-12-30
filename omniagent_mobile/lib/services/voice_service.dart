import 'package:speech_to_text/speech_to_text.dart';
import 'package:flutter_tts/flutter_tts.dart';

class VoiceService {
  final SpeechToText speech = SpeechToText();
  final FlutterTts tts = FlutterTts();

  Future<bool> initialize() async {
    return await speech.initialize();
  }

  Future<void> listen({
    required String language,
    required Function(String) onResult,
  }) async {
    final available = await initialize();

    if (!available) {
      throw Exception('Speech recognition unavailable');
    }

    final locales = await speech.locales();

    final matches = locales.where(
      (locale) =>
          locale.localeId.replaceAll('_', '-')
              .toLowerCase() == language.toLowerCase(),
    );

    if (matches.isEmpty) {
      throw Exception(
        'Selected speech language unavailable',
      );
    }

    await speech.listen(
      localeId: matches.first.localeId,
      onResult: (result) {
        onResult(result.recognizedWords);
      },
    );
  }

  Future<void> stopListening() async {
    await speech.stop();
  }

  Future<void> speak(
    String text,
    String language,
  ) async {
    final available = await tts.isLanguageAvailable(language);

    if (available != true) {
      throw Exception(
        'Speech language unavailable',
      );
    }

    await tts.setLanguage(language);
    await tts.setSpeechRate(0.45);
    await tts.setPitch(1.0);
    await tts.setVolume(1.0);

    await tts.speak(text);
  }

  Future<void> stopSpeaking() async {
    await tts.stop();
  }
}