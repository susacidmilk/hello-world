import sys
sys.path.insert(0, '.')
from src.document_manager import DocumentManager
from src.searcher import Searcher
import os
import shutil

# 清理数据目录
if os.path.exists("data/docs"):
    shutil.rmtree("data/docs")
if os.path.exists("data/index"):
    shutil.rmtree("data/index")
os.makedirs("data/docs", exist_ok=True)
os.makedirs("data/index", exist_ok=True)

dm = DocumentManager()
print("添加测试文档...")
doc_id = dm.add_document("测试标题", "作者", "测试内容包含一些关键词")
print(f"文档ID: {doc_id}")

searcher = Searcher()
print("搜索'测试'...")
results = searcher.search("测试", top_k=5)
print(f"结果: {results}")
if results:
    print("成功")
else:
    print("失败，检查索引")
    # 检查索引
    print("索引内容键:", list(searcher.index.index_content.keys()))
    # 分词
    from src.utils import tokenize, load_stopwords
    stopwords = load_stopwords("resources/stopwords.txt")
    print("分词'测试内容包含一些关键词':", tokenize("测试内容包含一些关键词", stopwords))