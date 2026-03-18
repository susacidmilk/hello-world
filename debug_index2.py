import sys
sys.path.insert(0, '.')
from src.document_manager import DocumentManager
from src.inverted_index import InvertedIndex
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
if doc_id is None:
    print("添加文档失败")
    sys.exit(1)
print(f"文档ID: {doc_id}")
print("元数据:", dm.metadata)

# 获取文档
doc = dm.get_document(doc_id)
if doc is None:
    print("获取文档失败")
    sys.exit(1)
print("获取的文档键:", list(doc.keys()))
print("标题:", doc.get('title'))
print("内容:", doc.get('content'))

# 初始化索引
idx = InvertedIndex(stopwords_file="resources/stopwords.txt",
                    index_dir="data/index")
print("构建索引...")
idx.build_from_documents(dm)
print("文档ID集合:", idx.doc_ids)
print("标题索引键:", list(idx.index_title.keys()))
print("内容索引键:", list(idx.index_content.keys()))

# 检查特定词
if '测试' in idx.index_content:
    print("'测试' 在内容索引中:", idx.index_content['测试'])
else:
    print("'测试' 不在内容索引中")
    # 查看分词
    from src.utils import tokenize, load_stopwords
    stopwords = load_stopwords("resources/stopwords.txt")
    print("分词内容:", tokenize(doc.get('content', ''), stopwords))
    print("分词标题:", tokenize(doc.get('title', ''), stopwords))