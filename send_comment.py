#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""发送B站评论的便捷脚本"""

import sys
from bilibili_crawler import BilibiliCrawler

def main():
    if len(sys.argv) < 2:
        print("使用方法: python send_comment.py <视频URL> <评论内容> [Cookie文件路径]")
        print("\n示例:")
        print("  python send_comment.py https://www.bilibili.com/video/BV1qU2eB6E6t '哈哈哈太好了'")
        print("\n如何获取Cookie:")
        print("  1. 在浏览器中登录B站")
        print("  2. 打开开发者工具（F12）")
        print("  3. 进入Application/存储 -> Cookies -> https://www.bilibili.com")
        print("  4. 复制以下Cookie的值:")
        print("     - SESSDATA (最重要的登录凭证)")
        print("     - bili_jct (CSRF token，用于发送评论)")
        print("  5. 创建cookies.txt文件，格式:")
        print("     SESSDATA=你的SESSDATA值")
        print("     bili_jct=你的bili_jct值")
        sys.exit(1)
    
    video_url = sys.argv[1]
    comment_text = sys.argv[2] if len(sys.argv) > 2 else "哈哈哈太好了"
    cookie_file = sys.argv[3] if len(sys.argv) > 3 else "cookies.txt"
    
    # 读取Cookie
    cookies = None
    try:
        if os.path.exists(cookie_file):
            cookies = {}
            with open(cookie_file, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if '=' in line and not line.startswith('#'):
                        key, value = line.split('=', 1)
                        cookies[key.strip()] = value.strip()
            print(f"✅ 已从 {cookie_file} 加载Cookie")
        else:
            print(f"⚠️  Cookie文件 {cookie_file} 不存在")
            print("请创建该文件并添加你的Cookie（格式：KEY=VALUE）")
            sys.exit(1)
    except Exception as e:
        print(f"❌ 读取Cookie文件失败: {e}")
        sys.exit(1)
    
    if not cookies or 'SESSDATA' not in cookies:
        print("❌ Cookie文件缺少SESSDATA，无法发送评论")
        sys.exit(1)
    
    # 发送评论
    crawler = BilibiliCrawler(cookies=cookies)
    bvid = crawler.extract_bvid(video_url)
    
    print(f"\n视频: {bvid}")
    print(f"评论: {comment_text}\n")
    
    try:
        crawler.send_comment(bvid, comment_text)
        print("\n✅ 评论发送成功！")
    except Exception as e:
        print(f"\n❌ 评论发送失败: {e}")
        sys.exit(1)

if __name__ == '__main__':
    import os
    main()

