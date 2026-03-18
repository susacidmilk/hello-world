import sys
sys.path.insert(0, '.')
from src.searcher import Searcher
from src.document_manager import DocumentManager
import os
import shutil

def cleanup():
    """清理测试数据"""
    if os.path.exists("data/docs"):
        shutil.rmtree("data/docs")
    if os.path.exists("data/index"):
        shutil.rmtree("data/index")
    os.makedirs("data/docs", exist_ok=True)
    os.makedirs("data/index", exist_ok=True)

def main():
    print("=== 最终集成测试 ===")
    cleanup()
    
    # 创建文档管理器并添加文档
    dm = DocumentManager()
    doc_id1 = dm.add_document("苹果手机评测", "作者A", "苹果公司发布了新款iPhone，性能强劲。")
    doc_id2 = dm.add_document("华为手机新闻", "作者B", "华为推出了新旗舰，拍照效果优秀。")
    doc_id3 = dm.add_document("市场竞争分析", "作者C", "苹果和华为在高端市场竞争激烈。")
    print(f"添加了3个文档: {doc_id1}, {doc_id2}, {doc_id3}")
    
    # 初始化搜索器（将构建索引）
    searcher = Searcher()
    print("搜索器初始化完成")
    
    # 单关键词搜索
    print("\n1. 搜索'苹果' (content):")
    results = searcher.search("苹果", field="content", top_k=5)
    for r in results:
        print(f"  文档: {r['title']} - 预览: {r['preview'][:50]}...")
    
    print("\n2. 搜索'手机' (title):")
    results = searcher.search("手机", field="title", top_k=5)
    for r in results:
        print(f"  文档: {r['title']} - 作者: {r['author']}")
    
    # 多关键词AND
    print("\n3. 多关键词AND ['苹果','华为'] (content):")
    results = searcher.search_multi(["苹果", "华为"], operator="AND", field="content", top_k=5)
    for r in results:
        print(f"  文档: {r['title']}")
    
    # 多关键词OR
    print("\n4. 多关键词OR ['苹果','华为'] (content):")
    results = searcher.search_multi(["苹果", "华为"], operator="OR", field="content", top_k=5)
    for r in results:
        print(f"  文档: {r['title']}")
    
    # 保存和加载测试
    print("\n5. 测试索引持久化...")
    searcher.index.save()
    print("   索引已保存")
    # 创建新的搜索器实例（应加载索引）
    searcher2 = Searcher()
    print("   新搜索器加载完成")
    results2 = searcher2.search("苹果", field="content", top_k=1)
    if results2:
        print(f"   加载后搜索'苹果'成功，找到 {len(results2)} 个结果")
    else:
        print("   警告：加载后未找到结果")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    main()