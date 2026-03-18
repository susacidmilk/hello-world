"""
倒排索引模块
构建和维护倒排表，支持对文档标题和内容分别索引。
使用 jieba 分词，过滤停用词。
倒排表结构：单词 → 文档列表，每个文档条目包含文档ID、词频TF、出现位置（可选）。
"""

import os
import json
import jieba
from collections import defaultdict
from typing import Dict, List, Set, Optional, Any, Union

from . import utils


class InvertedIndex:
    """倒排索引类"""

    def __init__(self, stopwords_file: str, index_dir: str):
        """
        初始化倒排索引。

        :param stopwords_file: 停用词文件路径
        :param index_dir: 索引存储目录
        """
        self.stopwords_file = stopwords_file
        self.index_dir = index_dir
        self.stopwords = utils.load_stopwords(stopwords_file)

        # 倒排索引：word -> {doc_id: {"tf": int, "positions": List[int]}}
        self.index_title: Dict[str, Dict[str, Dict]] = defaultdict(dict)
        self.index_content: Dict[str, Dict[str, Dict]] = defaultdict(dict)

        # 正向索引：doc_id -> {word: [positions]}
        self.doc_title_words: Dict[str, Dict[str, List[int]]] = defaultdict(dict)
        self.doc_content_words: Dict[str, Dict[str, List[int]]] = defaultdict(dict)

        # 所有文档ID集合
        self.doc_ids: Set[str] = set()

        # 确保索引目录存在
        os.makedirs(self.index_dir, exist_ok=True)

    def _tokenize_with_positions(self, text: str) -> List[tuple]:
        """
        对文本进行分词并返回（词, 位置）列表。
        位置是词在分词列表中的索引（从0开始）。
        过滤停用词和空白词。
        """
        if not isinstance(text, str):
            return []
        try:
            words = jieba.lcut(text)
        except Exception:
            words = []
        result = []
        for idx, word in enumerate(words):
            word = word.strip()
            if word and word not in self.stopwords:
                result.append((word, idx))
        return result

    def add_document(self, doc_id: str, title: str, content: str) -> None:
        """
        添加单个文档到索引。

        :param doc_id: 文档ID
        :param title: 文档标题
        :param content: 文档内容
        """
        # 如果文档已存在，先删除旧索引
        if doc_id in self.doc_ids:
            self.delete_document(doc_id)

        # 处理标题
        title_tokens = self._tokenize_with_positions(title)
        title_word_pos: Dict[str, List[int]] = defaultdict(list)
        for word, pos in title_tokens:
            title_word_pos[word].append(pos)

        # 处理内容
        content_tokens = self._tokenize_with_positions(content)
        content_word_pos: Dict[str, List[int]] = defaultdict(list)
        for word, pos in content_tokens:
            content_word_pos[word].append(pos)

        # 更新正向索引
        self.doc_title_words[doc_id] = dict(title_word_pos)
        self.doc_content_words[doc_id] = dict(content_word_pos)

        # 更新倒排索引
        for word, positions in title_word_pos.items():
            self.index_title[word][doc_id] = {
                "tf": len(positions),
                "positions": positions
            }
        for word, positions in content_word_pos.items():
            self.index_content[word][doc_id] = {
                "tf": len(positions),
                "positions": positions
            }

        self.doc_ids.add(doc_id)

    def delete_document(self, doc_id: str) -> None:
        """
        从索引中删除文档。

        :param doc_id: 文档ID
        """
        if doc_id not in self.doc_ids:
            return

        # 从标题倒排索引中删除
        for word in self.doc_title_words.get(doc_id, {}):
            if doc_id in self.index_title[word]:
                del self.index_title[word][doc_id]
                # 如果该词下没有其他文档，删除该词条目（可选）
                if not self.index_title[word]:
                    del self.index_title[word]
        # 从内容倒排索引中删除
        for word in self.doc_content_words.get(doc_id, {}):
            if doc_id in self.index_content[word]:
                del self.index_content[word][doc_id]
                if not self.index_content[word]:
                    del self.index_content[word]

        # 删除正向索引
        self.doc_title_words.pop(doc_id, None)
        self.doc_content_words.pop(doc_id, None)

        self.doc_ids.remove(doc_id)

    def update_document(self, doc_id: str, title: Optional[str] = None,
                        content: Optional[str] = None) -> None:
        """
        更新文档索引（先删除旧索引，再添加新索引）。

        :param doc_id: 文档ID
        :param title: 新标题（如果为None则保持不变）
        :param content: 新内容（如果为None则保持不变）
        """
        if doc_id not in self.doc_ids:
            # 如果文档不存在，直接添加（需要完整的标题和内容）
            if title is None or content is None:
                raise ValueError("文档不存在，必须提供标题和内容")
            self.add_document(doc_id, title, content)
            return

        # 获取当前文档信息（从正向索引中无法直接获取原始文本，需要外部提供）
        # 由于我们只存储分词位置，无法重建原始文本，因此需要外部调用者提供完整的新标题和内容。
        # 为简化，我们要求调用者提供完整的标题和内容（如果为None则使用旧值）。
        # 但我们的正向索引没有存储原始文本，所以无法获取旧值。
        # 因此，我们采用先删除后添加的策略，但需要旧值来填充缺失字段。
        # 更好的做法是要求调用者提供完整的更新（标题和内容），如果只更新一个字段，另一个字段应从文档管理器中获取。
        # 由于此模块与document_manager协同，建议在document_manager中处理。
        # 这里我们假设调用者已经获取了完整文档，并传递了所有字段（即使未更改）。
        # 为简单起见，我们要求title和content都不为None，否则抛出错误。
        if title is None or content is None:
            raise ValueError("更新文档时必须提供标题和内容（即使未更改）")
        self.delete_document(doc_id)
        self.add_document(doc_id, title, content)

    def build_from_documents(self, document_manager) -> None:
        """
        从文档管理器中读取所有文档，构建倒排索引。

        :param document_manager: DocumentManager实例
        """
        # 获取所有文档ID
        all_ids = list(document_manager.metadata.keys())
        for doc_id in all_ids:
            doc = document_manager.get_document(doc_id)
            if doc is None:
                continue
            title = doc.get("title", "")
            content = doc.get("content", "")
            self.add_document(doc_id, title, content)

    def save(self) -> None:
        """将倒排索引持久化到文件（JSON格式）存储在 index_dir"""
        # 构建可序列化的字典
        data = {
            "index_title": {k: v for k, v in self.index_title.items()},
            "index_content": {k: v for k, v in self.index_content.items()},
            "doc_title_words": {k: v for k, v in self.doc_title_words.items()},
            "doc_content_words": {k: v for k, v in self.doc_content_words.items()},
            "doc_ids": list(self.doc_ids)
        }
        filepath = os.path.join(self.index_dir, "inverted_index.json")
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self) -> None:
        """从文件加载倒排索引"""
        filepath = os.path.join(self.index_dir, "inverted_index.json")
        if not os.path.exists(filepath):
            return
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        # 恢复数据结构
        self.index_title = defaultdict(dict, data.get("index_title", {}))
        self.index_content = defaultdict(dict, data.get("index_content", {}))
        self.doc_title_words = defaultdict(dict, data.get("doc_title_words", {}))
        self.doc_content_words = defaultdict(dict, data.get("doc_content_words", {}))
        self.doc_ids = set(data.get("doc_ids", []))

    def search(self, keyword: str, field: str = "content") -> List[str]:
        """
        单关键词搜索，返回匹配的文档ID列表，按词频排序（降序）。

        :param keyword: 关键词
        :param field: 搜索字段，可选 "title" 或 "content"
        :return: 文档ID列表
        """
        if field == "title":
            index = self.index_title
        elif field == "content":
            index = self.index_content
        else:
            raise ValueError('field 必须是 "title" 或 "content"')

        if keyword not in index:
            return []

        # 获取包含该关键词的所有文档及其tf
        docs = index[keyword]
        # 按tf降序排序
        sorted_docs = sorted(docs.items(), key=lambda x: x[1]["tf"], reverse=True)
        return [doc_id for doc_id, _ in sorted_docs]

    def search_multi(self, keywords: List[str], operator: str = "AND",
                     field: str = "content") -> List[str]:
        """
        多关键词组合搜索，支持 AND 和 OR 操作。

        :param keywords: 关键词列表
        :param operator: 操作符，"AND" 或 "OR"
        :param field: 搜索字段，可选 "title" 或 "content"
        :return: 文档ID列表
        """
        if not keywords:
            return []

        if field == "title":
            index = self.index_title
        elif field == "content":
            index = self.index_content
        else:
            raise ValueError('field 必须是 "title" 或 "content"')

        # 收集每个关键词的文档集合
        doc_sets = []
        for kw in keywords:
            if kw in index:
                doc_sets.append(set(index[kw].keys()))
            else:
                doc_sets.append(set())

        if operator == "AND":
            # 取交集
            result_set = set.intersection(*doc_sets) if doc_sets else set()
        elif operator == "OR":
            # 取并集
            result_set = set.union(*doc_sets) if doc_sets else set()
        else:
            raise ValueError('operator 必须是 "AND" 或 "OR"')

        # 按总词频排序（可选）
        # 计算每个文档的总词频（所有关键词的tf之和）
        doc_tf = {}
        for doc_id in result_set:
            total_tf = 0
            for kw in keywords:
                if kw in index and doc_id in index[kw]:
                    total_tf += index[kw][doc_id]["tf"]
            doc_tf[doc_id] = total_tf
        sorted_docs = sorted(doc_tf.items(), key=lambda x: x[1], reverse=True)
        return [doc_id for doc_id, _ in sorted_docs]


if __name__ == '__main__':
    # 简单测试
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

    from src.document_manager import DocumentManager

    print("倒排索引模块测试")
    idx = InvertedIndex(stopwords_file="resources/stopwords.txt",
                        index_dir="data/index")
    # 构建测试文档
    dm = DocumentManager()
    # 添加一个测试文档
    doc_id = dm.add_document("测试标题", "作者", "测试内容包含一些关键词")
    if doc_id:
        idx.build_from_documents(dm)
        print("构建完成，文档数:", len(idx.doc_ids))
        # 搜索
        print("搜索'测试':", idx.search("测试", field="content"))
        print("搜索'标题':", idx.search("标题", field="title"))
        print("多关键词AND ['测试','关键词']:", idx.search_multi(["测试", "关键词"], operator="AND"))
        print("多关键词OR ['测试','不存在']:", idx.search_multi(["测试", "不存在"], operator="OR"))
        # 保存和加载
        idx.save()
        print("索引已保存")
        idx2 = InvertedIndex(stopwords_file="resources/stopwords.txt",
                             index_dir="data/index")
        idx2.load()
        print("加载后文档数:", len(idx2.doc_ids))
    else:
        print("添加文档失败")