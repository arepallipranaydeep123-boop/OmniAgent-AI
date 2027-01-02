import 'dart:async';

import 'package:material_ui/material_ui.dart';
import 'package:url_launcher/url_launcher.dart';

import '../services/api_service.dart';
import '../services/gmail_service.dart';
import 'login_screen.dart';

class GmailDashboard extends StatefulWidget {
  const GmailDashboard({super.key});

  @override
  State<GmailDashboard> createState() => _GmailDashboardState();
}

class _GmailDashboardState extends State<GmailDashboard>
    with WidgetsBindingObserver {
  bool _loading = true;
  bool _connected = false;
  String? _gmailEmail;
  String? _errorMessage;
  List<Map<String, dynamic>> _messages = [];

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    unawaited(_refresh());
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.resumed) {
      unawaited(_refresh());
    }
  }

  Future<void> _refresh() async {
    if (!mounted) return;

    setState(() {
      _loading = true;
      _errorMessage = null;
    });

    try {
      final status = await GmailService.getGmailStatus();
      final connected = status['connected'] == true;

      if (!mounted) return;
      setState(() {
        _connected = connected;
        _gmailEmail = status['gmail_email']?.toString();
        _messages = [];
      });

      List<Map<String, dynamic>> messages = [];
      if (connected) {
        final messageResponse = await GmailService.getGmailMessages();
        final rawMessages = messageResponse['messages'];
        if (rawMessages is! List) {
          throw const FormatException(
            'Gmail response did not contain a messages list',
          );
        }
        messages = rawMessages.whereType<Map>().map((message) {
          return Map<String, dynamic>.from(message);
        }).toList();
      }

      if (!mounted) return;
      setState(() {
        _messages = messages;
      });
    } catch (error) {
      if (!mounted) return;

      if (_isSessionError(error)) {
        await ApiService.logout();
        if (!mounted) return;
        Navigator.pushReplacement(
          context,
          MaterialPageRoute(builder: (_) => const LoginScreen()),
        );
        return;
      }

      setState(() => _errorMessage = error.toString());
      _showError(error);
    } finally {
      if (mounted) {
        setState(() => _loading = false);
      }
    }
  }

  bool _isSessionError(Object error) {
    final message = error.toString();
    return message.contains('Please login first') ||
        message.contains('Session expired');
  }

  void _showError(Object error) {
    ScaffoldMessenger.of(context)
        .showSnackBar(SnackBar(content: Text(error.toString())));
  }

  Future<void> _connect() async {
    setState(() => _loading = true);

    try {
      final result = await GmailService.connectGmail();
      final authorizationUrl = result['authorization_url']?.toString();

      if (authorizationUrl == null || authorizationUrl.isEmpty) {
        throw Exception('Gmail authorization URL missing');
      }

      final opened = await launchUrl(
        Uri.parse(authorizationUrl),
        mode: LaunchMode.externalApplication,
      );

      if (!opened) {
        throw Exception('Could not open Gmail authorization');
      }
    } catch (error) {
      if (_isSessionError(error)) {
        await ApiService.logout();
        if (!mounted) return;
        Navigator.pushReplacement(
          context,
          MaterialPageRoute(builder: (_) => const LoginScreen()),
        );
        return;
      }
      if (mounted) _showError(error);
    } finally {
      if (mounted) {
        setState(() => _loading = false);
      }
    }
  }

  Future<void> _disconnect() async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Disconnect Gmail'),
        content: const Text(
          'Remove OmniAgent AI access to your Gmail account?',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext, false),
            child: const Text('Cancel'),
          ),
          FilledButton(
            onPressed: () => Navigator.pop(dialogContext, true),
            child: const Text('Disconnect'),
          ),
        ],
      ),
    );

    if (confirmed != true) return;

    setState(() => _loading = true);
    try {
      await GmailService.disconnectGmail();
      await _refresh();

      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(const SnackBar(content: Text('Gmail disconnected')));
      }
    } catch (error) {
      if (_isSessionError(error)) {
        await ApiService.logout();
        if (!mounted) return;
        Navigator.pushReplacement(
          context,
          MaterialPageRoute(builder: (_) => const LoginScreen()),
        );
        return;
      }
      if (mounted) _showError(error);
    } finally {
      if (mounted) {
        setState(() => _loading = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Gmail Dashboard'),
        actions: [
          IconButton(
            tooltip: 'Refresh',
            onPressed: _loading ? null : _refresh,
            icon: const Icon(Icons.refresh),
          ),
        ],
      ),
      body: RefreshIndicator(
        onRefresh: _refresh,
        child: _loading
            ? const Center(child: CircularProgressIndicator())
            : ListView(
                physics: const AlwaysScrollableScrollPhysics(),
                padding: const EdgeInsets.all(16),
                children: [
                  _ConnectionCard(
                    connected: _connected,
                    gmailEmail: _gmailEmail,
                  ),
                  const SizedBox(height: 20),
                  SizedBox(
                    width: double.infinity,
                    child: _connected
                        ? OutlinedButton.icon(
                            onPressed: _disconnect,
                            icon: const Icon(Icons.logout),
                            label: const Text('Disconnect Gmail'),
                          )
                        : ElevatedButton.icon(
                            onPressed: _connect,
                            icon: const Icon(Icons.login),
                            label: const Text('Connect Gmail'),
                          ),
                  ),
                  const SizedBox(height: 25),
                  Text(
                    'Recent Emails',
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                          fontWeight: FontWeight.bold,
                        ),
                  ),
                  const SizedBox(height: 12),
                  if (_errorMessage != null)
                    Padding(
                      padding: const EdgeInsets.symmetric(vertical: 24),
                      child: Center(child: Text(_errorMessage!)),
                    )
                  else if (!_connected)
                    const Padding(
                      padding: EdgeInsets.symmetric(vertical: 24),
                      child: Center(
                        child: Text('Connect Gmail to view your emails'),
                      ),
                    )
                  else if (_messages.isEmpty)
                    const Card(
                      child: ListTile(
                        leading: Icon(Icons.mark_email_unread_outlined),
                        title: Text('No recent emails'),
                      ),
                    )
                  else
                    ..._messages.map(_MessageCard.new),
                ],
              ),
      ),
    );
  }
}

