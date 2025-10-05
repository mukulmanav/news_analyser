#%%
from langchain_community.document_loaders.csv_loader import CSVLoader

#%%
#loading the data
loader = CSVLoader(
    file_path="filtered_news.csv"
)
data = loader.load()
# %%
data[0]

# %%
type(data)
# %%
data

# %%
#converting list into string
combined_text = "\n\n".join(doc.page_content for doc in data)
# %%
type(combined_text)
# %%
#creating chunks
from langchain_text_splitters import CharacterTextSplitter
text_splitter = CharacterTextSplitter.from_tiktoken_encoder(
    encoding_name="cl100k_base", chunk_size=100, chunk_overlap=0
)
texts = text_splitter.split_text(combined_text)
# %%
type(texts[0])
# %%
texts[0]
# %%
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_core.documents import Document
# %%
#Create the vector store
vector_store = InMemoryVectorStore(embedding=HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2"))

# %%
# %%
#embedded the data
vector_store.add_texts(texts)
# %%
#retrieval
retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 2})

query = "obama"
docs = retriever.invoke(query)
result=""
for doc in docs:
    result=doc.page_content
    print("Content:", doc.page_content)
    

# %%
#initalizing summarization model
from transformers import pipeline
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

# %%
result
# %%
lines=result.split('\n')
# %%
summary_text=""
for line in lines:
    if line.lower().startswith("summary:"):
        summary_text = line[len("summary:"):].strip()
        break


# %%
summary_text=summarizer(summary_text,min_length=10,max_length=15)
# %%
summary_text[0]['summary_text']
# %%
