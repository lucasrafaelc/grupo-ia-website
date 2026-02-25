import os
import json
import zipfile
import xml.etree.ElementTree as ET

import urllib.request
import urllib.parse
import time
import datetime
import re

from extract_doi import get_doi_from_title

# Configuration
LATTES_DIR = 'lattes'
OUTPUT_FILE = 'publications.json'
CACHE_FILE = 'publications_metadata.json'

def get_text(element, path, default=""):
    """Helper to extract text from XML element."""
    node = element.find(path)
    return node.text if node is not None else default

# Categorization Configuration
AREA_KEYWORDS = {
    'NLP': ['nlp', 'natural language', 'text', 'linguistic', 'language model', 'llm', 'word embedding', 'translat', 'summariz'],
    'Machine Learning': ['machine learning', 'deep learning', 'neural network', 'supervised', 'unsupervised', 'reinforcement', 'clustering', 'classification', 'regression'],
    'Robotics': ['robot', 'autonomous', 'navigation', 'slam', 'localization', 'path planning'],
    'Bioinformatics': ['bioinformatics', 'gene', 'protein', 'omics', 'biological', 'molecular'],
    'Computer Vision': ['vision', 'image', 'recognition', 'detection', 'segmentation'],
    'Design': ['design', 'interaction', 'interface', 'usability', 'ux', 'hci', 'user experience']
}

TASK_KEYWORDS = {
    'Sentiment Analysis': ['sentiment', 'opinion', 'aspect-based', 'absa', 'polarity', 'emotion'],
    'NER': ['named entity', 'entity recognition', 'ner', 'information extraction'],
    'Question Answering': ['question answering', 'qa', 'reading comprehension'],
    'Planning': ['planning', 'heuristic search', 'scheduling', 'multi-agent'],
    'Clustering': ['clustering', 'k-means', 'cluster'],
    'Classification': ['classification', 'classifier'],
    'Code Generation': ['code generation', 'code synthesis', 'program synthesis'],
    'Sustainability': ['sustainabi', 'green', 'eco-design', 'environmental']
}

def categorize_publication(title, abstract, lattes_keywords, s2_fields=None):
    """Assigns tags to a publication based on title, abstract, keywords, and API fields."""
    tags = {'areas': [], 'tasks': []}
    
    # Normalize text for matching
    text_content = f"{title} {abstract} {' '.join(lattes_keywords)}".lower()
    
    # Check Areas
    for area, keywords in AREA_KEYWORDS.items():
        for kw in keywords:
            # Use regex for whole word matching to avoid partial matches (e.g. 'gene' in 'general')
            # Escape keyword just in case it contains special regex chars
            pattern = r'\b' + re.escape(kw) + r'\b'
            if re.search(pattern, text_content):
                tags['areas'].append(area)
                break
    
    # Use Semantic Scholar Fields to reinforce Areas
    if s2_fields:
        for field in s2_fields:
            category = field.get('category', '')
            if category == 'Linguistics':
                if 'NLP' not in tags['areas']: tags['areas'].append('NLP')
            elif category in ['Biology', 'Medicine']:
                if 'Bioinformatics' not in tags['areas']: tags['areas'].append('Bioinformatics')
            elif category == 'Engineering':
                 if 'Robotics' not in tags['areas'] and 'robot' in text_content: tags['areas'].append('Robotics')

    # Check Tasks
    
    # Check Tasks
    for task, keywords in TASK_KEYWORDS.items():
        for kw in keywords:
            pattern = r'\b' + re.escape(kw) + r'\b'
            if re.search(pattern, text_content):
                tags['tasks'].append(task)
                break
                
    return tags

def get_attr(element, path, attr, default=""):
    """Helper to extract attribute from XML element."""
    # If path is empty (or None), get attribute from the element itself
    if not path:
        return element.get(attr, default)
    # Otherwise traverse to the child node
    node = element.find(path)
    return node.get(attr, default) if node is not None else default

def normalize_author_name(name):
    if not name:
        return ""
    
    # Check for "SURNAME, NAME" format
    if ',' in name:
        parts = name.split(',')
        if len(parts) == 2:
            # Swap to "NAME SURNAME"
            name = f"{parts[1].strip()} {parts[0].strip()}"
    
    # Convert to Title Case (e.g. "ZEZINHO DA SILVA" -> "Zezinho Da Silva")
    # Using title() is simple but might mess up "dA Silva". 
    # For now, title() is a good baseline improvement over all-caps.
    return name.title()

