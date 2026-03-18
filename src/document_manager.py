"""
文档管理器
负责管理文档的增删改查，并与文件系统同步。
每个文档对应一个txt文件存储在 docs_dir 目录下。
文档属性包括：ID、标题、作者、上传时间、内容、类型。
元数据持久化存储在JSON文件中。
"""
import os
import json
import uuid
import time
import shutil
from datetime import datetime
from typing import Optional, Dict, List, Any

class DocumentManager:
    def __init__(self, docs_dir: str = "data/docs", config: Optional[Dict] = None):
        """
        初始化文档管理器。
        :param docs_dir: 文档存储目录
        :param config: 配置字典，可包含 metadata_file 等
        """
        self.docs_dir = docs_dir
        self.config = config or {}
        # 元数据文件路径，默认为 data/docs_metadata.json
        self.metadata_file = self.config.get("metadata_file", "data/docs_metadata.json")
        # 确保目录存在
        os.makedirs(self.docs_dir, exist_ok=True)
        os.makedirs(os.path.dirname(self.metadata_file), exist_ok=True)
        # 加载元数据
        self.metadata = self._load_metadata()

    def _load_metadata(self) -> Dict[str, Dict]:
        """
        从JSON文件加载元数据。
        如果文件不存在或格式错误，返回空字典。
        """
        if not os.path.exists(self.metadata_file):
            return {}
        try:
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # 确保是字典格式
                if isinstance(data, dict):
                    return data
                else:
                    return {}
        except (json.JSONDecodeError, IOError) as e:
            print(f"警告：无法加载元数据文件 {self.metadata_file}: {e}")
            return {}

    def _save_metadata(self):
        """
        将元数据保存到JSON文件。
        """
        try:
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self.metadata, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"错误：无法保存元数据文件 {self.metadata_file}: {e}")

    def _generate_id(self) -> str:
        """
        生成唯一文档ID。
        使用UUID4 + 时间戳组合。
        """
        return f"{uuid.uuid4().hex}_{int(time.time())}"

    def _get_file_path(self, doc_id: str, doc_type: str = "txt") -> str:
        """
        根据文档ID和类型返回文件路径。
        目前仅支持txt，扩展名固定为 .txt。
        """
        # 忽略 doc_type，统一使用 .txt
        return os.path.join(self.docs_dir, f"{doc_id}.txt")

    def add_document(self, title: str, author: str, content: str, doc_type: str = "txt") -> Optional[str]:
        """
        添加文档，生成唯一ID，保存内容到txt文件，记录元数据。
        :return: 文档ID，失败返回None
        """
        doc_id = self._generate_id()
        filepath = self._get_file_path(doc_id, doc_type)
        try:
            # 保存内容文件
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
        except IOError as e:
            print(f"错误：无法写入文件 {filepath}: {e}")
            return None

        # 记录元数据
        upload_time = datetime.now().isoformat()
        self.metadata[doc_id] = {
            "id": doc_id,
            "title": title,
            "author": author,
            "upload_time": upload_time,
            "type": doc_type,
            "filepath": filepath,
            "size": len(content)
        }
        self._save_metadata()
        return doc_id

    def delete_document(self, doc_id: str) -> bool:
        """
        删除文档，移除元数据并删除对应的txt文件。
        :return: 是否成功
        """
        if doc_id not in self.metadata:
            return False
        meta = self.metadata[doc_id]
        filepath = meta.get("filepath")
        # 如果filepath不存在，尝试构建
        if not filepath:
            filepath = self._get_file_path(doc_id, meta.get("type", "txt"))
        # 删除文件
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
        except OSError as e:
            print(f"警告：无法删除文件 {filepath}: {e}")
        # 删除元数据
        del self.metadata[doc_id]
        self._save_metadata()
        return True

    def update_document(self, doc_id: str, title: Optional[str] = None,
                        author: Optional[str] = None, content: Optional[str] = None,
                        doc_type: Optional[str] = None) -> bool:
        """
        更新文档，修改元数据和文件内容。
        :return: 是否成功
        """
        if doc_id not in self.metadata:
            return False
        meta = self.metadata[doc_id]
        # 更新元数据字段
        if title is not None:
            meta["title"] = title
        if author is not None:
            meta["author"] = author
        if doc_type is not None:
            meta["type"] = doc_type
        # 如果内容有更新，重写文件
        if content is not None:
            filepath = meta.get("filepath")
            if not filepath:
                filepath = self._get_file_path(doc_id, meta.get("type", "txt"))
                meta["filepath"] = filepath
            try:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(content)
                meta["size"] = len(content)
            except IOError as e:
                print(f"错误：无法更新文件 {filepath}: {e}")
                return False
        # 更新修改时间
        meta["modified_time"] = datetime.now().isoformat()
        self.metadata[doc_id] = meta
        self._save_metadata()
        return True

    def get_document(self, doc_id: str) -> Optional[Dict]:
        """
        获取文档信息（包括元数据和内容）。
        :return: 文档字典，包含元数据和内容字段；如果不存在返回None
        """
        if doc_id not in self.metadata:
            return None
        meta = self.metadata[doc_id].copy()
        # 读取文件内容
        filepath = meta.get("filepath")
        if not filepath:
            filepath = self._get_file_path(doc_id, meta.get("type", "txt"))
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except IOError:
            content = ""
        meta["content"] = content
        return meta

    def list_documents(self, page: int = 1, per_page: int = 10) -> Dict[str, Any]:
        """
        分页列出文档。
        :return: 包含总数和当前页文档列表的字典
        """
        all_ids = list(self.metadata.keys())
        total = len(all_ids)
        # 计算分页
        start = (page - 1) * per_page
        end = start + per_page
        page_ids = all_ids[start:end]
        documents = []
        for doc_id in page_ids:
            meta = self.metadata[doc_id].copy()
            # 不包含内容以节省内存
            meta.pop("filepath", None)
            documents.append(meta)
        return {
            "total": total,
            "page": page,
            "per_page": per_page,
            "documents": documents
        }

    def list_document_files(self) -> List[str]:
        """
        返回所有文档文件的路径列表（兼容旧版本）。
        仅扫描 docs_dir 下的 .txt 文件。
        """
        import glob
        pattern = os.path.join(self.docs_dir, '*.txt')
        return glob.glob(pattern)

    def load_document(self, filepath: str) -> str:
        """
        读取单个文档内容（兼容旧版本）。
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"读取文档失败 {filepath}: {e}")
            return ""

    def import_from_txt(self, filepath: str, title: Optional[str] = None,
                        author: Optional[str] = None) -> Optional[str]:
        """
        从单个txt文件导入文档。
        标题默认为文件名，作者默认为空。
        """
        if not os.path.exists(filepath):
            print(f"错误：文件不存在 {filepath}")
            return None
        # 读取内容
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except IOError as e:
            print(f"错误：无法读取文件 {filepath}: {e}")
            return None
        # 确定标题
        if title is None:
            title = os.path.splitext(os.path.basename(filepath))[0]
        if author is None:
            author = ""
        # 使用add_document添加
        return self.add_document(title, author, content, "txt")

    def import_batch(self, dir_path: str) -> List[str]:
        """
        批量导入目录下的所有txt文件。
        :return: 成功导入的文档ID列表
        """
        if not os.path.isdir(dir_path):
            print(f"错误：目录不存在 {dir_path}")
            return []
        imported = []
        for filename in os.listdir(dir_path):
            if filename.lower().endswith('.txt'):
                filepath = os.path.join(dir_path, filename)
                doc_id = self.import_from_txt(filepath)
                if doc_id:
                    imported.append(doc_id)
        return imported

    def sync_from_filesystem(self) -> Dict[str, Any]:
        """
        从文档目录同步元数据（确保文件与元数据一致）。
        步骤：
        1. 扫描 docs_dir 下所有 .txt 文件。
        2. 对于每个文件，检查是否在元数据中（通过ID匹配）。
        3. 如果不在，则将其作为新文档导入（使用文件名作为标题，作者未知）。
        4. 如果元数据中存在但文件丢失，则从元数据中删除（可选）。
        :return: 同步统计信息
        """
        # 扫描文件
        pattern = os.path.join(self.docs_dir, "*.txt")
        import glob
        file_paths = glob.glob(pattern)
        existing_ids = set(self.metadata.keys())
        file_ids = set()
        added = []
        removed = []
        for fp in file_paths:
            # 从文件名提取ID（假设文件名为 {id}.txt）
            basename = os.path.basename(fp)
            doc_id = os.path.splitext(basename)[0]
            file_ids.add(doc_id)
            if doc_id not in existing_ids:
                # 新文件，导入
                title = doc_id  # 可以用更好的方式
                author = ""
                with open(fp, 'r', encoding='utf-8') as f:
                    content = f.read()
                # 直接创建元数据，避免重复生成ID
                upload_time = datetime.now().isoformat()
                self.metadata[doc_id] = {
                    "id": doc_id,
                    "title": title,
                    "author": author,
                    "upload_time": upload_time,
                    "type": "txt",
                    "filepath": fp,
                    "size": len(content)
                }
                added.append(doc_id)
        # 检查元数据中是否有文件已丢失
        for doc_id in list(existing_ids):
            meta = self.metadata[doc_id]
            filepath = meta.get("filepath")
            if not filepath:
                filepath = self._get_file_path(doc_id, meta.get("type", "txt"))
            if not os.path.exists(filepath):
                # 文件丢失，从元数据中删除
                del self.metadata[doc_id]
                removed.append(doc_id)
        if added or removed:
            self._save_metadata()
        return {
            "added": added,
            "removed": removed,
            "total_files": len(file_paths),
            "total_metadata": len(self.metadata)
        }
    def search_documents(self, keyword: str, field: str = "title") -> List[Dict]:
        """
        根据关键词搜索文档（简单实现）。
        可选字段：title, author, content。
        此方法为扩展功能，非必需。
        """
        results = []
        for doc_id, meta in self.metadata.items():
            target = meta.get(field, "")
            if keyword.lower() in target.lower():
                results.append(meta.copy())
        return results

    def find_documents_by_partial_id(self, partial_id: str) -> List[str]:
        """
        根据部分ID查找匹配的文档ID列表。
        匹配规则：partial_id 包含在完整ID中（即 partial_id in doc_id）。
        返回匹配的文档ID列表，按ID排序。
        """
        matches = []
        for doc_id in self.metadata.keys():
            if partial_id in doc_id:
                matches.append(doc_id)
        # 按ID排序以保持一致性
        matches.sort()
        return matches


if __name__ == '__main__':
    # 简单测试
    dm = DocumentManager()
    print("文档管理器测试")
    print("元数据数量:", len(dm.metadata))
    # 同步
    sync_result = dm.sync_from_filesystem()
    print("同步结果:", sync_result)
    # 列出文档
    listing = dm.list_documents(page=1, per_page=5)
    print("第一页文档:", listing)