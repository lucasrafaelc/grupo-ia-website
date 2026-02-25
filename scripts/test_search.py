
import urllib.request
import urllib.parse
import json

title = "Multilingual aspect clustering for sentiment analysis"
# Encoded title
query = urllib.parse.quote(title)
url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={query}&limit=1&fields=paperId,title,url,citationCount,abstract,s2FieldsOfStudy"

print(f"Testing URL: {url}")

try:
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode('utf-8'))
        print(json.dumps(data, indent=2))
except Exception as e:
    print(e)
