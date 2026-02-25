from habanero import Crossref

def get_doi_from_title(article_title):
    """
    Retrieves the DOI for an article title using the Crossref API via habanero.
    """
    cr = Crossref()
    # Query for works matching the title
    # Using rows=1 to get the most relevant result
    # It is often helpful to include the author's name or year for better accuracy.
    try:
        results = cr.works(query=article_title, rows=1)
        
        # Check if any items were returned
        if results['message']['items']:
            # The most relevant result is the first one in the 'items' list
            item = results['message']['items'][0]
            if 'DOI' in item:
                return item['DOI']
            else:
                return "DOI not found for this article."
        else:
            return "No matching articles found."
            
    except Exception as e:
        return f"An error occurred: {e}"

# Example Usage:
title = "qleveranswering-pucrs at semeval-2025 task 8: exploring llm agents, code generation and correction for table question answering" # Example title from search results
doi = get_doi_from_title(title)
print(f"The DOI for the article is: {doi}")
