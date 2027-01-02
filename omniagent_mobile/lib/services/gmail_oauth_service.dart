
import 'package:url_launcher/url_launcher.dart';

class GmailOAuthService {

  Future<void> openGoogleLogin(
      String authorizationUrl) async {

    final uri = Uri.parse(authorizationUrl);

    final success = await launchUrl(
      uri,
      mode: LaunchMode.externalApplication,
    );

    if (!success) {
      throw Exception(
        'Could not open Google authentication'
      );
    }
  }
}
