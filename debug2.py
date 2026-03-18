import sys
sys.path.insert(0, '.')
from src.inverted_index import InvertedIndex
import jieba

print("Testing tokenization of content:")
content = "苹果公司发布了新款iPhone"
words = jieba.lcut(content)
print("Words:", words)
print("Stopwords loading...")
idx = InvertedIndex('resources/stopwords.txt', 'data/index')
print("Stopwords sample:", list(idx.stopwords)[:10])
print("Adding document")
idx.add_document('doc1', '苹果手机很好用', content)
print("Content index keys:", idx.index_content.keys())
print("Title index keys:", idx.index_title.keys())
print("Search for '苹果公司':", idx.search('苹果公司', field='content'))
print("Search for '发布':", idx.search('发布', field='content'))
print("Search for '苹果':", idx.search('苹果', field='title'))
print("Search for '手机':", idx.search('手机', field='title'))