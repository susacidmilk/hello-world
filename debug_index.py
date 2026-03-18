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
print("添加文档...")
idx.add_document("doc1", "苹果手机很好用", "苹果公司发布了新款iPhone")
idx.add_document("doc2", "华为手机也不错", "华为推出了新旗舰")
idx.add_document("doc3", "苹果和华为竞争", "市场竞争激烈")

print("索引内容:")
print("index_title keys:", list(idx.index_title.keys()))
print("index_content keys:", list(idx.index_content.keys()))

# 检查特定词
word = "苹果"
if word in idx.index_content:
    print(f"'{word}' 在 index_content 中:", idx.index_content[word])
else:
    print(f"'{word}' 不在 index_content 中")
    # 查看分词结果
    from src.utils import tokenize
    from src.utils import load_stopwords
    stopwords = load_stopwords("resources/stopwords.txt")
    print("分词 '苹果公司发布了新款iPhone':", tokenize("苹果公司发布了新款iPhone", stopwords))
    print("分词 '苹果手机很好用':", tokenize("苹果手机很好用", stopwords))

# 搜索
print("搜索'苹果' (content):", idx.search('苹果', field='content'))
print("搜索'苹果' (title):", idx.search('苹果', field='title'))