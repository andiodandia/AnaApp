import os
import sys
# Ensure project root is on sys.path so Django settings package can be imported
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AnaApp_BE_Django.settings')
import django
django.setup()
from django.test import Client
c = Client()
r = c.get('/create-concept/', HTTP_HOST='127.0.0.1')
s = r.content.decode('utf-8')
idx = s.find('name="concept_type"')
print('STATUS', r.status_code)
print('SELECT_INDEX', idx)
print('\n----- SNIPPET AROUND SELECT -----\n')
start = max(0, idx-400)
end = idx+800 if idx!=-1 else 1000
print(s[start:end])
# Also print the whole <select> tag if present
if idx!=-1:
    # find opening <select
    open_idx = s.rfind('<select', 0, idx)
    close_idx = s.find('</select>', idx)
    if open_idx!=-1 and close_idx!=-1:
        print('\n----- FULL <select> TAG -----\n')
        print(s[open_idx:close_idx+9])

# Print all <select> tags found on the page for inspection
import re
selects = []
for m in re.finditer(r'<select\b', s, flags=re.IGNORECASE):
    start = m.start()
    end = s.find('</select>', start)
    if end != -1:
        selects.append(s[start:end+9])

print('\n----- ALL <select> TAGS (count=' + str(len(selects)) + ') -----\n')
for i, sel_html in enumerate(selects):
    print(f'--- select #{i+1} ---')
    # Print only the opening tag and first 400 chars to avoid huge output
    opening_end = sel_html.find('>')
    print(sel_html[:opening_end+1])
    print('\n')

# Print snippet around the line1 label if present
li = s.find('id="line1-label"')
if li != -1:
    print('\n----- SNIPPET AROUND line1-label -----\n')
    print(s[max(0, li-200):li+400])

