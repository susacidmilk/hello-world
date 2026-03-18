import sys
sys.path.insert(0, '.')
from src.inverted_index import InvertedIndex
import os
import shutil

# 清理
if os.path.exists("data/index"):
    shutil.rmtree("data/index")
os.makedirs("data/index", exist_ok=True)

idx = InvertedIndex(stopwords_file="resources/stopwords.txt",
                    index_dir="data/index")
idx.add_document("doc1", "测试标题", "测试内容")
print("添加后文档ID:", idx.doc_ids)
print("尝试保存...")
try:
    idx.save()
    print("保存完成")
except Exception as e:
    print("保存错误:", e)
    import traceback
    traceback.print_exc()

# 检查文件
filepath = os.path.join("data/index", "inverted_index.json")
if os.path.exists(filepath):
    print("文件存在，大小:", os.path.getsize(filepath))
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        print("内容预览:", content[:200])
else:
    print("文件不存在")