import urllib.request
import json
import time

doi = "10.18653/v1/2022.semeval-1.189"

def test_semantic_scholar():
    print("Testing Semantic Scholar...")
    url = f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}?fields=title,abstract,citationCount"
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            if response.status == 200:
                data = json.loads(response.read().decode('utf-8'))
                print("Semantic Scholar Success:")
                print(json.dumps(data, indent=2))
            else:
                print(f"Semantic Scholar Failed: {response.status}")
    except Exception as e:
        print(f"Semantic Scholar Error: {e}")

def test_open_alex():
    print("\nTesting OpenAlex...")
    url = f"https://api.openalex.org/works/doi:{doi}"
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            if response.status == 200:
                data = json.loads(response.read().decode('utf-8'))
                count = data.get('cited_by_count', 0)
                print(f"OpenAlex Success. Citations: {count}")
                # Abstract is detailed inverted index, skipping print
            else:
                print(f"OpenAlex Failed: {response.status}")
    except Exception as e:
        print(f"OpenAlex Error: {e}")

if __name__ == "__main__":
    test_semantic_scholar()
    # Sleep to avoid rate limits if running sequentially quickly
    time.sleep(1)
    test_open_alex()
