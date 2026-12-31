import 'package:material_ui/material_ui.dart';

import '../services/api_service.dart';
import 'login_screen.dart';
import 'chat_screen.dart';

class SplashScreen extends StatefulWidget {
  const SplashScreen({super.key});

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen> {
  late final Future<bool> session;

  @override
  void initState() {
    super.initState();
    session = ApiService.refreshSession();
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<bool>(
      future: session,
      builder: (context, snapshot) {
        if (snapshot.connectionState != ConnectionState.done) {
          return const Scaffold(
            body: Center(child: CircularProgressIndicator()),
          );
        }

        if (snapshot.data == true) {
          return const ChatScreen();
        }

        return const LoginScreen();
      },
    );
  }
}
