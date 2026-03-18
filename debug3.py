import sys
sys.path.insert(0, '.')
from src.searcher import Searcher
from src.inverted_index import InvertedIndex
import os

# 清理
if os.path.exists("data/index"):
    import shutil
    shutil.rmtree("data/index")
os.makedirs("data/index", exist_ok=True)

# 创建搜索器（会构建索引）
print("初始化搜索器...")
searcher = Searcher()
print("搜索器索引文档数:", len(searcher.index.doc_ids))
print("内容索引键示例:", list(searcher.index.index_content.keys())[:5])
print("标题索引键示例:", list(searcher.index.index_title.keys())[:5])

# 搜索
print("\n搜索'苹果' (title):", searcher.index.search('苹果', field='title'))
print("搜索'手机' (title):", searcher.index.search('手机', field='title'))
print("搜索'苹果公司' (content):", searcher.index.search('苹果公司', field='content'))
print("搜索'华为' (content):", searcher.index.search('华为', field='content'))