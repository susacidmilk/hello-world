import subprocess
import sys
import time

# 运行主程序并发送命令
proc = subprocess.Popen(
    [sys.executable, 'src/main.py'],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    encoding='utf-8'
)

# 发送命令：1（添加文档），然后选择手动输入，然后输入标题、作者、内容，然后退出。
# 为了简化，我们发送 '7' 来退出。
commands = [
    '7\n',  # 选择退出
]
for cmd in commands:
    proc.stdin.write(cmd)
    proc.stdin.flush()

# 等待程序结束
try:
    stdout, stderr = proc.communicate(timeout=5)
    print("程序退出代码:", proc.returncode)
    if proc.returncode != 0:
        print("标准错误:", stderr)
    else:
        print("主程序运行正常（已退出）")
except subprocess.TimeoutExpired:
    proc.terminate()
    print("程序超时，可能卡住")
    stdout, stderr = proc.communicate()
    print("标准输出:", stdout)
    print("标准错误:", stderr)