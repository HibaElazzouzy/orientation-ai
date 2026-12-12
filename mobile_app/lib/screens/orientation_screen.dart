
import 'package:flutter/material.dart';

import '../theme/app_theme.dart';
import 'chat_screen.dart';

class OrientationScreen extends StatefulWidget {
  const OrientationScreen({super.key});

  @override
  State<OrientationScreen> createState() =>
      _OrientationScreenState();
}

class _OrientationScreenState extends State<OrientationScreen> {
  final _formKey = GlobalKey<FormState>();

  final _averageController = TextEditingController();
  final _cityController = TextEditingController();
  final _careerController = TextEditingController();

  String? _selectedBac;
  String _institutionType = 'Sans préférence';
  String _mobility = 'Oui';

  final Set<String> _selectedInterests = {};

  final List<String> _bacTypes = [
    'Sciences physiques',
    'Sciences mathématiques A',
    'Sciences mathématiques B',
    'Sciences de la vie et de la terre',
    'Sciences économiques',
    'Sciences de gestion comptable',
    'Sciences et technologies électriques',
    'Sciences et technologies mécaniques',
    'Lettres',
    'Sciences humaines',
    'Baccalauréat professionnel',
    'Autre',
  ];

  final List<String> _interests = [
    'Informatique',
    'Intelligence artificielle',
    'Ingénierie',
    'Médecine et santé',
    'Commerce et gestion',
    'Finance',
    'Architecture',
    'Droit',
    'Communication',
    'Arts et design',
    'Enseignement',
    'Sciences',
    'Tourisme',
    'Agriculture',
  ];

  void _submitProfile() {
    if (!_formKey.currentState!.validate()) {
      return;
    }

    final average = _averageController.text
        .trim()
        .replaceAll(',', '.');

    final city = _cityController.text.trim();
    final career = _careerController.text.trim();

    final interests = _selectedInterests.isEmpty
        ? 'Pas encore définis'
        : _selectedInterests.join(', ');

    // Construction de la question personnalisée
    final question = '''
Je souhaite obtenir une orientation post-bac personnalisée au Maroc.

Voici mon profil :
- Filière du bac : $_selectedBac
- Moyenne générale estimée : $average/20
- Ville : $city
- Centres d'intérêt : $interests
- Métier souhaité : ${career.isEmpty ? 'Pas encore défini' : career}
- Type d'établissement : $_institutionType
- Mobilité géographique : $_mobility

Propose-moi des parcours adaptés à mon profil.

Pour chaque parcours, précise si les documents le permettent :
- Les établissements et les formations accessibles.
- Les conditions d'admission.
- La durée des études et le diplôme.
- Les débouchés professionnels.
- Les alternatives possibles.

Ne garantis pas mon admission et cite les sources disponibles.
''';

    Navigator.push(
      context,
      MaterialPageRoute(
        builder: (_) => ChatScreen(
          initialQuestion: question,
        ),
      ),
    );
  }