def parse_authors(element):
    """Extract authors string from AUTORES children."""
    authors = []
    for author in element.findall("AUTORES"):
        name = author.get("NOME-COMPLETO-DO-AUTOR") or author.get("NOME-PARA-CITACAO")
        if name:
            authors.append(normalize_author_name(name))
    return ", ".join(authors)

def parse_keywords(element):
    """Extract keywords list."""
    keywords = []
    k_element = element.find("PALAVRAS-CHAVE")
    if k_element is not None:
        for i in range(1, 7):
            kw = k_element.get(f"PALAVRA-CHAVE-{i}")
            if kw:
                keywords.append(kw)
    return keywords

def extract_from_root(root):
    publications = []

    # 1. Conference Papers (TRABALHOS-EM-EVENTOS)
    events = root.find("PRODUCAO-BIBLIOGRAFICA/TRABALHOS-EM-EVENTOS")
    if events:
        for item in events.findall("TRABALHO-EM-EVENTOS"):
            basic_data = item.find("DADOS-BASICOS-DO-TRABALHO")
            details = item.find("DETALHAMENTO-DO-TRABALHO")
            
            if basic_data is None or details is None:
                continue

            nature = basic_data.get("NATUREZA", "")
            title = basic_data.get("TITULO-DO-TRABALHO", "")
            year = basic_data.get("ANO-DO-TRABALHO", "")
            doi = basic_data.get("DOI", "")
            
            venue = details.get("NOME-DO-EVENTO", "")
            
            pub_type = "Conference - Full Paper" if nature.upper() == "COMPLETO" else "Conference - Short Paper"
            
            pub = {
                "year": int(year) if year.isdigit() else 0,
                "authors": parse_authors(item),
                "title": title,
                "type": pub_type,
                "venue": venue,
                "keywords": parse_keywords(item),
                "url": f"https://doi.org/{doi}" if doi else "#"
            }
            publications.append(pub)

    # 2. Journal Articles (ARTIGOS-PUBLICADOS)
    articles = root.find("PRODUCAO-BIBLIOGRAFICA/ARTIGOS-PUBLICADOS")
    if articles:
        for item in articles.findall("ARTIGO-PUBLICADO"):
            basic_data = item.find("DADOS-BASICOS-DO-ARTIGO")
            details = item.find("DETALHAMENTO-DO-ARTIGO")

            if basic_data is None or details is None:
                continue

            title = basic_data.get("TITULO-DO-ARTIGO", "")
            year = basic_data.get("ANO-DO-ARTIGO", "")
            doi = basic_data.get("DOI", "")
            
            venue = details.get("TITULO-DO-PERIODICO-OU-REVISTA", "")
            
            pub = {
                "year": int(year) if year.isdigit() else 0,
                "authors": parse_authors(item),
                "title": title,
                "type": "Article",
                "venue": venue,
                "keywords": parse_keywords(item),
                "url": f"https://doi.org/{doi}" if doi else "#"
            }
            publications.append(pub)
            
    # 3. Books and Chapters (LIVROS-E-CAPITULOS)
    books = root.find("PRODUCAO-BIBLIOGRAFICA/LIVROS-E-CAPITULOS")
    if books:
        # Chapters
        for item in books.findall("CAPITULOS-DE-LIVROS-PUBLICADOS/CAPITULO-DE-LIVRO-PUBLICADO"):
            basic_data = item.find("DADOS-BASICOS-DO-CAPITULO")
            details = item.find("DETALHAMENTO-DO-CAPITULO")
             
            if basic_data is None or details is None:
                continue

            title = basic_data.get("TITULO-DO-CAPITULO-DO-LIVRO", "")
            year = basic_data.get("ANO", "")
            doi = basic_data.get("DOI", "")
            book_title = details.get("TITULO-DO-LIVRO", "")

            pub = {
                "year": int(year) if year.isdigit() else 0,
                "authors": parse_authors(item),
                "title": title,
                "type": "Part of a book",
                "venue": book_title,
                "keywords": parse_keywords(item),
                "url": f"https://doi.org/{doi}" if doi else "#"
            }
            publications.append(pub)
            
        # Full Books
        for item in books.findall("LIVROS-PUBLICADOS-OU-ORGANIZADOS/LIVRO-PUBLICADO-OU-ORGANIZADO"):
             basic_data = item.find("DADOS-BASICOS-DO-LIVRO")
             details = item.find("DETALHAMENTO-DO-LIVRO")

             if basic_data is None or details is None:
                 continue

             title = basic_data.get("TITULO-DO-LIVRO", "")
             year = basic_data.get("ANO", "")
             doi = basic_data.get("DOI", "")
             publisher = details.get("NOME-DA-EDITORA", "")

             pub = {
                "year": int(year) if year.isdigit() else 0,
                "authors": parse_authors(item),
                "title": title,
                "type": "Book",
                "venue": publisher,
                "keywords": parse_keywords(item),
                "url": f"https://doi.org/{doi}" if doi else "#"
             }
             publications.append(pub)

    return publications

