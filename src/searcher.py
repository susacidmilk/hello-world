"""
搜索器模块
整合索引和文档管理器，提供搜索接口。
"""

from .inverted_index import InvertedIndex
from .document_manager import DocumentManager
import os
from typing import List, Dict, Any, Optional


class Searcher:
    def __init__(self, document_manager=None, inverted_index=None,
                 docs_dir='data/docs', index_dir='data/index',
                 stopwords_file='resources/stopwords.txt'):
        """
        初始化搜索器。

        有两种使用方式：
        1. 传入已有的document_manager和inverted_index实例。
        2. 使用目录参数自动创建实例（向后兼容）。

        :param document_manager: DocumentManager实例，如果为None则自动创建
        :param inverted_index: InvertedIndex实例，如果为None则自动创建
        :param docs_dir: 文档存储目录（仅当document_manager为None时使用）
        :param index_dir: 索引存储目录（仅当inverted_index为None时使用）
        :param stopwords_file: 停用词文件路径（仅当inverted_index为None时使用）
        """
        # 保存参数用于可能的重建
        self.docs_dir = docs_dir
        self.index_dir = index_dir
        self.stopwords_file = stopwords_file

        if document_manager is None:
            self.dm = DocumentManager(docs_dir)
        else:
            self.dm = document_manager

        if inverted_index is None:
            self.index = InvertedIndex(stopwords_file=stopwords_file,
                                       index_dir=index_dir)
            self.load_or_build_index()
        else:
            self.index = inverted_index

    def load_or_build_index(self):
        """
        如果存在索引文件则加载，否则构建新索引。
        """
        # 倒排索引的保存文件路径由 InvertedIndex 内部决定（index_dir/inverted_index.json）
        # 检查文件是否存在
        import os
        index_file = os.path.join(self.index_dir, "inverted_index.json")
        if os.path.exists(index_file):
            self.index.load()
            print("加载现有索引...")
        else:
            print("索引文件不存在，构建新索引...")
            self.build_index()
            self.index.save()
            print("索引构建完成并已保存。")

    def build_index(self):
        """
        扫描所有文档并构建索引（使用文档管理器的元数据获取标题和内容）。
        """
        # 使用文档管理器的 build_from_documents 方法
        self.index.build_from_documents(self.dm)
        print(f"索引构建完成，共处理 {len(self.index.doc_ids)} 个文档")

    def search(self, query, field="content", top_k=10):
        """
        执行搜索，返回文档内容和元数据（向后兼容方法）。

        :param query: 查询字符串（单关键词）
        :param field: 搜索字段，可选 "title" 或 "content"
        :param top_k: 返回结果数量
        :return: 结果列表，每个元素是包含文档ID、标题和预览的字典
        """
        doc_ids = self.index.search(query, field=field)
        if top_k > 0:
            doc_ids = doc_ids[:top_k]
        results = []
        for doc_id in doc_ids:
            doc = self.dm.get_document(doc_id)
            if doc is None:
                continue
            preview = doc.get("content", "")
            if len(preview) > 200:
                preview = preview[:200] + "..."
            results.append({
                'doc_id': doc_id,
                'title': doc.get("title", ""),
                'author': doc.get("author", ""),
                'upload_time': doc.get("upload_time", ""),
                'preview': preview
            })
        return results

    def search_single(self, keyword, field="content", sort_by="tf"):
        """
        单关键词搜索，返回文档信息和匹配词频。

        :param keyword: 关键词
        :param field: 搜索字段，可选 "title" 或 "content"
        :param sort_by: 排序方式，目前仅支持 "tf"（词频降序）
        :return: 列表，每个元素是包含文档信息和匹配词频的字典
        """
        # 获取对应的倒排表
        if field == "title":
            index_dict = self.index.index_title
        elif field == "content":
            index_dict = self.index.index_content
        else:
            raise ValueError('field 必须是 "title" 或 "content"')

        if keyword not in index_dict:
            return []

        # 获取文档ID到tf的映射
        doc_tf = index_dict[keyword]  # {doc_id: {"tf": int, "positions": List[int]}}
        # 转换为列表并按tf排序
        items = list(doc_tf.items())
        if sort_by == "tf":
            items.sort(key=lambda x: x[1]["tf"], reverse=True)
        # 其他排序方式可扩展

        results = []
        for doc_id, info in items:
            doc = self.dm.get_document(doc_id)
            if doc is None:
                continue
            preview = doc.get("content", "")
            if len(preview) > 200:
                preview = preview[:200] + "..."
            results.append({
                "doc_id": doc_id,
                "title": doc.get("title", ""),
                "author": doc.get("author", ""),
                "upload_time": doc.get("upload_time", ""),
                "content": doc.get("content", ""),
                "preview": preview,
                "tf": info["tf"],
                "positions": info.get("positions", [])
            })
        return results

    def search_multi(self, keywords, operator="AND", field="content", sort_by="tf", top_k=None):
        """
        多关键词组合搜索，返回文档信息和总词频。

        :param keywords: 关键词列表
        :param operator: 操作符，"AND" 或 "OR"
        :param field: 搜索字段，可选 "title" 或 "content"
        :param sort_by: 排序方式，目前仅支持 "tf"（总词频降序）
        :param top_k: 返回结果数量限制，None表示无限制
        :return: 列表，每个元素是包含文档信息和总词频的字典
        """
        if not keywords:
            return []

        # 获取对应的倒排表
        if field == "title":
            index_dict = self.index.index_title
        elif field == "content":
            index_dict = self.index.index_content
        else:
            raise ValueError('field 必须是 "title" 或 "content"')

        # 收集每个关键词的文档集合
        doc_sets = []
        doc_tf_maps = []
        for kw in keywords:
            if kw in index_dict:
                doc_tf = index_dict[kw]  # {doc_id: {tf, positions}}
                doc_sets.append(set(doc_tf.keys()))
                doc_tf_maps.append(doc_tf)
            else:
                doc_sets.append(set())
                doc_tf_maps.append({})

        if operator == "AND":
            # 取交集
            result_set = set.intersection(*doc_sets) if doc_sets else set()
        elif operator == "OR":
            # 取并集
            result_set = set.union(*doc_sets) if doc_sets else set()
        else:
            raise ValueError('operator 必须是 "AND" 或 "OR"')

        # 计算每个文档的总词频
        doc_total_tf = {}
        for doc_id in result_set:
            total_tf = 0
            for tf_map in doc_tf_maps:
                if doc_id in tf_map:
                    total_tf += tf_map[doc_id]["tf"]
            doc_total_tf[doc_id] = total_tf

        # 排序
        sorted_docs = sorted(doc_total_tf.items(), key=lambda x: x[1], reverse=True)

        # 应用top_k限制
        if top_k is not None and top_k > 0:
            sorted_docs = sorted_docs[:top_k]

        results = []
        for doc_id, total_tf in sorted_docs:
            doc = self.dm.get_document(doc_id)
            if doc is None:
                continue
            preview = doc.get("content", "")
            if len(preview) > 200:
                preview = preview[:200] + "..."
            results.append({
                "doc_id": doc_id,
                "title": doc.get("title", ""),
                "author": doc.get("author", ""),
                "upload_time": doc.get("upload_time", ""),
                "content": doc.get("content", ""),
                "preview": preview,
                "total_tf": total_tf,
                # 可选：包含每个关键词的tf
                "keyword_tf": {kw: (doc_tf_maps[i][doc_id]["tf"] if doc_id in doc_tf_maps[i] else 0)
                               for i, kw in enumerate(keywords)}
            })
        return results

    def extract_context(self, content, keyword, context_chars=50):
        """
        从内容中提取关键词出现的上下文片段。
        返回一个列表，每个元素是包含关键词的片段字符串。
        """
        if not content or not keyword:
            return []
        import re
        # 使用正则表达式查找所有出现位置（忽略大小写）
        pattern = re.compile(re.escape(keyword), re.IGNORECASE)
        matches = list(pattern.finditer(content))
        snippets = []
        for match in matches:
            start = match.start()
            end = match.end()
            # 扩展上下文
            snippet_start = max(0, start - context_chars)
            snippet_end = min(len(content), end + context_chars)
            snippet = content[snippet_start:snippet_end]
            # 如果截断，添加省略号
            if snippet_start > 0:
                snippet = "..." + snippet
            if snippet_end < len(content):
                snippet = snippet + "..."
            snippets.append(snippet)
        # 去重，保留前3个片段
        unique = []
        seen = set()
        for s in snippets:
            if s not in seen:
                seen.add(s)
                unique.append(s)
                if len(unique) >= 3:
                    break
        return unique

    def format_results(self, results, keywords=None):
        """
        格式化搜索结果用于显示。

        :param results: search_single 或 search_multi 返回的结果列表
        :param keywords: 关键词列表（可选），用于生成上下文片段
        :return: 格式化后的字符串列表
        """
        formatted = []
        for i, res in enumerate(results, 1):
            # 构建基本信息
            lines = [
                f"结果 {i}:",
                f"  文档ID: {res.get('doc_id', 'N/A')}",
                f"  标题: {res.get('title', 'N/A')}",
                f"  作者: {res.get('author', 'N/A')}",
                f"  上传时间: {res.get('upload_time', 'N/A')}",
            ]
            if 'tf' in res:
                lines.append(f"  匹配词频: {res['tf']}")
            if 'total_tf' in res:
                lines.append(f"  总词频: {res['total_tf']}")
            # 预览内容
            preview = res.get('preview', '')
            if not preview:
                content = res.get('content', '')
                preview = content[:200] + "..." if len(content) > 200 else content
            lines.append(f"  预览: {preview}")
            # 添加上下文片段（如果有关键词）
            if keywords:
                # 对于多关键词，我们显示每个关键词的上下文（只显示第一个关键词的片段）
                # 这里简化：使用第一个关键词
                keyword = keywords[0]
                content = res.get('content', '')
                if content:
                    snippets = self.extract_context(content, keyword, context_chars=50)
                    if snippets:
                        lines.append(f"  上下文片段（关键词 '{keyword}'）:")
                        for idx, snippet in enumerate(snippets, 1):
                            lines.append(f"    片段 {idx}: {snippet}")
            formatted.append("\n".join(lines))
        return formatted

    def search_and_display(self, query):
        """
        解析查询字符串，执行搜索并打印结果。

        查询解析简单实现：支持空格分隔的关键词，以及显式的 AND/OR 操作符。
        例如："python AND 教程" 将被解析为两个关键词，操作符为 AND。
        如果没有操作符，默认使用 AND。

        :param query: 查询字符串
        """
        # 简单解析
        original = query.strip()
        if not original:
            print("查询为空")
            return

        # 检查是否包含操作符（不区分大小写）
        lower = original.lower()
        if " and " in lower:
            parts = original.split(" AND ")
            keywords = [p.strip() for p in parts if p.strip()]
            operator = "AND"
        elif " or " in lower:
            parts = original.split(" OR ")
            keywords = [p.strip() for p in parts if p.strip()]
            operator = "OR"
        else:
            # 默认空格分隔，AND 操作
            keywords = [k.strip() for k in original.split() if k.strip()]
            operator = "AND"

        if not keywords:
            print("未提取到关键词")
            return

        print(f"解析结果: 关键词={keywords}, 操作符={operator}")

        # 执行搜索
        if len(keywords) == 1:
            results = self.search_single(keywords[0], field="content", sort_by="tf")
        else:
            results = self.search_multi(keywords, operator=operator, field="content", sort_by="tf")

        if not results:
            print("未找到相关文档。")
            return

        # 格式化并打印
        formatted = self.format_results(results, keywords=keywords)
        print(f"找到 {len(results)} 个相关文档：")
        for fmt in formatted:
            print(fmt)
            print()  # 空行分隔


if __name__ == '__main__':
    # 简单测试
    searcher = Searcher()
    print("搜索器初始化完成")
    print("尝试搜索'测试':", searcher.search("测试", top_k=5))
    print("尝试多关键词AND ['测试','关键词']:",
          searcher.search_multi(["测试", "关键词"], operator="AND", top_k=5))
    # 测试新方法
    print("\n--- 测试 search_single ---")
    single_results = searcher.search_single("测试")
    for res in single_results[:2]:
        print(res.get('doc_id'), res.get('tf'))
    print("\n--- 测试 search_and_display ---")
    searcher.search_and_display("测试")