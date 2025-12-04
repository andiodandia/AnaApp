import requests

print("--- Checking Switzerland Demonyms ---")
try:
    response = requests.get('https://raw.githubusercontent.com/mledoze/countries/master/countries.json', timeout=5)
    data = response.json()
    
    swiss = next((c for c in data if c['name']['common'] == 'Switzerland'), None)
    if swiss:
        print(f"Demonyms keys: {swiss.get('demonyms', {}).keys()}")
        if 'spa' in swiss.get('demonyms', {}):
             print(f"Spanish Demonyms: {swiss['demonyms']['spa']}")
        else:
             print("No Spanish demonyms found.")
except Exception as e:
    print(f"Error: {e}")
