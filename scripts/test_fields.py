
import urllib.request
import json

doi = "10.1016/j.knosys.2019.105339" # Known article
url = f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}?fields=citationCount,abstract,fieldsOfStudy,s2FieldsOfStudy"

print(f"Testing URL: {url}")

try:
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode('utf-8'))
        print(json.dumps(data, indent=2))
except Exception as e:
    print(e)
