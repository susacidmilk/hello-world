"""
校园文档搜索系统 - 主程序
命令行交互式菜单，支持文档管理和搜索。
"""
import sys
import os
import json
from src.document_manager import DocumentManager
from src.inverted_index import InvertedIndex
from src.searcher import Searcher

def load_config(config_path="config.json"):
    """加载配置文件"""
    import sys
    # 如果是 PyInstaller 打包环境，尝试从 _MEIPASS 中获取资源
    if hasattr(sys, '_MEIPASS'):
        base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        possible_path = os.path.join(base_path, config_path)
        if os.path.exists(possible_path):
            config_path = possible_path
    if not os.path.exists(config_path):
        print(f"警告：配置文件 {config_path} 不存在，使用默认配置。")
        return {}
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config
    except (json.JSONDecodeError, IOError) as e:
        print(f"错误：读取配置文件失败: {e}")
        return {}

def initialize_components(config):
    """根据配置初始化各个组件"""
    docs_dir = config.get("docs_dir", "data/docs")
    index_dir = config.get("index_dir", "data/index")
    stopwords_file = config.get("stopwords_file", "resources/stopwords.txt")
    metadata_file = config.get("metadata_file", "data/docs_metadata.json")

    # 创建文档管理器
    dm_config = {
        "docs_dir": docs_dir,
        "metadata_file": metadata_file
    }
    dm = DocumentManager(docs_dir=docs_dir, config=dm_config)
    print(f"文档管理器初始化完成，文档目录: {docs_dir}")

    # 创建倒排索引
    ii = InvertedIndex(stopwords_file=stopwords_file, index_dir=index_dir)
    # 尝试加载现有索引
    ii.load()
    print(f"倒排索引初始化完成，索引目录: {index_dir}")

    # 创建搜索器（传入已有的dm和ii）
    searcher = Searcher(document_manager=dm, inverted_index=ii)
    print("搜索器初始化完成")

    return dm, ii, searcher

def print_menu():
    """打印主菜单"""
    print("\n" + "="*40)
    print("校园文档搜索系统 v2")
    print("="*40)
    print("1. 添加文档（手动输入或导入txt文件）")
    print("2. 删除文档")
    print("3. 更新文档")
    print("4. 列出文档（分页）")
    print("5. 构建/重建索引")
    print("6. 搜索（单关键词、多关键词）")
    print("7. 退出")
    print("="*40)

def handle_add_document(dm, ii):
    """处理添加文档"""
    print("\n--- 添加文档 ---")
    print("请选择添加方式:")
    print("  1. 手动输入")
    print("  2. 导入txt文件")
    print("  3. 批量导入文件夹中的所有txt文件")
    choice = input("请输入选项 (1/2/3): ").strip()
    if choice == "1":
        title = input("请输入文档标题: ").strip()
        author = input("请输入作者（可选，直接回车跳过）: ").strip()
        if not author:
            author = ""
        print("请输入文档内容（输入空行结束）:")
        lines = []
        while True:
            line = input()
            if line == "":
                break
            lines.append(line)
        content = "\n".join(lines)
        if not title or not content:
            print("错误：标题和内容不能为空")
            return
        doc_id = dm.add_document(title, author, content)
        if doc_id:
            print(f"文档添加成功，ID: {doc_id}")
            # 更新索引
            ii.add_document(doc_id, title, content)
            print("索引已更新")
        else:
            print("文档添加失败，可能由于文件写入权限或磁盘空间不足")
    elif choice == "2":
        filepath = input("请输入txt文件路径（相对或绝对路径）: ").strip()
        if not os.path.exists(filepath):
            print("错误：文件不存在")
            return
        title = input("请输入文档标题（留空则使用文件名）: ").strip()
        author = input("请输入作者（可选）: ").strip()
        if not title:
            title = None
        if not author:
            author = None
        doc_id = dm.import_from_txt(filepath, title, author)
        if doc_id:
            print(f"文档导入成功，ID: {doc_id}")
            # 需要获取文档内容以更新索引
            doc = dm.get_document(doc_id)
            if doc:
                ii.add_document(doc_id, doc.get("title", ""), doc.get("content", ""))
                print("索引已更新")
        else:
            print("文档导入失败，可能文件格式不支持或读取错误")
    elif choice == "3":
        dir_path = input("请输入文件夹路径（相对或绝对路径）: ").strip()
        if not os.path.isdir(dir_path):
            print("错误：文件夹不存在或不是目录")
            return
        print("正在批量导入...")
        imported_ids = dm.import_batch(dir_path)
        if not imported_ids:
            print("没有找到任何txt文件，或导入失败")
            return
        print(f"成功导入 {len(imported_ids)} 个文档")
        # 为每个导入的文档更新索引
        for doc_id in imported_ids:
            doc = dm.get_document(doc_id)
            if doc:
                ii.add_document(doc_id, doc.get("title", ""), doc.get("content", ""))
        print("索引已更新")
    else:
        print("无效选项")