  @override
  void dispose() {
    _averageController.dispose();
    _cityController.dispose();
    _careerController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Mon orientation'),
      ),
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 650),
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(24),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    _buildHeader(),

                    const SizedBox(height: 28),

                    _sectionTitle(
                      '1. Ton parcours scolaire',
                      Icons.school_outlined,
                    ),

                    const SizedBox(height: 16),

                    DropdownButtonFormField<String>(
                      initialValue: _selectedBac,
                      isExpanded: true,
                      decoration: _decoration(
                        'Filière du baccalauréat',
                        Icons.school_outlined,
                      ),
                      items: _bacTypes.map((bac) {
                        return DropdownMenuItem(
                          value: bac,
                          child: Text(
                            bac,
                            overflow: TextOverflow.ellipsis,
                          ),
                        );
                      }).toList(),
                      onChanged: (value) {
                        setState(() {
                          _selectedBac = value;
                        });
                      },
                      validator: (value) {
                        if (value == null) {
                          return 'Sélectionne ta filière.';
                        }
                        return null;
                      },
                    ),

                    const SizedBox(height: 16),

                    TextFormField(
                      controller: _averageController,
                      keyboardType:
                          const TextInputType.numberWithOptions(
                        decimal: true,
                      ),
                      decoration: _decoration(
                        'Moyenne générale estimée /20',
                        Icons.calculate_outlined,
                        hint: 'Exemple : 15.50',
                      ),
                      validator: (value) {
                        final average = double.tryParse(
                          (value ?? '')
                              .trim()
                              .replaceAll(',', '.'),
                        );

                        if (average == null ||
                            !average.isFinite ||
                            average < 0 ||
                            average > 20) {
                          return 'Saisis une moyenne entre 0 et 20.';
                        }

                        return null;
                      },
                    ),

                    const SizedBox(height: 16),

                    TextFormField(
                      controller: _cityController,
                      textCapitalization:
                          TextCapitalization.words,
                      decoration: _decoration(
                        'Ta ville',
                        Icons.location_on_outlined,
                        hint: 'Exemple : Fès',
                      ),
                      validator: (value) {
                        if (value == null ||
                            value.trim().isEmpty) {
                          return 'Indique ta ville.';
                        }

                        return null;
                      },
                    ),

                    const SizedBox(height: 28),

                    _sectionTitle(
                      '2. Tes centres d’intérêt',
                      Icons.favorite_border,
                    ),

                    const SizedBox(height: 8),

                    const Text(
                      'Sélectionne les domaines qui t’intéressent.',
                      style: TextStyle(
                        color: AppTheme.textSecondary,
                      ),
                    ),

                    const SizedBox(height: 14),

                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: _interests.map((interest) {
                        final selected =
                            _selectedInterests.contains(interest);

                        return FilterChip(
                          label: Text(interest),
                          selected: selected,
                          selectedColor:
                              AppTheme.primary.withValues(
                            alpha: 0.12,
                          ),
                          checkmarkColor: AppTheme.primary,
                          onSelected: (value) {
                            setState(() {
                              if (value) {
                                _selectedInterests.add(interest);
                              } else {
                                _selectedInterests.remove(interest);
                              }
                            });
                          },
                        );
                      }).toList(),
                    ),

                    const SizedBox(height: 28),

                    _sectionTitle(
                      '3. Tes ambitions',
                      Icons.flag_outlined,
                    ),

                    const SizedBox(height: 16),

                    TextFormField(
                      controller: _careerController,
                      decoration: _decoration(
                        'Métier souhaité (facultatif)',
                        Icons.work_outline,
                        hint: 'Exemple : ingénieur informatique',
                      ),
                    ),

                    const SizedBox(height: 16),

                    DropdownButtonFormField<String>(
                      initialValue: _institutionType,
                      isExpanded: true,
                      decoration: _decoration(
                        'Type d’établissement',
                        Icons.account_balance_outlined,
                      ),
                      items: [
                        'Sans préférence',
                        'Public',
                        'Privé',
                      ].map((type) {
                        return DropdownMenuItem(
                          value: type,
                          child: Text(type),
                        );
                      }).toList(),
                      onChanged: (value) {
                        if (value != null) {
                          setState(() {
                            _institutionType = value;
                          });
                        }
                      },
                    ),

                    const SizedBox(height: 16),

                    DropdownButtonFormField<String>(
                      initialValue: _mobility,
                      isExpanded: true,
                      decoration: _decoration(
                        'Prêt à étudier dans une autre ville ?',
                        Icons.directions_bus_outlined,
                      ),
                      items: [
                        'Oui',
                        'Non',
                        'Selon les possibilités',
                      ].map((value) {
                        return DropdownMenuItem(
                          value: value,
                          child: Text(value),
                        );
                      }).toList(),
                      onChanged: (value) {
                        if (value != null) {
                          setState(() {
                            _mobility = value;
                          });
                        }
                      },
                    ),

                    const SizedBox(height: 28),

                    Container(
                      padding: const EdgeInsets.all(14),
                      decoration: BoxDecoration(
                        color: AppTheme.primary.withValues(
                          alpha: 0.07,
                        ),
                        borderRadius: BorderRadius.circular(14),
                      ),
                      child: const Row(
                        crossAxisAlignment:
                            CrossAxisAlignment.start,
                        children: [
                          Icon(
                            Icons.info_outline,
                            color: AppTheme.primary,
                          ),
                          SizedBox(width: 12),
                          Expanded(
                            child: Text(
                              'Les recommandations sont indicatives. '
                              'Les conditions d’admission doivent être '
                              'vérifiées auprès des établissements.',
                              style: TextStyle(
                                color: AppTheme.textSecondary,
                                height: 1.5,
                                fontSize: 13,
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),

                    const SizedBox(height: 24),

                    SizedBox(
                      width: double.infinity,
                      height: 54,
                      child: ElevatedButton.icon(
                        onPressed: _submitProfile,
                        icon: const Icon(Icons.auto_awesome),
                        label: const Text(
                          'Découvrir mon orientation',
                        ),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: AppTheme.primary,
                          foregroundColor: Colors.white,
                          shape: RoundedRectangleBorder(
                            borderRadius:
                                BorderRadius.circular(14),
                          ),
                        ),
                      ),
                    ),

                    const SizedBox(height: 20),
                  ],
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildHeader() {
    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        gradient: const LinearGradient(
          colors: [
            AppTheme.primary,
            AppTheme.secondary,
          ],
        ),
        borderRadius: BorderRadius.circular(22),
      ),
      child: const Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(
            Icons.explore_outlined,
            size: 38,
            color: Colors.white,
          ),
          SizedBox(height: 16),
          Text(
            'Trouve ta voie',
            style: TextStyle(
              fontSize: 26,
              fontWeight: FontWeight.bold,
              color: Colors.white,
            ),
          ),
          SizedBox(height: 10),
          Text(
            'Parle-nous de ton profil et découvre les '
            'parcours qui correspondent à tes ambitions.',
            style: TextStyle(
              color: Colors.white,
              height: 1.5,
              fontSize: 15,
            ),
          ),
        ],
      ),
    );
  }

  Widget _sectionTitle(String title, IconData icon) {
    return Row(
      children: [
        Icon(icon, color: AppTheme.primary),
        const SizedBox(width: 10),
        Expanded(
          child: Text(
            title,
            style: const TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              color: AppTheme.textPrimary,
            ),
          ),
        ),
      ],
    );
  }

  InputDecoration _decoration(
    String label,
    IconData icon, {
    String? hint,
  }) {
    return InputDecoration(
      labelText: label,
      hintText: hint,
      prefixIcon: Icon(
        icon,
        color: AppTheme.primary,
      ),
      filled: true,
      fillColor: Colors.white,
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: const BorderSide(
          color: AppTheme.borderColor,
        ),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(14),
        borderSide: const BorderSide(
          color: AppTheme.borderColor,
        ),
      ),
    );
  }
}
