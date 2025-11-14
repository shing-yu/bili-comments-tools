from bilibili_api import comment, sync, Credential
from collections import Counter
import aiohttp
import time
import sys

credential = Credential(sessdata="", bili_jct="", buvid3="",
                        dedeuserid="")
oid = sys.argv[1] if len(sys.argv) > 1 else None
if not oid:
    print("请提供oid作为参数。")
    sys.exit(1)

def save_comments_to_txt(comments_list, filename):
    """
    将评论列表写入 json 文件
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            import json
            json.dump(comments_list, f, ensure_ascii=False, indent=4)
    except IOError as e:
        print(f"写入文件 {filename} 失败: {e}")


async def main():
    # 存储评论
    comments = []
    # 刷新次数（约等于页码）
    page = 1
    # 每次提供的 offset (pagination_str)
    pag = ""

    total_comments_processed = 0
    page_comments_count = 0
    all_comments = []
    level_counter = Counter()
    error_count = 0


    while True:
        try:
            # 获取评论
            c = await comment.get_comments_lazy(int(oid), comment.CommentResourceType.DYNAMIC_DRAW, offset=pag, credential=credential)
            pag = c["cursor"]["pagination_reply"]["next_offset"]
            replies = c['replies']
            if replies is None:
                # 未登录时只能获取到前20条评论
                # 此时增加页码会导致c为空字典
                break

            for reply in replies:
                comment_text = reply['content']['message']
                level = reply['member']['level_info']['current_level']
                likes = reply['like']
                mid = reply['mid']
                all_comments.append({'text': comment_text, 'level': level, 'likes': likes, 'mid': mid})
                level_counter.update([level])
                page_comments_count += 1

            total_comments_processed += page_comments_count
            print(f"已处理第 {page} 页，本页 {page_comments_count} 条，累计 {total_comments_processed} 条...")

            # 增加页码
            page += 1
            page_comments_count = 0
            error_count = 0
            time.sleep(1) # 礼貌性延迟，防止被 API 封禁


        except aiohttp.ClientError as e:
            print(f"网络请求错误: {e}")
            if error_count >= 3:
                choice = input("连续多次请求失败，是否继续尝试？(y/n): ")
                if choice.lower() != 'y':
                    break
            error_count += 1
            print(f"重试次数: {error_count}/3")
            time.sleep(5)
        except KeyError as e:
            print(f"数据解析错误，可能已无更多评论: {e}")
            break
        except Exception as e:
            print(f"发生未知错误: {e}")
            print(c)
            if error_count >= 3:
                choice = input("连续多次请求失败，是否继续尝试？(y/n): ")
                if choice.lower() != 'y':
                    break
            error_count += 1
            print(f"重试次数: {error_count}/3")
            time.sleep(5)

    if all_comments:
        # 1. 打印等级统计
        print("\n--- 评论发送者等级统计 ---")
        if not level_counter:
            print("未能统计到任何等级信息。")
        else:
            # 按照 LV 0 到 LV 6 排序打印
            total_users = sum(level_counter.values())
            print(f"总计分析 {total_users} 人次")
            for i in range(7): # LV 0 到 LV 6
                if i in level_counter:
                    print(f"LV {i}: {level_counter[i]} 人")

        # 2. 写入 TXT 文件
        output_filename = f"bili_comments_{oid}.json"
        save_comments_to_txt(all_comments, output_filename)
        
        print("\n--- 任务完成 ---")
        print(f"成功获取并处理了 {total_comments_processed} 条评论。")
        print(f"所有评论内容已保存到: {output_filename}")
    else:
        print("\n未获取到任何评论数据。")

sync(main())