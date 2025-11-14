import json
from snownlp import SnowNLP
from snownlp import sentiment
import time
from collections import Counter
import sys
import os
import csv

sentiment.load('sentiment.marshal')

def analyze_comments_sentiment(file_path):
    """
    分析JSON文件中评论的情感倾向。

    Args:
        file_path (str): 包含评论列表的JSON文件路径。
                         每项应为包含 'content' 和 'likes' 键的字典。
    """
    # --- 1. 读取并加载JSON数据 ---
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            comments_data = json.load(f)
        print(f"成功加载 {len(comments_data)} 条评论数据。")
    except FileNotFoundError:
        print(f"错误：找不到文件 {file_path}")
        return
    except json.JSONDecodeError:
        print(f"错误：文件 {file_path} 不是有效的JSON格式。")
        return
    except Exception as e:
        print(f"读取文件时发生未知错误: {e}")
        return

    # --- 2. 初始化统计变量 ---
    sentiments = {
        'positive': 0,
        'negative': 0,
        'neutral': 0
    }
    level_counter = Counter()
    users = set()
    # 存储每个用户的等级（用于去重统计）：mid -> level
    user_level = {}
    
    total_comments = len(comments_data)
    if total_comments == 0:
        print("评论列表为空，无法进行分析。")
        return

    weighted_score_numerator = 0  # 加权得分的分子部分：Σ(score * likes)
    total_likes = 0               # 加权得分的分母部分：Σ(likes)

    print("\n开始逐条分析评论情感，请稍候...")
    start_time = time.time()

    # 使用传入的 file_path 来创建输出目录（去掉 .json 后缀），如果不是 json 则加后缀 _out
    output_dir = file_path[:-5] if isinstance(file_path, str) and file_path.endswith('.json') else (file_path + '_out' if file_path else 'output')
    os.makedirs(output_dir, exist_ok=True)
    pos_comments = open(f'{output_dir}/positive_comments.txt', 'w', encoding='utf-8')
    neu_comments = open(f'{output_dir}/neutral_comments.txt', 'w', encoding='utf-8')
    neg_comments = open(f'{output_dir}/negative_comments.txt', 'w', encoding='utf-8')

    # --- 3. 遍历并分析每条评论 ---
    for i, item in enumerate(comments_data):
        # 打印进度
        if (i + 1) % 1000 == 0:
            print(f"已处理 {i + 1}/{total_comments} 条评论...")

        content = item.get('text', '')
        level = item.get('level', 0)
        likes = item.get('likes', 0)
        mid = item.get('mid', None)
        if mid is not None:
            users.add(mid)
            # 记录用户等级用于去重统计；若一用户出现多条评论，保留最高等级
            try:
                lvl_int = int(level)
            except Exception:
                lvl_int = level
            if mid in user_level:
                try:
                    user_level[mid] = max(user_level[mid], lvl_int)
                except Exception:
                    user_level[mid] = lvl_int
            else:
                user_level[mid] = lvl_int

        if not isinstance(content, str) or not content.strip():
            # 跳过内容为空或非字符串的评论
            continue
            
        if not isinstance(likes, int) or likes < 0:
            likes = 0 # 将无效的点赞数视为0

        # 使用SnowNLP进行情感分析
        s = SnowNLP(content)
        # s.sentiments 的返回值是一个介于0和1之间的浮点数，越接近1越积极
        sentiment_score = s.sentiments

        # 根据分数分类
        if sentiment_score > 0.65:
            sentiments['positive'] += 1
            pos_comments.write(f"{content}\n")
        elif sentiment_score < 0.35:
            sentiments['negative'] += 1
            neg_comments.write(f"{content}\n")
        else:
            sentiments['neutral'] += 1
            neu_comments.write(f"{content}\n")


        # 累加用于计算加权平均分的数据
        # 将情感分数从 [0, 1] 映射到 [-1, 1] 以获得更直观的加权平均分
        # (score * 2 - 1) -> 0.5变为0, 1变为1, 0变为-1
        weight = likes + 1
        mapped_score = sentiment_score * 2 - 1
        weighted_score_numerator += mapped_score * weight
        total_likes += weight

    end_time = time.time()
    print(f"\n分析完成！总耗时: {end_time - start_time:.2f} 秒。")

    # --- 4. 计算最终结果并打印报告 ---
    print("\n--- 评论区总体倾向分析报告 ---")
    
    # 计算各倾向比例
    total_analyzed = sum(sentiments.values())
    if total_analyzed == 0:
        print("没有可供分析的有效评论。")
        return
    
    # 基于去重后的 user_level 统计每个等级的用户数
    level_counter = Counter(user_level.values())
    print("\n[用户等级分布]")
    for level in range(7):  # 假设等级从0到6
        count = level_counter.get(level, 0)
        print(f"  - LV {level}: {count} 人")

    print(f"------------------------------------")
    print(f"  总计用户: {len(user_level):>5} 人")
        
    positive_ratio = (sentiments['positive'] / total_analyzed) * 100
    negative_ratio = (sentiments['negative'] / total_analyzed) * 100
    neutral_ratio = (sentiments['neutral'] / total_analyzed) * 100

    print("\n[情感分类统计]")
    print(f"  - 积极评论: {sentiments['positive']:>5} 条，占比: {positive_ratio:.2f}%")
    print(f"  - 消极评论: {sentiments['negative']:>5} 条，占比: {negative_ratio:.2f}%")
    print(f"  - 中性评论: {sentiments['neutral']:>5} 条，占比: {neutral_ratio:.2f}%")
    print(f"------------------------------------")
    print(f"  总计分析: {total_analyzed:>5} 条评论")

    # 计算加权平均情感分数
    if total_likes > 0:
        weighted_average_score = weighted_score_numerator / total_likes
        print("\n[加权平均情感分数]")
        print(f"  计算公式: Σ(情感分数 * (点赞数 + 1)) / Σ(点赞数 + 1)")
        print(f"  情感分数范围: [-1.0, 1.0] (越接近1越积极，越接近-1越消极)")
        print(f"  最终得分: {weighted_average_score:.4f}")

        if weighted_average_score > 0.2:
            print("  结论: 社区总体倾向「积极」。")
        elif weighted_average_score < -0.2:
            print("  结论: 社区总体倾向「消极」。")
        else:
            print("  结论: 社区总体倾向「中性或存在争议」。")
    else:
        print("\n[加权平均情感分数]")
        print("  所有评论的总点赞数为0，无法计算加权平均分。")
        
    print("\n------------------------------------")

    with open(f'an/result.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['情感', '数量', '比例 (%)']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerow({'情感': '积极', '数量': sentiments['positive'], '比例 (%)': f"{positive_ratio:.2f}"})
        writer.writerow({'情感': '消极', '数量': sentiments['negative'], '比例 (%)': f"{negative_ratio:.2f}"})
        writer.writerow({'情感': '中性', '数量': sentiments['neutral'], '比例 (%)': f"{neutral_ratio:.2f}"})

    with open(f'an/level.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['等级', '用户数']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for level in range(7):
            writer.writerow({'等级': f'LV {level}', '用户数': level_counter.get(level, 0)})
    
    with open(f'an/info.csv', 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['已分析评论数', '唯一用户数', '加权平均情感分数']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerow({'已分析评论数': total_analyzed, '唯一用户数': len(user_level), '加权平均情感分数': f"{weighted_average_score:.4f}" if total_likes > 0 else "N/A"})

if __name__ == '__main__':
    # 将 'comments.json' 替换为你的实际文件名
    json_file_path = sys.argv[1] if len(sys.argv) > 1 else None
    if not json_file_path:
        print("请提供包含评论数据的JSON文件路径作为参数。")
    analyze_comments_sentiment(json_file_path)