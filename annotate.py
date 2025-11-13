import json
import random
import os
import sys
import time
import readchar # <-- 关键改动：导入新库

# --- 配置参数 ---
SOURCE_JSON = 'data.json'  # 您的原始评论JSON文件名
POS_FILE = 'pos.txt'           # 保存积极评论的文件
NEG_FILE = 'neg.txt'           # 保存消极评论的文件
SAMPLE_SIZE = 1200             # 您希望抽样并标注的总数量

def clear_screen():
    """清空命令行屏幕，以提供更整洁的界面。"""
    os.system('cls' if os.name == 'nt' else 'clear')

def load_existing_annotations():
    """加载已经标注过的内容，避免重复工作。"""
    annotated = set()
    total_pos = 0
    total_neg = 0
    if os.path.exists(POS_FILE):
        with open(POS_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                annotated.add(line.strip())
                total_pos += 1
    if os.path.exists(NEG_FILE):
        with open(NEG_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                annotated.add(line.strip())
                total_neg += 1
    return annotated, total_pos, total_neg

def run_annotator():
    """主函数：运行整个标注流程。"""
    # 1. 加载原始数据
    try:
        with open(SOURCE_JSON, 'r', encoding='utf-8') as f:
            all_contents = [item['text'] for item in json.load(f) if 'text' in item]
        print(f"成功加载 {len(all_contents)} 条评论内容。")
    except Exception as e:
        print(f"错误：无法加载或解析 {SOURCE_JSON} 文件: {e}")
        return

    # 2. 随机抽样并去重
    unique_contents = list(set(all_contents))
    if len(unique_contents) < SAMPLE_SIZE:
        print(f"警告：去重后评论总数 ({len(unique_contents)}) 少于抽样数 ({SAMPLE_SIZE})，将使用所有评论。")
        sample_comments = unique_contents
    else:
        sample_comments = random.sample(unique_contents, SAMPLE_SIZE)
    
    print(f"已随机抽取 {len(sample_comments)} 条不重复评论进行标注。")

    # 3. 加载已有标注，实现断点续标
    already_annotated, pos_count, neg_count = load_existing_annotations()
    if already_annotated:
        print(f"检测到已有标注 {len(already_annotated)} 条 (积极: {pos_count}, 消极: {neg_count})，将自动跳过。")
    
    # 准备写入文件
    pos_file_writer = open(POS_FILE, 'a', encoding='utf-8')
    neg_file_writer = open(NEG_FILE, 'a', encoding='utf-8')

    # 4. 开始交互式标注循环
    annotated_in_session = 0
    skipped_in_session = 0
    
    # 筛选出需要标注的评论
    comments_to_annotate = [c.strip() for c in sample_comments if c.strip() and c.strip() not in already_annotated]
    total_to_annotate = len(comments_to_annotate)

    try:
        for i, comment in enumerate(comments_to_annotate):
            clear_screen()
            print("--- SnowNLP 情感标注工具 ---")
            print(f"[进度: {i + 1}/{total_to_annotate}]  [已存: 积极 {pos_count} | 消极 {neg_count}]")
            print("-" * 40)
            print("当前评论:\n")
            print(f"  {comment}")
            print("-" * 40)
            
            # --- 关键改动：使用 readchar 替代 input ---
            print("请按键 -> (p)积极 | (n)消极 | (s)跳过 | (q)退出: ", end="", flush=True)

            valid_choices = {'p': '积极', 'n': '消极', 's': '跳过', 'q': '退出'}
            
            while True:
                # 直接读取一个按键，无需回车
                key = readchar.readkey().lower()
                if key in valid_choices:
                    choice = key
                    # 在同一行给出即时反馈
                    print(f"-> {valid_choices[choice]}")
                    time.sleep(0.3) # 短暂暂停，让用户看到反馈
                    break
            # --- 改动结束 ---

            # 处理用户选择
            if choice == 'p':
                pos_file_writer.write(comment + '\n')
                pos_count += 1
                annotated_in_session += 1
            elif choice == 'n':
                neg_file_writer.write(comment + '\n')
                neg_count += 1
                annotated_in_session += 1
            elif choice == 's':
                skipped_in_session += 1
                continue
            elif choice == 'q':
                print("\n已选择退出。您的进度已保存。")
                break
        
        clear_screen()
        print("--- 标注完成 ---")
        if total_to_annotate == 0:
            print("所有抽样评论均已标注完毕！")
        print(f"本轮新标注了 {annotated_in_session} 条评论。")
        print(f"本轮跳过了 {skipped_in_session} 条评论。")
        print(f"累计总标注: 积极 {pos_count} | 消极 {neg_count}")

    finally:
        pos_file_writer.close()
        neg_file_writer.close()

if __name__ == '__main__':
    run_annotator()