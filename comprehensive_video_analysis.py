#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""综合视频分析 - 结合视频内容分析和评论分析"""

import json
import os
import sys
from video_value_analyzer import analyze_video_value
from analyze_comments import extract_comments, analyze_comments

def comprehensive_analysis(bvid, video_url):
    """综合分析视频：内容 + 评论 + 价值评估"""
    print("="*70)
    print("📊 综合视频分析报告")
    print("="*70)
    
    # 1. 视频价值评估（基于元数据）
    print("\n【第一部分：视频元数据分析】")
    print("-"*70)
    value_report = analyze_video_value(bvid)
    
    # 2. 视频实际内容分析
    print("\n\n【第二部分：视频实际内容分析】")
    print("-"*70)
    
    content_file = f'downloads/{bvid}_content_analysis.json'
    if os.path.exists(content_file):
        with open(content_file, 'r', encoding='utf-8') as f:
            content_analysis = json.load(f)
        
        print(f"\n📝 转录统计:")
        print(f"  字数: {content_analysis.get('char_count', 0):,} 字")
        print(f"  词数: {content_analysis.get('word_count', 0):,} 词")
        
        print(f"\n📚 实际教学内容:")
        print(f"  关键概念: {len(content_analysis.get('key_concepts', []))} 个")
        for i, concept in enumerate(content_analysis.get('key_concepts', [])[:10], 1):
            print(f"    {i}. {concept}")
        
        if content_analysis.get('important_terms'):
            print(f"\n  重要术语: {', '.join(content_analysis.get('important_terms', [])[:15])}")
        
        print(f"\n  难度级别: {content_analysis.get('difficulty', '未知')}")
        print(f"  适合初学者: {'是' if content_analysis.get('is_beginner') else '否'}")
        print(f"  内容价值评分: {content_analysis.get('value_score', 0)}/10")
        print(f"  评价: {content_analysis.get('value_comment', '')}")
        
        # 显示内容摘要
        transcript_file = f'downloads/{bvid}_transcript.txt'
        if os.path.exists(transcript_file):
            with open(transcript_file, 'r', encoding='utf-8') as f:
                transcript = f.read()
            
            print(f"\n📄 内容摘要（前500字）:")
            print(f"{transcript[:500]}...")
    else:
        print("⚠️  视频内容分析文件不存在")
        print("提示: 运行 analyze_video_content.py 来生成内容分析")
        content_analysis = None
    
    # 3. 评论分析（如果有）
    print("\n\n【第三部分：用户评论分析】")
    print("-"*70)
    
    comments_file = f'downloads/{bvid}_comments.json'
    if os.path.exists(comments_file):
        try:
            texts, details = extract_comments(comments_file)
            comments_summary = analyze_comments(texts, details)
            
            # 提取评论中的关键信息
            print(f"\n💬 评论洞察:")
            print(f"  总评论数: {len(details)} 条")
            
            # 分析评论中的关键词
            positive_words = ['好', '棒', '有用', '帮助', '清晰', '易懂', '推荐', '感谢']
            negative_words = ['差', '难懂', '模糊', '失望']
            
            positive_comments = sum(1 for d in details 
                                  if any(word in d['text'].lower() for word in positive_words))
            negative_comments = sum(1 for d in details 
                                  if any(word in d['text'].lower() for word in negative_words))
            
            if positive_comments > 0 or negative_comments > 0:
                print(f"  正面反馈: {positive_comments} 条")
                print(f"  负面反馈: {negative_comments} 条")
                if positive_comments > negative_comments:
                    print(f"  ✓ 整体评价: 积极正面")
                elif negative_comments > positive_comments:
                    print(f"  ⚠ 整体评价: 需要改进")
            
        except Exception as e:
            print(f"⚠️  评论分析失败: {str(e)}")
    else:
        print("⚠️  暂无评论数据")
        print("提示: 运行 bilibili_crawler.py --comments 来获取评论")
    
    # 4. 综合建议
    print("\n\n【第四部分：综合评估与建议】")
    print("-"*70)
    
    print(f"\n📊 综合评分:")
    
    # 计算综合评分
    score_components = []
    
    if value_report:
        score_components.append(("元数据评估", value_report.get('score_percentage', 0)))
    
    if content_analysis:
        content_score = content_analysis.get('value_score', 0) * 10  # 转换为百分比
        score_components.append(("内容质量", content_score))
    
    if score_components:
        avg_score = sum(s[1] for s in score_components) / len(score_components)
        print(f"  平均评分: {avg_score:.1f}%")
        for name, score in score_components:
            print(f"  • {name}: {score:.1f}%")
    
    print(f"\n🎯 视频适合人群:")
    suitable_list = []
    
    if value_report:
        suitable_list.extend(value_report.get('suitable_for', []))
    
    if content_analysis:
        suitable_list.extend(content_analysis.get('suitable_for', []))
    
    # 去重并显示
    unique_suitable = []
    seen = set()
    for item in suitable_list:
        item_clean = item.replace('•', '').strip()
        if item_clean not in seen:
            seen.add(item_clean)
            unique_suitable.append(item_clean)
    
    for item in unique_suitable[:15]:
        print(f"  • {item}")
    
    print(f"\n💡 学习建议:")
    suggestions = []
    
    if content_analysis:
        concepts = content_analysis.get('key_concepts', [])
        if concepts:
            suggestions.append(f"重点学习: {', '.join(concepts[:5])}")
        
        if content_analysis.get('is_beginner'):
            suggestions.append("适合初学者，建议从基础概念开始")
        
        if content_analysis.get('difficulty') == '入门':
            suggestions.append("这是入门级内容，适合系统学习")
    
    if value_report:
        suggestions.extend(value_report.get('suggestions', [])[:3])
    
    if not suggestions:
        suggestions.append("根据你的学习需求决定是否观看")
        suggestions.append("建议先观看前几分钟判断内容质量")
    
    for suggestion in suggestions[:8]:
        print(f"  • {suggestion}")
    
    # 5. 保存综合报告
    comprehensive_report = {
        'bvid': bvid,
        'metadata_analysis': value_report,
        'content_analysis': content_analysis,
        'summary': {
            'overall_score': avg_score if score_components else None,
            'suitable_for': unique_suitable,
            'suggestions': suggestions,
            'key_concepts': content_analysis.get('key_concepts', []) if content_analysis else [],
        }
    }
    
    report_file = f'downloads/{bvid}_comprehensive_report.json'
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(comprehensive_report, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 综合报告已保存: {report_file}")
    print("="*70)
    
    return comprehensive_report

def main():
    if len(sys.argv) < 2:
        print("使用方法: python comprehensive_video_analysis.py <BV号或URL>")
        print("\n完整流程:")
        print("  1. python bilibili_crawler.py <URL> --comments  # 获取评论")
        print("  2. python analyze_video_content.py <URL>         # 分析视频内容")
        print("  3. python comprehensive_video_analysis.py <URL>  # 生成综合报告")
        sys.exit(1)
    
    input_str = sys.argv[1]
    import re
    
    # 提取BV号
    if 'BV' in input_str:
        bvid_match = re.search(r'BV[a-zA-Z0-9]+', input_str)
        bvid = bvid_match.group() if bvid_match else input_str
    else:
        bvid = input_str
    
    video_url = input_str if 'http' in input_str else f"https://www.bilibili.com/video/{bvid}"
    
    try:
        comprehensive_analysis(bvid, video_url)
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()