def load_metadata_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_metadata_cache(cache):
    with open(CACHE_FILE, 'w') as f:
        json.dump(cache, f, indent=2)

def fetch_citation_count(doi, cache):
    if not doi:
        return None
    
    # Check cache first
    if doi in cache:
        # print(f"Cache hit for {doi}")
        return cache[doi].get('citations')
    
    # Fetch from API
    url = f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}?fields=citationCount,abstract,s2FieldsOfStudy"
    print(f"Fetching data for DOI: {doi}...")
    
    retries = 3
    for attempt in range(retries):
        try:
            # Respect rate limits with simple backoff
            time.sleep(2 + attempt * 3) 
            with urllib.request.urlopen(url, timeout=10) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode('utf-8'))
                    count = data.get('citationCount', 0)
                    abstract = data.get('abstract', "")
                    s2_fields = data.get('s2FieldsOfStudy', [])
                    
                    # Update cache
                    cache[doi] = {
                        'citations': count,
                        'abstract': abstract,
                        's2_fields': s2_fields,
                        'last_updated': datetime.datetime.now().isoformat()
                    }
                    return count
        except Exception as e:
            if "HTTP Error 429" in str(e):
                print(f"Rate limited (429) for {doi}. Retrying in {5 + attempt * 5}s...")
                time.sleep(5 + attempt * 5)
            else:
                print(f"Error fetching {doi}: {e}")
                break
    
    return None

def fetch_data_by_title(title, cache):
    if not title:
        return None
        
    # Create a cache key for title
    cache_key = f"TITLE:{title.strip().lower()}"
    
    # Check cache first
    if cache_key in cache:
        # print(f"Cache hit for {title}")
        return cache[cache_key]
        
    # Search API
    encoded_title = urllib.parse.quote(title)
    url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={encoded_title}&limit=1&fields=citationCount,abstract,s2FieldsOfStudy"
    # print(f"Searching for title: {title[:50]}...")
    
    retries = 3
    for attempt in range(retries):
        try:
            time.sleep(2 + attempt * 3)
            with urllib.request.urlopen(url, timeout=10) as response:
                 if response.status == 200:
                    data = json.loads(response.read().decode('utf-8'))
                    if data.get('total', 0) > 0 and data.get('data'):
                        paper = data['data'][0]
                        
                        # Store result
                        result = {
                            'citations': paper.get('citationCount', 0),
                            'abstract': paper.get('abstract', ""),
                            's2_fields': paper.get('s2FieldsOfStudy', []),
                            'last_updated': datetime.datetime.now().isoformat()
                        }
                        
                        cache[cache_key] = result
                        print(f"  Found: {title[:30]}...")
                        return result
                    else:
                        # print(f"  Not found: {title[:30]}")
                        return None
        except Exception as e:
            if "HTTP Error 429" in str(e):
                print(f"Rate limited (429) searching title. Retrying in {5 + attempt * 5}s...")
                time.sleep(5 + attempt * 5)
            else:
                 # print(f"Error searching for {title[:20]}: {e}")
                 break
        
    return None

