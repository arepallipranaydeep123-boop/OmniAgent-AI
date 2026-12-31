import 'dart:async';

import 'package:material_ui/material_ui.dart';

import '../services/app_launcher.dart';
import '../services/api_service.dart';
import '../services/native_app_service.dart';
import '../services/voice_service.dart';
import 'login_screen.dart';

class ChatScreen extends StatefulWidget {
  const ChatScreen({super.key});

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final controller = TextEditingController();
  final voiceService = VoiceService();

  final List<Map<String, String>> messages = [];

  bool loading = false;
  String selectedLanguage = 'en-IN';

  Future<void> startVoice() async {
    try {
      if (voiceService.speech.isListening) {
        await voiceService.stopListening();
        return;
      }

      await voiceService.listen(
        language: selectedLanguage,
        onResult: (text) {
          if (!mounted) return;

          controller.text = text;
        },
      );
    } catch (error) {
      if (!mounted) return;

      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(error.toString())));
    }
  }

  Future<void> speakAnswer(String answer) async {
    try {
      await voiceService.speak(answer, selectedLanguage);
    } catch (error) {
      if (!mounted) return;

      ScaffoldMessenger.of(context)
          .showSnackBar(SnackBar(content: Text(error.toString())));
    }
  }

  Future<void> sendMessage() async {
    final message = controller.text.trim();

    if (message.isEmpty || loading) return;

    final launchCommands = {
      'open youtube': 'youtube',
      'open gmail': 'gmail',
      'open instagram': 'instagram',
      'open maps': 'maps',
      'open swiggy': 'swiggy',
      'open zomato': 'zomato',
      'open bookmyshow': 'bookmyshow',
    };
    final appName = launchCommands[message.toLowerCase().trim()];

    setState(() {
      messages.add({'role': 'user', 'text': message});
      if (appName != null) {
        messages.add({'role': 'assistant', 'text': 'Opening $appName.'});
      }

      loading = true;
    });

    controller.clear();

    try {
      if (appName != null) {
        final opened = await NativeAppService.openApp(appName);

        if (!opened) {
          final fallbackOpened = await AppLauncher.openApp(appName);

          if (!fallbackOpened && mounted) {
            setState(() {
              messages.add({
                'role': 'assistant',
                'text': 'Could not open $appName.',
              });
            });
          }
        }

        return;
      }

      final answer = await ApiService.sendMessage(message);

      if (!mounted) return;

      setState(() {
        messages.add({'role': 'assistant', 'text': answer});
      });
    } catch (error) {
      if (!mounted) return;

      if (ApiService.accessToken == null) {
        await logout();
        return;
      }

      setState(() {
        messages.add({'role': 'assistant', 'text': 'Error: $error'});
      });
    } finally {
      if (mounted) {
        setState(() => loading = false);
      }
    }
  }

  Future<void> logout() async {
    await ApiService.logout();

    if (!mounted) return;
    Navigator.pushReplacement(
      context,
      MaterialPageRoute(builder: (_) => const LoginScreen()),
    );
  }

  @override
  void dispose() {
    unawaited(voiceService.stopListening());
    unawaited(voiceService.stopSpeaking());
    controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('OmniAgent AI'),
        actions: [
          DropdownButton<String>(
            value: selectedLanguage,
            items: const [
              DropdownMenuItem(value: 'en-IN', child: Text('English')),
              DropdownMenuItem(value: 'te-IN', child: Text('తెలుగు')),
              DropdownMenuItem(value: 'hi-IN', child: Text('हिन्दी')),
            ],
            onChanged: (value) {
              if (value != null) {
                setState(() {
                  selectedLanguage = value;
                });
              }
            },
          ),
          IconButton(onPressed: logout, icon: const Icon(Icons.logout)),
        ],
      ),
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: messages.isEmpty
                  ? const Center(
                      child: Text(
                        'How can I help you today?',
                        style: TextStyle(fontSize: 22),
                      ),
                    )
                  : ListView.builder(
                      padding: const EdgeInsets.all(12),
                      itemCount: messages.length,
                      itemBuilder: (context, index) {
                        final item = messages[index];

                        final isUser = item['role'] == 'user';

                        return Align(
                          alignment: isUser
                              ? Alignment.centerRight
                              : Alignment.centerLeft,
                          child: Container(
                            constraints: BoxConstraints(
                              maxWidth: MediaQuery.of(context).size.width * 0.8,
                            ),
                            margin: const EdgeInsets.symmetric(vertical: 6),
                            padding: const EdgeInsets.all(14),
                            decoration: BoxDecoration(
                              color: isUser
                                  ? Colors.blue.shade800
                                  : Colors.grey.shade900,
                              borderRadius: BorderRadius.circular(14),
                            ),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              mainAxisSize: MainAxisSize.min,
                              children: [
                                Text(
                                  item['text'] ?? '',
                                  style: const TextStyle(fontSize: 16),
                                ),
                                if (!isUser)
                                  Align(
                                    alignment: Alignment.centerRight,
                                    child: IconButton(
                                      onPressed: () =>
                                          speakAnswer(item['text'] ?? ''),
                                      icon: const Icon(Icons.volume_up),
                                    ),
                                  ),
                              ],
                            ),
                          ),
                        );
                      },
                    ),
            ),

            if (loading) const LinearProgressIndicator(),

            Padding(
              padding: const EdgeInsets.all(12),
              child: Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: controller,
                      decoration: const InputDecoration(
                        hintText: 'Enter your command...',
                        border: OutlineInputBorder(),
                      ),
                      onSubmitted: (_) => sendMessage(),
                    ),
                  ),

                  const SizedBox(width: 8),

                  IconButton(
                    onPressed: loading ? null : startVoice,
                    icon: const Icon(Icons.mic, color: Colors.lightBlueAccent),
                  ),

                  IconButton(
                    onPressed: loading ? null : sendMessage,
                    icon: const Icon(Icons.send, color: Colors.lightBlueAccent),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