class _ConnectionCard extends StatelessWidget {
  const _ConnectionCard({
    required this.connected,
    required this.gmailEmail,
  });

  final bool connected;
  final String? gmailEmail;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(
        leading: const Icon(
          Icons.email,
          color: Colors.red,
          size: 35,
        ),
        title: const Text(
          'Gmail Account',
          style: TextStyle(fontWeight: FontWeight.bold),
        ),
        subtitle: Text(
          connected && gmailEmail != null
              ? 'Connected\n$gmailEmail'
              : connected
                  ? 'Connected'
                  : 'Not connected',
        ),
        trailing: connected
            ? const Icon(Icons.check_circle, color: Colors.green)
            : const Icon(Icons.info_outline),
      ),
    );
  }
}

class _MessageCard extends StatelessWidget {
  const _MessageCard(this.message);

  final Map<String, dynamic> message;

  @override
  Widget build(BuildContext context) {
    final subject = message['subject']?.toString() ?? 'No subject';
    final from = message['from']?.toString() ?? '';
    final date = message['date']?.toString() ?? '';

    return Card(
      child: ListTile(
        leading: const CircleAvatar(child: Icon(Icons.mail_outline)),
        title: Text(subject, maxLines: 1, overflow: TextOverflow.ellipsis),
        subtitle: Text(
          [from, date].where((value) => value.isNotEmpty).join('  -  '),
          maxLines: 2,
          overflow: TextOverflow.ellipsis,
        ),
      ),
    );
  }
}
