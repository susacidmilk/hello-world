"""
工具函数模块
提供文档处理、文本清洗等辅助功能。
"""

import re
import os
import jieba

def load_stopwords(filepath):
    """
    加载停用词表
    """
    import sys
    # 如果是 PyInstaller 打包环境，尝试从 _MEIPASS 中获取资源
    if hasattr(sys, '_MEIPASS'):
        # 如果 filepath 是相对路径，尝试在 _MEIPASS 下查找
        base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
        # 如果 filepath 是像 'resources/stopwords.txt' 这样的路径，将其与 base_path 连接
        possible_path = os.path.join(base_path, filepath)
        if os.path.exists(possible_path):
            filepath = possible_path
        else:
            # 尝试在 _MEIPASS 的父目录中查找（因为文件可能被放在子目录中）
            # 例如，如果使用 --add-data "resources/stopwords.txt;resources"，则文件会在 _MEIPASS/resources/stopwords.txt
            # 我们已经连接了，所以如果不存在，则回退到原始 filepath
            pass
    if not os.path.exists(filepath):
        return set()
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            words = {line.strip() for line in f if line.strip()}
        return words
    except (IOError, UnicodeDecodeError) as e:
        # 记录警告（可选用logging模块）
        print(f"警告：无法读取停用词文件 {filepath}：{e}", file=sys.stderr)
        return set()

def clean_text(text):
    """
    文本清洗：去除多余空白、标点符号等
    """
    if not isinstance(text, str):
        # 如果输入不是字符串，尝试转换为字符串
        try:
            text = str(text)
        except:
            return ""
    # 去除标点符号（中文和英文标点）
    text = re.sub(r'[^\w\u4e00-\u9fff]+', ' ', text)
    # 合并空白字符
    text = re.sub(r'\s+', ' ', text)
    # 去除首尾空格
    text = text.strip()
    return text

def tokenize(text, stopwords=None):
    """
    对文本进行中文分词，并过滤停用词
    :param text: 输入文本
    :param stopwords: 停用词集合，如果为None则不过滤
    :return: 分词后的词列表
    """
    if stopwords is None:
        stopwords = set()
    if not isinstance(text, str):
        # 非字符串输入，返回空列表
        return []
    try:
        # 使用jieba进行分词
        words = jieba.lcut(text)
    except Exception as e:
        # 分词失败，记录错误并返回空列表
        import sys
        print(f"警告：分词失败：{e}", file=sys.stderr)
        return []
    # 过滤停用词和非空词
    filtered = [w for w in words if w.strip() and w not in stopwords]
    return filtered

if __name__ == '__main__':
    print("utils 模块加载成功")