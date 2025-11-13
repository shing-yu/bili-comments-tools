from wordcloud import WordCloud
import matplotlib.pyplot as plt
from collections import Counter
import jieba
import re
import os
import sys

oid = sys.argv[1] if len(sys.argv) > 1 else None
if not oid:
    print("请提供一个oid参数。")
    sys.exit(1)

# 确保输出目录存在
os.makedirs("wc", exist_ok=True)

# 1. 加载自定义词典
try:
    jieba.load_userdict("wc/user_dict.txt")
except FileNotFoundError:
    print("警告：未找到自定义词典 'user_dict.txt'。")

def load_stopwords(filepath):
    """从文件加载停用词列表"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            # 使用集合推导式，高效创建停用词集合，并去除可能存在的空白符
            stopwords = {line.strip() for line in f}
        return stopwords
    except FileNotFoundError:
        print(f"警告：停用词文件 '{filepath}' 未找到。将不使用停用词。")
        return set()

# 读取您的文本文件
# 确保 'text.txt' 文件与您的 Python 脚本在同一个目录下，否则请提供完整路径
text = ""
for file in os.listdir(f"bili_comments_{oid}"):
    if file.endswith(".txt"):
        with open(os.path.join(f"bili_comments_{oid}", file), 'r', encoding='utf-8') as f:
            text += f.read()

# 2. 移除 URL
text = re.sub(r'http[s]?://\S+', '', text)

# 使用 jieba 进行分词
words = jieba.lcut(text)
processed_text = " ".join(words)

stopwords = load_stopwords('wc/stopwords.txt')

filtered_words = []
for word in words:
    # 过滤掉停用词
    if word in stopwords:
        continue
    # 过滤掉单字
    if len(word) < 2:
        continue
    filtered_words.append(word)

# 6. 统计词频
word_counts = Counter(filtered_words)

# 打印频率最高的前30个词
print("词频统计 (Top 30):")
for word, count in word_counts.most_common(30):
    print(f"{word}: {count}")

# 创建 WordCloud 对象，并指定中文字体路径
# 您需要提供一个在您系统上存在的中文字体文件路径
font_path = "D:/Fonts/HarmonyOS Sans SC/HarmonyOS_Sans_SC_Medium.ttf"

# 创建 WordCloud 对象
# 您可以在这里进行多种自定义设置
wordcloud = WordCloud(
    font_path=font_path,
    background_color='white',  # 设置背景颜色 [12]
    width=1920,                 # 设置图像宽度
    height=1080,                # 设置图像高度
    max_words=270,              # 设置最大显示的词数 [12]
    min_word_length=2,
    stopwords=stopwords,
    include_numbers=True
).generate(processed_text)

# 对文件名应用防覆盖处理
output_filename = "wc/wordcloud_high_resolution.png"
i = 1
while os.path.exists(output_filename):
    output_filename = f"wc/wordcloud_high_resolution_{i}.png"
    i += 1
wordcloud.to_file(output_filename)

# 使用 matplotlib 显示生成的词云
plt.imshow(wordcloud, interpolation='bilinear')
plt.axis("off")  # 关闭坐标轴 [6]
plt.show()

# 如果您想将词云图保存为文件，可以使用以下代码
# wordcloud.to_file("wordcloud.png")