def get_badge_class(pub_type):
    if not pub_type:
        return 'other'
    t = pub_type.lower()
    if 'conference' in t: return 'conference'
    if 'article' in t or 'journal' in t: return 'article'
    if 'book' in t: return 'book'
    if 'preprint' in t: return 'preprint'
    if 'thesis' in t: return 'thesis'
    return 'other'

def render_action_buttons(pub):
    html_buttons = ''
    if pub.get('url_pdf') and pub['url_pdf'] != '#':
        html_buttons += f'<a href="{pub["url_pdf"]}" target="_blank" class="btn-xs btn-outline">PDF</a>'
    if pub.get('url_code'):
        html_buttons += f'<a href="{pub["url_code"]}" target="_blank" class="btn-xs btn-outline">Code</a>'
    if pub.get('url_slides'):
        html_buttons += f'<a href="{pub["url_slides"]}" target="_blank" class="btn-xs btn-outline">Slides</a>'
    
    return f'<div class="pub-actions">{html_buttons}</div>' if html_buttons else ''

def generate_pub_html(pub, index, is_highlight=False):
    highlight_class = ' highlight-item' if is_highlight else ''
    delay_class = f' reveal-delay-{index + 1}' if index < 5 else ''
    
    title_html = f'<a href="{pub["url"]}" target="_blank" rel="noopener"><strong>{pub["title"]}</strong></a>' if pub.get("url") else f'<strong>{pub["title"]}</strong>'
    
    badge_class = get_badge_class(pub.get("type"))
    
    # Data attributes for filtering
    data_year = pub.get("year", "")
    data_type = pub.get("type", "")
    data_keywords = ",".join(pub.get("keywords", [])[:5])

    html = f'''
    <div class="pub-item{highlight_class} reveal{delay_class}" data-year="{data_year}" data-type="{data_type}" data-keywords="{data_keywords}">
      <div class="pub-content">
        {title_html}
        <div class="pub-authors">{pub.get("authors", "")}</div>
        <div class="pub-venue">
           {pub.get("venue", "")} &bull; {pub.get("year", "")} &bull; <span class="badge-type badge-{badge_class}">{pub.get("type", "")}</span>
           {' '.join([f'<span class="badge-area">{area}</span>' for area in pub.get('tags', {}).get('areas', [])])}
           {' '.join([f'<span class="badge-task">{task}</span>' for task in pub.get('tags', {}).get('tasks', [])])}
           {f'<span class="badge-citation" title="Citations from Semantic Scholar">{pub["citations"]} Citations</span>' if pub.get("citations") is not None else ''}
        </div>
        {render_action_buttons(pub)}
      </div>
    </div>'''
    return html

def generate_highlight_card_html(pub, index):
    delay_class = f' reveal-delay-{index + 1}'
    
    # Placeholder images - cycling through available assets or using a generic one
    images = ['assets/header_nlp.png', 'assets/header_robotics.png', 'assets/header_ml.png']
    img_src = images[index % len(images)]
    
    badge_class = get_badge_class(pub.get("type"))
    
    title_html = f'<a href="{pub["url"]}" target="_blank" rel="noopener">{pub["title"]}</a>' if pub.get("url") else pub["title"]
    
    html = f'''
    <div class="highlight-card reveal{delay_class}">
      <div class="card-image">
        <img src="{img_src}" alt="Publication Preview" loading="lazy">
        <span class="card-badge badge-{badge_class}">{pub.get("type", "")}</span>
      </div>
      <div class="card-content">
        <h3>{title_html}</h3>
        <p class="pub-authors">{pub.get("authors", "")}</p>
        <div class="pub-meta">
           {pub.get("venue", "")} &bull; {pub.get("year", "")}
           {f'<br><span class="badge-citation">{pub["citations"]} Citations</span>' if pub.get("citations") is not None else ''}
        </div>
        {render_action_buttons(pub)}
      </div>
    </div>'''
    return html

