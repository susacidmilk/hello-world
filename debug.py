import sys
sys.path.insert(0, '.')
from src.inverted_index import InvertedIndex
import jieba

print("测试分词")
print(jieba.lcut("苹果公司发布了新款iPhone"))

idx = InvertedIndex('resources/stopwords.txt', 'data/index')
print("停用词:", idx.stopwords)
print("添加文档")
idx.add_document('doc1', '苹果手机很好用', '苹果公司发布了新款iPhone')
print("索引内容键:", list(idx.index_content.keys()))
print("索引标题键:", list(idx.index_title.keys()))
print("苹果在内容中?", '苹果' in idx.index_content)
print("苹果在标题中?", '苹果' in idx.index_title)
if '苹果' in idx.index_content:
    print("苹果的条目:", idx.index_content['苹果'])
    print("doc1的TF:", idx.index_content['苹果'].get('doc1', '无'))
print("正向索引内容:", idx.doc_content_words.get('doc1', {}))
print("正向索引标题:", idx.doc_title_words.get('doc1', {}))