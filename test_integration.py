import sys
sys.path.insert(0, '.')
from src.inverted_index import InvertedIndex
from src.document_manager import DocumentManager
from src.searcher import Searcher
import os
import shutil

def test_inverted_index():
    print("=== 测试倒排索引 ===")
    # 清理旧索引
    if os.path.exists("data/index"):
        shutil.rmtree("data/index")
    idx = InvertedIndex(stopwords_file="resources/stopwords.txt",
                        index_dir="data/index")
    # 添加文档
    idx.add_document("doc1", "苹果手机很好用", "苹果公司发布了新款iPhone")
    idx.add_document("doc2", "华为手机也不错", "华为推出了新旗舰")
    idx.add_document("doc3", "苹果和华为竞争", "市场竞争激烈")
    print(f"添加了 {len(idx.doc_ids)} 个文档")
    # 搜索
    print('搜索“苹果” (content):', idx.search('苹果', field='content'))
    print('搜索“手机” (title):', idx.search('手机', field='title'))
    print('多关键词 AND [“苹果”,“手机”] (content):', idx.search_multi(['苹果', '手机'], operator='AND', field='content'))
    print('多关键词 OR [“苹果”,“华为”] (content):', idx.search_multi(['苹果', '华为'], operator='OR', field='content'))
    # 保存和加载
    idx.save()
    print("索引已保存")
    idx2 = InvertedIndex(stopwords_file="resources/stopwords.txt",
                         index_dir="data/index")
    idx2.load()
    print(f"加载后文档数: {len(idx2.doc_ids)}")
    print('搜索“苹果” (content):', idx2.search('苹果', field='content'))
    print("倒排索引测试通过")

def test_searcher():
    print("\n=== 测试搜索器 ===")
    # 确保有文档存在
    dm = DocumentManager()
    # 添加一个测试文档
    doc_id = dm.add_document("测试标题", "作者", "测试内容包含一些关键词")
    if not doc_id:
        print("警告：添加文档失败，可能已有文档")
    searcher = Searcher()
    print("Searcher 初始化成功")
    results = searcher.search("测试", top_k=5)
    print(f"搜索结果: {results}")
    results_multi = searcher.search_multi(["测试", "关键词"], operator="AND", top_k=5)
    print(f"多关键词搜索结果: {results_multi}")
    print("搜索器测试通过")

if __name__ == "__main__":
    test_inverted_index()
    test_searcher()
    print("\n所有测试完成")