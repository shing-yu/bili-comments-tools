from wordcloud import WordCloud, ImageColorGenerator
import matplotlib.pyplot as plt
from collections import Counter
import jieba
import re
import os
import sys
from PIL import Image # 导入Image模块
import numpy as np   # 导入numpy模块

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
            stopwords = {line.strip() for line in f}
        return stopwords
    except FileNotFoundError:
        print(f"警告：停用词文件 '{filepath}' 未找到。将不使用停用词。")
        return set()

# 读取您的文本文件
text = ""
for file in os.listdir(f"bili_comments_{oid}"):
    if file.endswith(".txt"):
        with open(os.path.join(f"bili_comments_{oid}", file), 'r', encoding='utf-8') as f:
            text += f.read()

# 2. 移除 URL
text = re.sub(r'http[s]?://\S+', '', text)

# 使用 jieba 进行分词
words = jieba.lcut(text)
# 注意：这里我们直接用分词后的列表进行处理，而不是先合并再生成
# processed_text = " ".join(words) # 后面生成词云时会直接使用词频字典，这一步可以省略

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

# --- 词云改造部分 ---

# 7. 加载蒙版和颜色图片
try:
    # 打开图片并将其转换为numpy数组
    # 图片中非白色的部分都会被绘制上词云
    mask_image = np.array(Image.open("mask.jpg"))
except FileNotFoundError:
    print("错误：未找到蒙版图片 'mask.jpg'。请确保图片文件存在于脚本相同目录下。")
    sys.exit(1)

# 创建颜色生成器
image_colors = ImageColorGenerator(mask_image)

# 8. 创建 WordCloud 对象，并指定中文字体路径和蒙版
font_path = "D:/Fonts/HarmonyOS Sans SC/HarmonyOS_Sans_SC_Medium.ttf"

wordcloud = WordCloud(
    font_path=font_path,
    background_color='gray', # 设置背景颜色为灰色
    mask=mask_image,          # 设置蒙版，词云的形状将基于此图片
    max_words=270,
    stopwords=stopwords,
    contour_width=1,          # 可以设置轮廓宽度
    contour_color='steelblue' # 设置轮廓颜色
).generate_from_frequencies(word_counts) # 使用 generate_from_frequencies 效率更高

# 9. 应用图片颜色
wordcloud.recolor(color_func=image_colors)

# 10. 保存和显示词云
output_filename = "wc/wordcloud_with_mask.png"
i = 1
while os.path.exists(output_filename):
    output_filename = f"wc/wordcloud_with_mask_{i}.png"
    i += 1
wordcloud.to_file(output_filename)

print(f"词云图已保存至：{output_filename}")

# 使用 matplotlib 显示生成的词云
plt.figure(figsize=(10, 10)) # 可以调整显示图片的大小
plt.imshow(wordcloud, interpolation='bilinear')
plt.axis("off")  # 关闭坐标轴
plt.show()