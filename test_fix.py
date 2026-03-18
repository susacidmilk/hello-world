import sys
sys.path.insert(0, '.')
from src.document_manager import DocumentManager
from src.searcher import Searcher
import os
import shutil

# 清理
if os.path.exists("data/docs"):
    shutil.rmtree("data/docs")
if os.path.exists("data/index"):
    shutil.rmtree("data/index")
os.makedirs("data/docs", exist_ok=True)
os.makedirs("data/index", exist_ok=True)

dm = DocumentManager()
print("添加文档...")
doc_id = dm.add_document("测试标题", "作者", "测试内容包含一些关键词")
print(f"文档ID: {doc_id}")

searcher = Searcher()
print("搜索器索引文档ID:", searcher.index.doc_ids)
print("搜索器索引内容键:", list(searcher.index.index_content.keys()))

results = searcher.search("测试", top_k=5)
print("搜索结果:", results)
if results:
    print("成功！")
else:
    print("失败！")