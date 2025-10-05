#%%
import requests
from bs4 import BeautifulSoup 
import pandas as pd 
import os
import datetime

# %%
categories = {
    'World': 'https://www.bbc.com/news/world',
    'Business': 'https://www.bbc.com/news/business',
    'Technology': 'https://www.bbc.com/news/technology',
    'Science': 'https://www.bbc.com/news/science_and_environment',
    'Health': 'https://www.bbc.com/news/health',
    'Sport': 'https://www.bbc.com/sport',
}

# %%
all_articles = []
seen = set()

for category, url in categories.items():
    print(f"Scraping category: {category}")
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')

    articles = soup.find_all('div')

    for article in articles:
        headline_tag = article.find(['h3', 'h2'])
        link_tag = article.find('a')

        if not headline_tag:
            continue

        headline = headline_tag.get_text(strip=True)
        link = link_tag['href'] if link_tag and link_tag.has_attr('href') else None
        if link and link.startswith('/'):
            link = 'https://www.bbc.com' + link

        # Skip duplicates
        if (headline, link) in seen:
            continue
        seen.add((headline, link))

        # Fetch full article content
        summary = None
        if link:
            try:
                link_response = requests.get(link)
                link_soup = BeautifulSoup(link_response.text, 'html.parser')
                paragraphs = link_soup.find_all('p')
                summary = ' '.join(p.get_text(strip=True) for p in paragraphs )
            except Exception as e:
                print(f"Error fetching article from {link}: {e}")
                continue

        # Only include articles with decent content length
        if summary and len(summary.split()) >= 50:
            all_articles.append({
                'category': category,
                'headline': headline,
                'summary': summary,  # contains full article text
                'link': link,
                'scraped_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            
# %%
df = pd.DataFrame(all_articles)
# %%
if 'summary' not in df.columns:
    print("No summary column found — skipping filtering step.")
else:
    df_filtered = df[
        (~(df['summary'] == 'No summary available')) &
        (df['summary'].apply(lambda x: len(str(x).split())) >= 10) &
        (~df['headline'].str.match(r'(?i)^find', na=False)) &
        (~df['summary'].str.match(r'(?i)^find', na=False))
    ]

df_filtered.drop_duplicates(subset=['headline', 'link'], inplace=True)

# %%
file_path = "filtered_news.csv"
write_header = not os.path.exists(file_path)

df_filtered.to_csv("filtered_news.csv", mode='a', header=write_header, index=False)

# %%
seen
# %%
