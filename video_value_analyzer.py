#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""视频价值评估工具 - 分析视频是否值得观看，适合什么人群"""

import json
import os
import re
from datetime import datetime

def analyze_video_value(bvid):
    """分析视频价值"""
    info_file = f'downloads/{bvid}_info.json'
    comments_file = f'downloads/{bvid}_comments.json'
    
    # 读取视频信息
    if not os.path.exists(info_file):
        print(f"❌ 视频信息文件不存在: {info_file}")
        print("请先运行爬虫获取视频信息")
        return None
    
    with open(info_file, 'r', encoding='utf-8') as f:
        video_info = json.load(f)
    
    # 读取评论（如果有）
    comments = []
    if os.path.exists(comments_file):
        with open(comments_file, 'r', encoding='utf-8') as f:
            comments = json.load(f)
    
    print("="*70)
    print("📺 视频价值评估报告")
    print("="*70)
    
    # 1. 基本信息
    title = video_info.get('title', '未知标题')
    owner = video_info.get('owner', '未知UP主')
    stats = video_info.get('stats', {})
    video_data = video_info.get('video_info', {})
    
    print(f"\n【视频基本信息】")
    print(f"标题: {title}")
    print(f"UP主: {owner}")
    print(f"时长: {video_data.get('duration', 0)} 秒 ({video_data.get('duration', 0)//60} 分钟)")
    print(f"分类: {video_data.get('tname', '未知')}")
    print(f"发布时间: {datetime.fromtimestamp(video_data.get('pubdate', 0)).strftime('%Y-%m-%d %H:%M:%S') if video_data.get('pubdate') else '未知'}")
    
    description = video_data.get('description', '')
    if description:
        print(f"\n视频描述:")
        print(f"{description[:200]}..." if len(description) > 200 else description)
    
    # 2. 数据指标分析
    print(f"\n【数据指标】")
    views = stats.get('播放', 0) or stats.get('view', 0)
    likes = stats.get('点赞', 0) or stats.get('like', 0)
    coins = stats.get('投币', 0) or stats.get('coin', 0)
    favorites = stats.get('收藏', 0) or stats.get('favorite', 0)
    shares = stats.get('转发', 0) or stats.get('share', 0)
    comments_count = stats.get('评论', 0) or stats.get('reply', 0)
    danmaku = stats.get('弹幕', 0) or stats.get('danmaku', 0)
    
    print(f"播放量: {views:,}")
    print(f"点赞数: {likes:,}")
    print(f"投币数: {coins:,}")
    print(f"收藏数: {favorites:,}")
    print(f"转发数: {shares:,}")
    print(f"评论数: {comments_count:,}")
    print(f"弹幕数: {danmaku:,}")
    
    # 计算互动率
    if views > 0:
        interaction_rate = ((likes + coins + favorites + comments_count) / views) * 100
        print(f"\n互动率: {interaction_rate:.2f}%")
        
        like_rate = (likes / views) * 100 if views > 0 else 0
        coin_rate = (coins / views) * 100 if views > 0 else 0
        favorite_rate = (favorites / views) * 100 if views > 0 else 0
        
        print(f"点赞率: {like_rate:.2f}%")
        print(f"投币率: {coin_rate:.2f}%")
        print(f"收藏率: {favorite_rate:.2f}%")
    
    # 3. 内容分析
    print(f"\n【内容分析】")
    
    # 分析标题关键词
    title_lower = title.lower()
    
    # 学科分类
    subjects = {
        '物理': ['physics', '物理', '力学', 'kinematics', 'mechanics', 'thermodynamics', 'electromagnetism'],
        '数学': ['math', '数学', 'calculus', 'algebra', 'geometry', 'statistics'],
        '化学': ['chemistry', '化学', 'organic', 'inorganic'],
        '生物': ['biology', '生物', 'genetics', 'anatomy'],
        '计算机': ['computer', '编程', 'code', 'programming', 'algorithm', 'software'],
        '英语': ['english', '英语', 'language', 'vocabulary', 'grammar'],
        '历史': ['history', '历史', 'ancient', 'civilization'],
        '经济': ['economics', '经济', 'finance', 'business'],
    }
    
    detected_subjects = []
    for subject, keywords in subjects.items():
        if any(kw in title_lower for kw in keywords):
            detected_subjects.append(subject)
    
    if detected_subjects:
        print(f"学科分类: {', '.join(detected_subjects)}")
    
    # 难度级别判断
    difficulty_keywords = {
        '入门': ['introduction', '入门', '基础', 'basic', 'beginner', 'first', 'chapter 1', 'chapter1'],
        '中级': ['intermediate', '中级', 'advanced', '高级', 'chapter 2', 'chapter 3'],
        '高级': ['advanced', '高级', 'expert', 'master', 'graduate', '研究生'],
    }
    
    difficulty = '未知'
    for level, keywords in difficulty_keywords.items():
        if any(kw in title_lower for kw in keywords):
            difficulty = level
            break
    
    print(f"难度级别: {difficulty}")
    
    # 4. 适合人群分析
    print(f"\n【适合人群】")
    
    suitable_for = []
    
    # 基于标题和描述判断
    if 'conceptual' in title_lower or '概念' in title_lower:
        suitable_for.append("• 需要理解物理概念的学生")
        suitable_for.append("• 希望建立物理思维框架的学习者")
    
    if 'kinematics' in title_lower or '运动学' in title_lower:
        suitable_for.append("• 学习运动学相关内容的物理学习者")
        suitable_for.append("• 准备物理考试的学生")
    
    if 'chapter 1' in title_lower or '第一章' in title_lower:
        suitable_for.append("• 初学者（第一章内容）")
        suitable_for.append("• 刚开始学习该学科的学生")
    
    if 'english' in title_lower or '英语' in title_lower or owner == '寻回英语':
        suitable_for.append("• 想通过英语学习其他学科的学生")
        suitable_for.append("• 需要提高英语学术词汇的学习者")
        suitable_for.append("• 准备出国留学的学生")
    
    # 基于数据判断
    if views < 100:
        suitable_for.append("• 小众内容爱好者（播放量较低，可能是专业内容）")
    
    if comments_count == 0:
        suitable_for.append("• 新内容探索者（暂无评论，可能是新发布或小众内容）")
    
    if not suitable_for:
        suitable_for.append("• 对该主题感兴趣的学习者")
        suitable_for.append("• 需要学习相关内容的学生")
    
    for item in suitable_for:
        print(item)
    
    # 5. 价值评估
    print(f"\n【价值评估】")
    
    value_score = 0
    value_factors = []
    
    # 评分标准
    # 教育类视频的特殊处理
    is_educational = any(keyword in title_lower or keyword in description.lower() 
                        for keyword in ['chapter', 'lesson', 'tutorial', 'learn', 'study', 
                                       '教学', '课程', '学习', '教程', '第一章', '第二章'])
    
    if is_educational:
        # 教育类视频，即使播放量低也可能有价值
        if views > 1000:
            value_score += 2
            value_factors.append("✓ 播放量较高，说明内容有一定关注度")
        elif views > 100:
            value_score += 1
            value_factors.append("✓ 播放量中等")
        else:
            value_score += 1  # 教育类新内容也给予基础分
            value_factors.append("ℹ 播放量较低，但可能是新发布的教育内容，值得尝试")
    else:
        if views > 10000:
            value_score += 2
            value_factors.append("✓ 播放量较高，说明内容有一定关注度")
        elif views > 1000:
            value_score += 1
            value_factors.append("✓ 播放量中等")
        else:
            value_factors.append("⚠ 播放量较低，可能是新内容或小众内容")
    
    if likes > 0 and views > 0:
        like_rate = (likes / views) * 100
        if like_rate > 5:
            value_score += 2
            value_factors.append("✓ 点赞率很高，说明内容质量好")
        elif like_rate > 2:
            value_score += 1
            value_factors.append("✓ 点赞率中等")
    
    if favorites > views * 0.1:
        value_score += 2
        value_factors.append("✓ 收藏率很高，说明内容有保存价值")
    elif favorites > views * 0.05:
        value_score += 1
        value_factors.append("✓ 收藏率中等")
    
    if comments_count > 0:
        value_score += 1
        value_factors.append("✓ 有评论互动，说明有讨论价值")
    
    if 'conceptual' in title_lower:
        value_score += 2  # 概念性内容很重要
        value_factors.append("✓ 概念性内容，有助于理解基础理论")
    
    if 'chapter 1' in title_lower or '第一章' in title_lower:
        value_score += 2  # 第一章内容很重要
        value_factors.append("✓ 第一章内容，适合系统学习")
    
    # 教育类视频额外加分
    if is_educational:
        value_score += 2
        value_factors.append("✓ 教育类内容，有明确的学习目标")
        
        # 检查是否有明确的教材来源
        if 'alevel' in description.lower() or 'as' in description.lower() or '教材' in description:
            value_score += 1
            value_factors.append("✓ 基于标准教材（AS/A-Level），内容权威")
        
        if '学术英语' in description or 'academic' in description.lower():
            value_score += 1
            value_factors.append("✓ 培养学术英语能力，适合国际化学习")
    
    # 显示评分因素
    for factor in value_factors:
        print(factor)
    
    # 总体评分（动态调整最大值）
    max_score = 12 if is_educational else 10
    score_percentage = (value_score / max_score) * 100
    
    print(f"\n价值评分: {value_score}/{max_score} ({score_percentage:.0f}%)")
    
    if score_percentage >= 70:
        rating = "⭐⭐⭐⭐⭐ 高价值"
        recommendation = "强烈推荐观看"
    elif score_percentage >= 50:
        rating = "⭐⭐⭐⭐ 中等价值"
        recommendation = "值得观看"
    elif score_percentage >= 30:
        rating = "⭐⭐⭐ 一般价值"
        recommendation = "可以观看"
    else:
        rating = "⭐⭐ 低价值"
        recommendation = "谨慎观看（可能是新内容或小众内容）"
    
    print(f"评级: {rating}")
    print(f"建议: {recommendation}")
    
    # 6. 评论分析（如果有）
    if comments:
        print(f"\n【评论分析】")
        print(f"共 {len(comments)} 条评论")
        
        # 分析评论情感
        positive_keywords = ['好', '棒', '赞', '有用', '帮助', '感谢', '清晰', '易懂', '推荐']
        negative_keywords = ['差', '不好', '难懂', '模糊', '不清晰', '失望']
        
        positive_count = 0
        negative_count = 0
        
        valuable_comments = []
        
        for comment in comments[:20]:  # 分析前20条
            text = comment.get('message', '').lower()
            pos_score = sum(1 for kw in positive_keywords if kw in text)
            neg_score = sum(1 for kw in negative_keywords if kw in text)
            
            if pos_score > neg_score:
                positive_count += 1
            elif neg_score > pos_score:
                negative_count += 1
            
            # 提取有价值的评论
            if comment.get('like', 0) > 5 or len(comment.get('message', '')) > 50:
                valuable_comments.append({
                    'user': comment.get('uname', '未知'),
                    'text': comment.get('message', '')[:100],
                    'like': comment.get('like', 0)
                })
        
        if positive_count > 0 or negative_count > 0:
            print(f"正面评价: {positive_count} 条")
            print(f"负面评价: {negative_count} 条")
        
        if valuable_comments:
            print(f"\n有价值的评论:")
            for i, cmt in enumerate(valuable_comments[:5], 1):
                print(f"{i}. 【{cmt['user']}】({cmt['like']}赞): {cmt['text']}...")
    else:
        print(f"\n【评论分析】")
        print("⚠ 暂无评论，无法基于评论进行评估")
        print("建议：可以观看后自行判断内容质量")
    
    # 7. 综合建议
    print(f"\n【综合建议】")
    
    suggestions = []
    
    if views < 100:
        suggestions.append("• 这是一个新发布或小众内容，播放量较低")
        suggestions.append("• 如果内容符合你的学习需求，值得尝试观看")
    
    if 'conceptual' in title_lower:
        suggestions.append("• 概念性内容适合需要理解基础理论的学习者")
        suggestions.append("• 建议配合教材或笔记一起学习")
    
    if 'english' in title_lower or owner == '寻回英语':
        suggestions.append("• 这是英语教学视频，适合想用英语学习物理的学生")
        suggestions.append("• 可以同时提高英语和物理水平")
    
    if comments_count == 0:
        suggestions.append("• 暂无评论，建议观看后留下反馈帮助其他学习者")
    
    if not suggestions:
        suggestions.append("• 根据你的学习需求决定是否观看")
        suggestions.append("• 建议先观看前几分钟判断内容质量")
    
    for suggestion in suggestions:
        print(suggestion)
    
    # 保存报告
    report = {
        'bvid': bvid,
        'title': title,
        'owner': owner,
        'stats': stats,
        'value_score': value_score,
        'max_score': max_score,
        'score_percentage': score_percentage,
        'rating': rating,
        'recommendation': recommendation,
        'suitable_for': suitable_for,
        'difficulty': difficulty,
        'subjects': detected_subjects,
        'suggestions': suggestions,
        'comments_count': len(comments) if comments else 0
    }
    
    report_file = f'downloads/{bvid}_value_report.json'
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 评估报告已保存到: {report_file}")
    print("="*70)
    
    return report

def main():
    import sys
    
    if len(sys.argv) < 2:
        print("使用方法: python video_value_analyzer.py <BV号或视频URL>")
        print("示例: python video_value_analyzer.py BV1iSugzAEzb")
        sys.exit(1)
    
    input_str = sys.argv[1]
    
    # 提取BV号
    if 'BV' in input_str:
        bvid_match = re.search(r'BV[a-zA-Z0-9]+', input_str)
        if bvid_match:
            bvid = bvid_match.group()
        else:
            print("❌ 无法从输入中提取BV号")
            sys.exit(1)
    else:
        bvid = input_str
    
    analyze_video_value(bvid)

if __name__ == '__main__':
    main()