def handle_delete_document(dm, ii):
    """处理删除文档"""
    print("\n--- 删除文档 ---")
    partial_id = input("请输入要删除的文档ID（支持部分匹配）: ").strip()
    if not partial_id:
        print("输入不能为空")
        return
    if partial_id in dm.metadata:
        matches = [partial_id]
    else:
        matches = dm.find_documents_by_partial_id(partial_id)
        if not matches:
            print("未找到匹配的文档")
            return
        if len(matches) > 1:
            print(f"找到 {len(matches)} 个匹配的文档:")
            for i, doc_id in enumerate(matches, 1):
                doc = dm.get_document(doc_id)
                title = doc.get("title", "无标题") if doc else "未知"
                print(f"  {i}. {doc_id} - {title}")
            choice = input("请输入要删除的文档编号（输入0取消）: ").strip()
            if not choice.isdigit():
                print("输入无效，取消删除")
                return
            idx = int(choice)
            if idx == 0:
                print("取消删除")
                return
            if idx < 1 or idx > len(matches):
                print("编号超出范围，取消删除")
                return
            matches = [matches[idx - 1]]
        else:
            # 只有一个匹配
            pass
    doc_id = matches[0]
    doc = dm.get_document(doc_id)
    title = doc.get("title", "无标题") if doc else "未知"
    confirm = input(f"确认删除文档 {doc_id} ({title})？(y/N): ").strip().lower()
    if confirm != 'y':
        print("取消删除")
        return
    success = dm.delete_document(doc_id)
    if success:
        ii.delete_document(doc_id)
        print("文档删除成功，索引已更新")
    else:
        print("文档删除失败（可能ID不存在）")

def handle_update_document(dm, ii):
    """处理更新文档"""
    print("\n--- 更新文档 ---")
    doc_id = input("请输入要更新的文档ID: ").strip()
    if not doc_id:
        print("输入不能为空")
        return
    doc = dm.get_document(doc_id)
    if not doc:
        print("文档不存在")
        return
    print(f"当前标题: {doc.get('title')}")
    print(f"当前作者: {doc.get('author')}")
    print("请输入新信息（留空表示保持不变）:")
    new_title = input("新标题: ").strip()
    new_author = input("新作者: ").strip()
    print("是否更新内容？(y/N): ")
    update_content = input().strip().lower() == 'y'
    new_content = None
    if update_content:
        print("请输入新内容（输入空行结束）:")
        lines = []
        while True:
            line = input()
            if line == "":
                break
            lines.append(line)
        new_content = "\n".join(lines)
    success = dm.update_document(doc_id,
                                 title=new_title if new_title else None,
                                 author=new_author if new_author else None,
                                 content=new_content)
    if success:
        updated = dm.get_document(doc_id)
        if updated:
            ii.update_document(doc_id, updated.get("title", ""), updated.get("content", ""))
            print("文档更新成功，索引已更新")
        else:
            print("文档更新成功，但索引更新失败（无法获取更新后文档）")
    else:
        print("文档更新失败")

def handle_list_documents(dm):
    """分页列出文档"""
    print("\n--- 列出文档 ---")
    page_input = input("请输入页码（默认为1）: ").strip()
    per_page_input = input("请输入每页显示数量（默认为10）: ").strip()
    try:
        page = int(page_input) if page_input else 1
        per_page = int(per_page_input) if per_page_input else 10
        if page < 1:
            print("页码必须大于0，使用默认值1")
            page = 1
        if per_page < 1:
            print("每页数量必须大于0，使用默认值10")
            per_page = 10
    except ValueError:
        print("输入无效，使用默认值")
        page = 1
        per_page = 10
    result = dm.list_documents(page=page, per_page=per_page)
    total = result["total"]
    documents = result["documents"]
    print(f"文档总数: {total}")
    print(f"第 {page} 页，每页 {per_page} 条")
    if not documents:
        print("本页无文档")
        return
    for i, doc in enumerate(documents, start=1):
        print(f"{i}. ID: {doc.get('id')}")
        print(f"   标题: {doc.get('title')}")
        print(f"   作者: {doc.get('author')}")
        print(f"   上传时间: {doc.get('upload_time')}")
        print(f"   大小: {doc.get('size', 0)} 字符")
        print()

def handle_build_index(dm, ii):
    """构建或重建索引"""
    print("\n--- 构建/重建索引 ---")
    confirm = input("这将重新构建所有文档的索引，确认吗？(y/N): ").strip().lower()
    if confirm != 'y':
        print("取消操作")
        return
    # 清空现有索引
    ii.index_title.clear()
    ii.index_content.clear()
    ii.doc_title_words.clear()
    ii.doc_content_words.clear()
    ii.doc_ids.clear()
    # 重新构建
    ii.build_from_documents(dm)
    ii.save()
    print(f"索引构建完成，共处理 {len(ii.doc_ids)} 个文档")

def handle_search(searcher):
    """处理搜索"""
    print("\n--- 搜索 ---")
    query = input("请输入查询语句（支持AND/OR，例如：'python AND 教程'）: ").strip()
    if not query:
        print("查询不能为空")
        return
    try:
        searcher.search_and_display(query)
    except Exception as e:
        print(f"搜索过程中发生错误: {e}")
        import traceback
        traceback.print_exc()

def main():
    """主函数"""
    print("正在初始化系统...")
    config = load_config()
    dm, ii, searcher = initialize_components(config)

    while True:
        print_menu()
        choice = input("请选择操作 (1-7): ").strip()
        if choice == "1":
            handle_add_document(dm, ii)
        elif choice == "2":
            handle_delete_document(dm, ii)
        elif choice == "3":
            handle_update_document(dm, ii)
        elif choice == "4":
            handle_list_documents(dm)
        elif choice == "5":
            handle_build_index(dm, ii)
        elif choice == "6":
            handle_search(searcher)
        elif choice == "7":
            print("感谢使用，再见！")
            break
        else:
            print("无效选项，请重新输入")
        # 暂停一下，让用户看清结果
        input("\n按回车键继续...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n程序被中断")
        sys.exit(0)
    except Exception as e:
        print(f"发生未预期错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)