def inject_html_into_file(file_path, marker_name, new_inner_html):
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return False

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    import re
    start_marker = f"<!-- START_{marker_name} -->"
    end_marker = f"<!-- END_{marker_name} -->"
    
    pattern = re.compile(f'({re.escape(start_marker)})(.*?)({re.escape(end_marker)})', re.DOTALL)
    
    # Decide the container ID based on marker name
    div_id = "highlights-list" if "HIGHLIGHTS" in marker_name else "publications-list"
    
    # For index.html highlights, we want grid layout
    # For publications.html main list, we want list layout
    
    # We reconstruct the div. 
    # Note: Ensure the class names in CSS match what we expect. 
    # In index.html we added <div id="highlights-list"> without class, but we can add it here.
    # Actually, let's keep the existing div attributes if possible, OR just overwrite them with what we know works.
    # In the previous code:
    # new_block = f'\n          <div id="{div_id}" class="pub-list">\n{new_inner_html}\n          </div>\n          '
    
    # If ID is highlights-list, we need class="pub-list" if that triggers grid?
    # In styles.css: #highlights-list { display: grid; ... } - it targets the ID, so class isn't strictly necessary for layout, but maybe for item styling.
    
    if "HIGHLIGHTS" in marker_name:
         new_block = f'\n          <div id="{div_id}">\n{new_inner_html}\n          </div>\n          '
    else:
         new_block = f'\n          <div id="{div_id}" class="pub-list">\n{new_inner_html}\n          </div>\n          '
    
    new_content = pattern.sub(f'\\1{new_block}\\3', content)
    
    if new_content == content:
        print(f"Warning: Markers {marker_name} not found in {file_path}")
        return False

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    return True

def inject_html_into_template(all_pubs):
    # Sort all pubs by year desc
    all_pubs_sorted = sorted(all_pubs, key=lambda x: int(x.get('year', 0)), reverse=True)
    
    # Select Top 6 for Highlights (Cards)
    highlights = all_pubs_sorted[:6]
    
    # Generate HTML for cards (Highlights -> index.html)
    highlights_html = '\n'.join([generate_highlight_card_html(p, i) for i, p in enumerate(highlights)])
    inject_html_into_file('index.html', 'HIGHLIGHTS_LIST', highlights_html)
    
    # Generate HTML for main list (Publications -> publications.html)
    main_list_html = '\n'.join([generate_pub_html(p, i) for i, p in enumerate(all_pubs_sorted)])
    inject_html_into_file('publications.html', 'PUBLICATIONS_LIST', main_list_html)
    
    print(f"Injected highlights into index.html and main list into publications.html.")

