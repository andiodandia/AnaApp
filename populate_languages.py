import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AnaApp_BE_Django.settings')
django.setup()

from core.models import Translation

data = [
    ('welcome_title', 'Welcome to AnaApp', 'Bienvenido a AnaApp', 'Bem-vindo ao AnaApp'),
    ('welcome_subtitle', 'The future of governing systems starts here.', 'El futuro de los sistemas de gobierno comienza aquí.', 'O futuro dos sistemas de governo começa aqui.'),
    ('hello', 'Hello', 'Hola', 'Olá'),
    ('admin_panel', 'Admin Panel', 'Panel de Administración', 'Painel de Administração'),
    ('go_to_voting', 'Go to Voting', 'Ir a Votación', 'Ir para Votação'),
    ('logout', 'Logout', 'Cerrar Sesión', 'Sair'),
    ('capital', 'Capital', 'Capital', 'Capital'),
    ('ascent', 'Ascent', 'Ascenso', 'Ascensão'),
    ('access', 'Access', 'Acceso', 'Acesso'),
    ('register', 'Register', 'Registrarse', 'Registrar'),
    ('login', 'Login', 'Iniciar Sesión', 'Entrar'),
    ('trios_header', 'Trios (Since - Period - Until)', 'Tríos (Desde - Período - Hasta)', 'Trios (Desde - Período - Até)'),
    ('since_label', 'Since', 'Desde', 'Desde'),
    ('period_label', 'Period', 'Período', 'Período'),
    ('until_label', 'Until', 'Hasta', 'Até'),
    ('now', 'Now', 'Ahora', 'Agora'),
    ('concepts_header', 'Concepts', 'Conceptos', 'Conceitos'),
    ('no_concepts', 'No concepts yet.', 'No hay conceptos todavía.', 'Ainda não há conceitos.'),
    ('add_concept', '+ Add Concept', '+ Añadir Concepto', '+ Adicionar Conceito'),
    ('add_trio', '+ Add Trio', '+ Añadir Trío', '+ Adicionar Trio'),
    ('added_by', 'Added by', 'Añadido por', 'Adicionado por'),
    ('added_at', 'Added at', 'Añadido en', 'Adicionado em'),
    ('add_concept_title', 'Add a Concept', 'Añadir un Concepto', 'Adicionar um Conceito'),
    ('cancel', 'Cancel', 'Cancelar', 'Cancelar'),
    ('concept_title_placeholder', 'Name', 'Nombre', 'Nome'),
    ('description_placeholder', 'Description', 'Descripción', 'Descrição'),
    ('number_type_label', 'Number', 'Número', 'Número'),
    ('add_concept_button', 'Add Concept', 'Añadir Concepto', 'Adicionar Conceito'),
    ('currency_type_label', 'Currency', 'Moneda', 'Moeda'),
    ('fractional_type_label', 'Fractional', 'Fraccional', 'Fracionário'),
    ('moment_type_label', 'Moment', 'Momento', 'Momento'),
    ('timespan_type_label', 'Timespan', 'Tiempo', 'Tempo'),
    ('abbr_century', 'C', 'S', 'S'),
    ('abbr_year', 'Y', 'A', 'A'),
    ('abbr_century_plural', 'Cs', 'Ss', 'Ss'),
    ('abbr_year_plural', 'Ys', 'As', 'As'),
    ('add_language', '+ Add Language', '+ Añadir Idioma', '+ Adicionar Idioma'),
    ('add_language_title', 'Add a Language', 'Añadir un Idioma', 'Adicionar um Idioma'),
    ('language_name_label', 'Name', 'Nombre', 'Nome'),
    ('translate_button', 'Translate', 'Traducir', 'Traduzir'),
    ('translated_button', 'Translated', 'Traducido', 'Traduzido'),
    ('not_a_language_error', 'is not a recognized language code', 'no es un código de idioma reconocido', 'não é um código de idioma reconhecido'),
    ('not_a_language_button', 'Not a language', 'No es un idioma', 'Não é um idioma'),
    ('translating_button', 'Translating...', 'Traduciendo...', 'Traduzindo...'),
    ('select_language_placeholder', 'Select a language...', 'Seleccione un idioma...', 'Selecione um idioma...'),
    ('language_column', 'Language', 'Idioma', 'Idioma'),
    ('translation_column', 'Translation', 'Traducción', 'Tradução'),
    ('ok_button', 'OK', 'OK', 'OK'),
    ('translate_all_pages', 'Translate all AnaApp pages', 'Traducir todas las páginas de AnaApp', 'Traduzir todas as páginas do AnaApp'),
    ('langname_en', 'English', 'Inglés', 'Inglês'),
    ('langname_es', 'Spanish', 'Español', 'Espanhol'),
    ('langname_pt', 'Portuguese', 'Portugués', 'Português'),
    ('langname_cs', 'Czech', 'Checo', 'Tcheco'),
    ('langname_nl', 'Dutch', 'Holandés', 'Holandês'),
    ('langname_fa', 'Persian', 'Persa', 'Persa'),
    ('langname_fi', 'Finnish', 'Finlandés', 'Finlandês'),
    ('langname_no', 'Norwegian', 'Noruego', 'Norueguês'),
    ('langname_sv', 'Swedish', 'Sueco', 'Sueco'),
    ('langname_ru', 'Russian', 'Ruso', 'Russo'),
    ('langname_it', 'Italian', 'Italiano', 'Italiano'),
]

for code, en, es, pt in data:
    Translation.objects.update_or_create(
        code=code, ln='en',
        defaults={'text': en, 'author': 'AnaApp'}
    )
    Translation.objects.update_or_create(
        code=code, ln='es',
        defaults={'text': es, 'author': 'AnaApp'}
    )
    Translation.objects.update_or_create(
        code=code, ln='pt',
        defaults={'text': pt, 'author': 'AnaApp'}
    )

print('Translations populated successfully.')
