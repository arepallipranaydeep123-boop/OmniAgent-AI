import 'package:url_launcher/url_launcher.dart';

class AppLauncher {
  static const apps = {
    'youtube': 'https://www.youtube.com',
    'instagram': 'https://www.instagram.com',
    'gmail': 'https://mail.google.com',
    'swiggy': 'https://www.swiggy.com',
    'zomato': 'https://www.zomato.com',
    'bookmyshow': 'https://in.bookmyshow.com',
    'maps': 'https://maps.google.com',
  };

  static Future<bool> openApp(String appName) async {
    final normalizedName = appName.toLowerCase().trim();
    final url = apps[normalizedName];

    if (url == null) {
      return false;
    }

    return await launchUrl(
      Uri.parse(url),
      mode: LaunchMode.externalApplication,
    );
  }
}
