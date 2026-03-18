# 校园文档搜索系统 v2

一个基于倒排索引的校园文档搜索系统，支持中文分词和快速检索。

## 功能特性

- 文档管理：扫描、加载、管理文本文档（.txt）
- 中文分词：使用 jieba 进行中文分词
- 倒排索引：构建内存索引，支持快速关键词检索
- 停用词过滤：内置常见中文停用词表
- 命令行交互：提供简单的搜索交互界面
- 配置灵活：通过 config.json 调整参数

## 项目结构

```
.
├── src/                    # 源代码
│   ├── __init__.py
│   ├── utils.py           # 工具函数（停用词加载、文本清洗）
│   ├── document_manager.py # 文档管理器
│   ├── inverted_index.py  # 倒排索引
│   ├── searcher.py        # 搜索器
│   └── main.py            # 主程序入口
├── data/
│   ├── docs/              # 存放待检索的文档（.txt）
│   └── index/             # 存放索引文件
├── resources/
│   └── stopwords.txt      # 中文停用词表
├── config.json            # 配置文件
├── requirements.txt       # Python 依赖
└── README.md              # 项目说明
```

## 快速开始

### 1. 安装依赖

确保已安装 Python 3.7+，然后执行：

```bash
pip install -r requirements.txt
```

### 2. 准备文档

将需要检索的文本文件（UTF-8 编码）放入 `data/docs/` 目录下。

### 3. 运行系统

```bash
python -m src.main
```

按照提示输入搜索关键词，系统将返回相关文档。

### 4. 自定义配置

编辑 `config.json` 可调整文档目录、索引路径、停用词文件等参数。

## 模块说明

### utils.py

提供停用词加载、文本清洗等辅助功能。

### document_manager.py

负责扫描 `data/docs/` 下的文档，提供加载和列表功能。

### inverted_index.py

实现倒排索引的构建、保存、加载和查询。

### searcher.py

整合文档管理和索引，提供搜索接口。

### main.py

命令行交互入口。

## 未来扩展

- 支持更多文档格式（PDF, DOCX）
- 实现 TF-IDF 排序
- 添加 Web 界面
- 支持分布式索引

## 许可证

本项目仅供学习使用，遵循 MIT 许可证。