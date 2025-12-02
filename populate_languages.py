import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AnaApp_BE_Django.settings')
django.setup()

from core.models import LanguageText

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
]

for key, en, es, pt in data:
    LanguageText.objects.update_or_create(
        key=key,
        defaults={'en': en, 'es': es, 'pt': pt}
    )

print("Language texts populated successfully.")
