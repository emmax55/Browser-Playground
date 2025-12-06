#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成视频评估的易读总结"""

import json
import sys

def generate_summary(bvid):
    """生成易读的总结报告"""
    report_file = f'downloads/{bvid}_value_report.json'
    
    try:
        with open(report_file, 'r', encoding='utf-8') as f:
            report = json.load(f)
    except FileNotFoundError:
        print(f"❌ 找不到评估报告: {report_file}")
        print("请先运行 video_value_analyzer.py 生成评估报告")
        return
    
    print("\n" + "="*70)
    print("📋 视频价值评估总结")
    print("="*70)
    
    print(f"\n📺 视频: {report['title']}")
    print(f"👤 UP主: {report['owner']}")
    print(f"📊 评分: {report['rating']} ({report['score_percentage']:.0f}%)")
    print(f"💡 建议: {report['recommendation']}")
    
    print(f"\n🎯 适合人群:")
    for item in report['suitable_for']:
        print(f"  {item}")
    
    print(f"\n📚 内容特点:")
    print(f"  • 学科: {', '.join(report.get('subjects', ['未知']))}")
    print(f"  • 难度: {report.get('difficulty', '未知')}")
    
    stats = report.get('stats', {})
    views = stats.get('播放', 0) or stats.get('view', 0)
    comments_count = report.get('comments_count', 0)
    
    print(f"\n📈 数据概览:")
    print(f"  • 播放量: {views:,}")
    print(f"  • 评论数: {comments_count}")
    
    if comments_count == 0:
        print(f"\n⚠️  注意: 暂无评论，建议观看后自行判断")
    
    print(f"\n💬 综合建议:")
    for suggestion in report.get('suggestions', []):
        print(f"  {suggestion}")
    
    print("\n" + "="*70)
    print("💡 快速判断:")
    
    if report['score_percentage'] >= 70:
        print("✅ 这是一个高质量的教育内容，强烈推荐观看！")
        print("   特别适合需要系统学习该主题的学生")
    elif report['score_percentage'] >= 50:
        print("✅ 内容有一定价值，值得观看")
    else:
        print("⚠️  内容可能较新或小众，建议先观看几分钟判断是否适合")
    
    print("="*70 + "\n")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("使用方法: python generate_summary.py <BV号>")
        sys.exit(1)
    
    bvid = sys.argv[1]
    if 'BV' not in bvid:
        # 尝试提取
        import re
        match = re.search(r'BV[a-zA-Z0-9]+', bvid)
        if match:
            bvid = match.group()
    
    generate_summary(bvid)

