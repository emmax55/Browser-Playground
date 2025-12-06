#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分析B站评论，提取有价值的内容"""

import json
import re
from collections import Counter
from datetime import datetime

def extract_comments(comments_file):
    """提取所有评论内容"""
    with open(comments_file, 'r', encoding='utf-8') as f:
        comments = json.load(f)
    
    all_texts = []
    comment_details = []
    
    for comment in comments:
        # 主评论
        main_text = comment.get('message', '')
        all_texts.append(main_text)
        comment_details.append({
            'type': '主评论',
            'user': comment.get('uname', '未知'),
            'text': main_text,
            'like': comment.get('like', 0),
            'time': comment.get('ctime', 0),
        })
        
        # 子评论（回复）
        if comment.get('sub_comments'):
            for sub in comment['sub_comments']:
                sub_text = sub.get('message', '')
                all_texts.append(sub_text)
                comment_details.append({
                    'type': '回复',
                    'user': sub.get('uname', '未知'),
                    'text': sub_text,
                    'like': sub.get('like', 0),
                    'time': sub.get('ctime', 0),
                })
    
    return all_texts, comment_details

def analyze_comments(texts, details):
    """分析评论内容"""
    print("="*60)
    print("B站评论分析报告")
    print("="*60)
    
    # 1. 基础统计
    print("\n【基础统计】")
    print(f"总评论数: {len([d for d in details if d['type'] == '主评论'])} 条")
    print(f"总回复数: {len([d for d in details if d['type'] == '回复'])} 条")
    print(f"总文本数: {len(texts)} 条")
    print(f"总字数: {sum(len(t) for t in texts)} 字")
    print(f"平均每条评论长度: {sum(len(t) for t in texts) / len(texts):.1f} 字")
    
    # 2. 提取有价值的信息
    print("\n【有价值的内容提取】")
    
    # 提取歌曲/音乐相关信息
    music_keywords = ['歌', '音乐', 'BGM', '曲', '音', 'track', 'song', 'music', 'remix', 'heat']
    music_comments = []
    for detail in details:
        text = detail['text'].lower()
        if any(keyword in text for keyword in music_keywords):
            music_comments.append(detail)
    
    if music_comments:
        print(f"\n🎵 音乐/歌曲相关评论 ({len(music_comments)} 条):")
        for i, cmt in enumerate(music_comments[:10], 1):
            print(f"  {i}. 【{cmt['user']}】: {cmt['text'][:80]}...")
            if cmt['like'] > 0:
                print(f"     点赞: {cmt['like']}")
    
    # 提取车型/汽车相关信息
    car_keywords = ['911', 'Porsche', '保时捷', '车', '车型', 'Singer', 'RUF', 'GT', '918', '卡雷拉']
    car_comments = []
    for detail in details:
        text = detail['text']
        if any(keyword in text for keyword in car_keywords):
            car_comments.append(detail)
    
    if car_comments:
        print(f"\n🚗 车型/汽车相关评论 ({len(car_comments)} 条):")
        for i, cmt in enumerate(car_comments[:10], 1):
            print(f"  {i}. 【{cmt['user']}】: {cmt['text'][:80]}...")
            if cmt['like'] > 0:
                print(f"     点赞: {cmt['like']}")
    
    # 提取愿望/请求类评论
    wish_keywords = ['希望', '想要', '求', '许愿', '能不能', '可不可以', '建议', '期待']
    wish_comments = []
    for detail in details:
        text = detail['text']
        if any(keyword in text for keyword in wish_keywords):
            wish_comments.append(detail)
    
    if wish_comments:
        print(f"\n✨ 愿望/请求类评论 ({len(wish_comments)} 条):")
        for i, cmt in enumerate(wish_comments[:10], 1):
            print(f"  {i}. 【{cmt['user']}】: {cmt['text'][:80]}...")
            if cmt['like'] > 0:
                print(f"     点赞: {cmt['like']}")
    
    # 提取问题/疑问类评论
    question_keywords = ['？', '?', '为什么', '怎么', '如何', '什么是', '哪个', '哪款']
    question_comments = []
    for detail in details:
        text = detail['text']
        if any(keyword in text for keyword in question_keywords) or text.endswith('?') or text.endswith('？'):
            question_comments.append(detail)
    
    if question_comments:
        print(f"\n❓ 问题/疑问类评论 ({len(question_comments)} 条):")
        for i, cmt in enumerate(question_comments[:10], 1):
            print(f"  {i}. 【{cmt['user']}】: {cmt['text'][:80]}...")
            if cmt['like'] > 0:
                print(f"     点赞: {cmt['like']}")
    
    # 提取点赞数高的热门评论
    print(f"\n【热门评论（按点赞数）】")
    sorted_by_like = sorted(details, key=lambda x: x['like'], reverse=True)
    for i, cmt in enumerate(sorted_by_like[:15], 1):
        if cmt['like'] > 0:
            print(f"{i}. 【{cmt['user']}】({cmt['type']}) - {cmt['like']}赞")
            print(f"   {cmt['text'][:100]}...")
            print()
    
    # 3. 关键词分析（过滤垃圾信息）
    print("\n【高频关键词】")
    # 过滤垃圾信息的关键词
    spam_keywords = ['不好意思打扰大家', '我的孩子身患重疾', '求求大家', '帮帮我的孩子', 
                     '医院', '化疗', '欠费', '负债', '求助', '救命', '救救']
    
    # 提取所有中文词语
    all_words = []
    for text in texts:
        # 跳过明显的垃圾信息
        if any(spam in text for spam in spam_keywords):
            continue
            
        # 提取中文词语（2个字符以上，但不超过10个字符）
        words = re.findall(r'[\u4e00-\u9fa5]{2,10}', text)
        all_words.extend(words)
        
        # 提取英文单词（3-15个字符）
        english_words = re.findall(r'[a-zA-Z]{3,15}', text.lower())
        all_words.extend(english_words)
    
    word_counter = Counter(all_words)
    
    # 过滤掉表情符号和常用无意义词
    stopwords = {'这个', '那个', '什么', '怎么', '为什么', '如果', '但是', '不过', '可是',
                 '还是', '应该', '可以', '不会', '不能', '没有', '不是', '就是', '都是',
                 'doge', '笑哭', '嘿嘿', '哈哈', '呵呵', '嘻嘻', '嘿嘿嘿'}
    
    filtered_words = {word: count for word, count in word_counter.items() 
                      if word not in stopwords and count >= 2}
    
    print("出现频率最高的有价值词语:")
    for word, count in Counter(filtered_words).most_common(20):
        print(f"  {word}: {count} 次")
    
    # 提取有价值的具体信息
    print("\n【提取的关键信息】")
    
    # 提取歌曲名称
    song_patterns = [
        r'[iI][nN]\s*[hH]eat',
        r'night\s*drive',
        r'phonk',
        r'remix',
        r'[A-Za-z]+\s+[A-Za-z]+',  # 英文歌曲名
    ]
    
    songs_mentioned = set()
    for text in texts:
        for pattern in song_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            songs_mentioned.update(matches)
    
    if songs_mentioned:
        print(f"\n🎵 提到的歌曲/音乐 ({len(songs_mentioned)} 个):")
        for song in sorted(songs_mentioned):
            print(f"  - {song}")
    
    # 提取车型名称
    car_patterns = [
        r'911\w*',  # 911系列
        r'Porsche',
        r'Singer',
        r'RUF',
        r'卡雷拉',
        r'GT\d*',
        r'918',
        r'356a',
    ]
    
    cars_mentioned = set()
    for text in texts:
        for pattern in car_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            cars_mentioned.update(matches)
    
    if cars_mentioned:
        print(f"\n🚗 提到的车型 ({len(cars_mentioned)} 个):")
        for car in sorted(cars_mentioned):
            print(f"  - {car}")
    
    # 4. 情感倾向分析（简单版）
    print("\n【情感倾向分析】")
    positive_keywords = ['好', '棒', '赞', '喜欢', '爱', '不错', '好看', '好听', '厉害', '支持', '👍', '太棒了', 'nice', 'great', 'amazing']
    negative_keywords = ['差', '不好', '垃圾', '失望', '讨厌', '问题', '错误', '失败']
    
    positive_count = 0
    negative_count = 0
    
    for text in texts:
        text_lower = text.lower()
        pos_score = sum(1 for kw in positive_keywords if kw in text_lower)
        neg_score = sum(1 for kw in negative_keywords if kw in text_lower)
        
        if pos_score > neg_score:
            positive_count += 1
        elif neg_score > pos_score:
            negative_count += 1
    
    neutral_count = len(texts) - positive_count - negative_count
    
    print(f"积极: {positive_count} 条 ({positive_count/len(texts)*100:.1f}%)")
    print(f"中性: {neutral_count} 条 ({neutral_count/len(texts)*100:.1f}%)")
    print(f"消极: {negative_count} 条 ({negative_count/len(texts)*100:.1f}%)")
    
    # 5. 提取所有评论文本（纯文本）
    print("\n【所有评论内容提取】")
    print(f"\n提取所有 {len(texts)} 条评论文本到文件...")
    
    with open('downloads/comments_extracted.txt', 'w', encoding='utf-8') as f:
        f.write("="*60 + "\n")
        f.write("B站评论内容提取\n")
        f.write("="*60 + "\n\n")
        
        for i, detail in enumerate(details, 1):
            f.write(f"[{i}] {detail['type']} - {detail['user']}\n")
            f.write(f"点赞: {detail['like']}\n")
            f.write(f"内容: {detail['text']}\n")
            f.write("-" * 60 + "\n\n")
    
    print("✅ 评论内容已保存到: downloads/comments_extracted.txt")
    
    # 6. 保存分析报告
    print("\n【生成分析报告】")
    report = {
        '总评论数': len([d for d in details if d['type'] == '主评论']),
        '总回复数': len([d for d in details if d['type'] == '回复']),
        '总文本数': len(texts),
        '总字数': sum(len(t) for t in texts),
        '平均长度': round(sum(len(t) for t in texts) / len(texts), 1),
        '音乐相关评论数': len(music_comments),
        '车型相关评论数': len(car_comments),
        '愿望类评论数': len(wish_comments),
        '问题类评论数': len(question_comments),
        '热门评论': [{'user': c['user'], 'text': c['text'], 'like': c['like']} 
                    for c in sorted_by_like[:20]],
        '高频词汇': dict(word_counter.most_common(30)),
        '情感分析': {
            '积极': positive_count,
            '中性': neutral_count,
            '消极': negative_count
        }
    }
    
    with open('downloads/comments_analysis_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print("✅ 分析报告已保存到: downloads/comments_analysis_report.json")
    
    return report

def main():
    import sys
    
    comments_file = 'downloads/BV1qU2eB6E6t_comments.json'
    
    if len(sys.argv) > 1:
        comments_file = sys.argv[1]
    
    try:
        print(f"正在分析评论文件: {comments_file}\n")
        texts, details = extract_comments(comments_file)
        report = analyze_comments(texts, details)
        
        print("\n" + "="*60)
        print("分析完成！")
        print("="*60)
        
    except FileNotFoundError:
        print(f"❌ 错误: 找不到文件 {comments_file}")
        print("请确保评论JSON文件存在")
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()