def main():
    # Load existing publications
    # Removed JSON persistent storage logic as per user request
    # existing_pubs = []
    
    existing_titles = set()
    new_pubs = []
    
    # Process all XML files in lattes/ directory
    if not os.path.exists(LATTES_DIR):
        print(f"Directory {LATTES_DIR} not found.")
        return

    for filename in os.listdir(LATTES_DIR):
        filepath = os.path.join(LATTES_DIR, filename)
        
        extracted = []
        
        if filename.endswith(".xml"):
            # print(f"Processing XML {filename}...")
            try:
                tree = ET.parse(filepath)
                extracted = extract_from_root(tree.getroot())
            except ET.ParseError as e:
                print(f"Error parsing {filename}: {e}")

        elif filename.endswith(".zip"):
            print(f"Processing ZIP {filename}...")
            try:
                with zipfile.ZipFile(filepath, 'r') as z:
                    for zip_filename in z.namelist():
                        if zip_filename.endswith('.xml'):
                            # print(f"  Found XML inside zip: {zip_filename}")
                            with z.open(zip_filename) as f:
                                try:
                                    tree = ET.parse(f)
                                    extracted.extend(extract_from_root(tree.getroot()))
                                except ET.ParseError as e:
                                    print(f"  Error parsing {zip_filename} inside {filename}: {e}")
            except zipfile.BadZipFile:
                print(f"Error: {filename} is not a valid zip file.")
        
        if not extracted:
             # print(f"  No publications extracted from {filename}")
             continue
        
        count = 0
        for pub in extracted:
            title_norm = pub['title'].strip().lower()
            if title_norm and title_norm not in existing_titles:
                existing_titles.add(title_norm)
                new_pubs.append(pub)
                count += 1

    # Combine
    all_pubs = new_pubs
    
    # Write JSON logic removed. 
    # If we want to verify what happened:
    print(f"Processed {len(all_pubs)} unique publications from source files.")

    # Enrichment Step
    print(" Enriching with citation counts...")
    cache = load_metadata_cache()
    start_cache_len = len(cache)
    updates_count = 0
    
    # Pre-categorize all pubs with available data (XML + existing Cache)
    # This ensures tags are present even if API fetching is interrupted
    for pub in all_pubs:
        url = pub.get('url', '')
        doi = None
        s2_fields = []
        abstract = ""
        
        if 'doi.org/' in url:
            doi = url.split('doi.org/')[-1]
            if doi in cache:
                s2_fields = cache[doi].get('s2_fields', [])
                abstract = cache[doi].get('abstract', "")
        else:
             title = pub.get('title', '')
             # Try to find by title in cache
             # (This is a simplified check, full check is in the main loop)
             cache_key = f"TITLE:{title.strip().lower()}"
             if cache_key in cache:
                 s2_fields = cache[cache_key].get('s2_fields', [])
                 abstract = cache[cache_key].get('abstract', "")

        pub['tags'] = categorize_publication(
            pub.get('title', ''), 
            abstract, 
            pub.get('keywords', []), 
            s2_fields
        )

    try:
        for pub in all_pubs:
            url = pub.get('url', '')
            doi = None
            
            if 'doi.org/' in url:
                doi = url.split('doi.org/')[-1]
                # Fetch by DOI
                citations = fetch_citation_count(doi, cache)
                if citations is not None:
                    pub['citations'] = citations
                    # If we have an abstract/fields in cache, add it to pub for categorization
                    if doi in cache:
                         if 'abstract' in cache[doi]:
                            pub['abstract'] = cache[doi]['abstract']
                         if 's2_fields' in cache[doi]:
                            pub['s2_fields'] = cache[doi]['s2_fields']
                
                # Check if cache size changed (simple heuristic or explicit tracking)
                if len(cache) > start_cache_len + updates_count:
                    updates_count += 1
                    if updates_count % 5 == 0:
                        save_metadata_cache(cache)
                        print(f"  [Autosave] Cache updated with {updates_count} new entries so far...")
    
            else:
                # No DOI in Lattes — try to find it via Crossref first
                title = pub.get('title', '')
                crossref_doi = get_doi_from_title(title)
                
                # get_doi_from_title returns error strings on failure, so validate
                if crossref_doi and not crossref_doi.startswith("DOI not") and not crossref_doi.startswith("No matching") and not crossref_doi.startswith("An error"):
                    print(f"  Crossref DOI found for \"{title[:40]}...\": {crossref_doi}")
                    pub['url'] = f"https://doi.org/{crossref_doi}"
                    citations = fetch_citation_count(crossref_doi, cache)
                    if citations is not None:
                        pub['citations'] = citations
                        if crossref_doi in cache:
                            pub['abstract'] = cache[crossref_doi].get('abstract', '')
                            pub['s2_fields'] = cache[crossref_doi].get('s2_fields', [])
                else:
                    # Last resort: Search by Title on Semantic Scholar
                    data = fetch_data_by_title(title, cache)
                    if data:
                        pub['citations'] = data.get('citations')
                        pub['abstract'] = data.get('abstract')
                        pub['s2_fields'] = data.get('s2_fields')
                
                # Check for cache updates
                if len(cache) > start_cache_len + updates_count:
                    updates_count += 1
                    if updates_count % 5 == 0:
                        save_metadata_cache(cache)
                        print(f"  [Autosave] Cache updated with {updates_count} new entries so far...")
    
            # Re-Categorize with new data if available
            # (Only strictly necessary if we just fetched new data, but cheap to redo)
            tags = categorize_publication(
                pub.get('title', ''), 
                pub.get('abstract', ''), 
                pub.get('keywords', []), 
                pub.get('s2_fields', [])
            )
            pub['tags'] = tags
                
    except KeyboardInterrupt:
        print("\nInterrupted! Saving cache and generating partial HTML...")
        save_metadata_cache(cache)
        print("Cache saved.")
        # Don't return, allow flow to proceed to HTML injection
        pass

    if len(cache) > start_cache_len:
        save_metadata_cache(cache)
        print(f"Updated cache with {len(cache) - start_cache_len} new entries.")

    # Inject into HTML
    inject_html_into_template(all_pubs)

if __name__ == "__main__":
    main()
