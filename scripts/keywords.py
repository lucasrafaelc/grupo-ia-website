import json
import math
import nltk
import os

from textblob import TextBlob as tb
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.util import ngrams

CACHE_FILE = 'publications_metadata.json'

def tf(word, blob):
    return blob.words.count(word) / len(blob.words)

def n_containing(word, bloblist):
    return sum(1 for blob in bloblist if word in blob.words)

def idf(word, bloblist):
    return math.log(len(bloblist) / (1 + n_containing(word, bloblist)))

def tfidf(word, blob, bloblist):
    return tf(word, blob) * idf(word, bloblist)

def load_metadata_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def remove_stopwords(text):
    # Convert text to lowercase and tokenize (split into words)
    # Tokenization is important to separate punctuation and handle word boundaries correctly
    words = word_tokenize(text.lower())

    # Get the set of English stopwords for fast lookup
    # Using a set is more efficient than a list for membership checking
    stop_words = set(stopwords.words('english'))

    # Filter out the stopwords using list comprehension
    filtered_words = [word for word in words if word not in stop_words and word.isalnum()]

    # Join the filtered words back into a sentence (optional)
    cleaned_text = ' '.join(filtered_words)
    return cleaned_text

def bigramas_trigramas(text):
    try:
        nltk.data.find('tokenizers/punkt')
    except nltk.downloader.DownloadError:
        nltk.download('punkt')

    # Tokenize the text into words
    tokens = nltk.word_tokenize(text)

    # Generate bigrams (n=2)
    bigrams_list = list(ngrams(tokens, 2))
    #print("Bigrams:", bigrams_list)

    # Generate trigrams (n=3)
    trigrams_list = list(ngrams(tokens, 3))
    #print("Trigrams:", trigrams_list)
    
    return bigrams_list + trigrams_list

if __name__ == "__main__":
    dados = load_metadata_cache()
    
    documentos = []
    for chave, valor in dados.items():
        resumo = valor['abstract']
        if resumo != "" and resumo is not None:
            resumo = remove_stopwords(resumo)
            doc = tb(resumo)
            documentos.append(doc)
            print(doc)
            print()
            
            bigramas_trigramas(resumo)
    
    for i, blob in enumerate(documentos):
        print("Top words in document {}".format(i + 1))
        scores = {word: tfidf(word, blob, documentos) for word in blob.words}
        sorted_words = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        for word, score in sorted_words[:3]:
            print("\tWord: {}, TF-IDF: {}".format(word, round(score, 5)))
            
    