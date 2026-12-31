import 'package:material_ui/material_ui.dart';

import 'screens/splash_screen.dart';

void main() {
  runApp(const OmniAgentApp());
}

class OmniAgentApp extends StatelessWidget {
  const OmniAgentApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'OmniAgent AI',

      debugShowCheckedModeBanner: false,

      theme: ThemeData(
        brightness: Brightness.dark,
        colorSchemeSeed: Colors.blue,
        scaffoldBackgroundColor: const Color(0xFF0B1220),
        useMaterial3: true,
      ),

      home: const SplashScreen(),
    );
  }
}
