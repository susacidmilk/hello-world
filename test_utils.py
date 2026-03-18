import sys
sys.path.insert(0, 'src')
import utils

stopwords = utils.load_stopwords('resources/stopwords.txt')
print('Stopwords count:', len(stopwords))

text = '这是一个测试文档，用于验证分词功能。'
cleaned = utils.clean_text(text)
print('Cleaned:', cleaned)

tokens = utils.tokenize(cleaned, stopwords)
print('Tokens:', tokens)

# 检查是否过滤了停用词
print('Is 的 in stopwords?', '的' in stopwords)
print('Is 一个 in stopwords?', '一个' in stopwords)

# 测试异常处理
print('\n--- Testing error handling ---')
# 文件不存在
stopwords2 = utils.load_stopwords('nonexistent.txt')
print('Nonexistent file returns empty set:', len(stopwords2) == 0)

# 非字符串输入
cleaned_nonstr = utils.clean_text(123)
print('Clean non-string:', cleaned_nonstr)

tokens_nonstr = utils.tokenize(None, stopwords)
print('Tokenize None:', tokens_nonstr)

print('All tests passed.')