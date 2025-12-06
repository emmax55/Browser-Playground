#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站视频信息爬虫
功能：爬取视频、音频、点赞、投币、收藏、转发等信息
"""

import re
import json
import os
import requests
from urllib.parse import urlparse, parse_qs
import time
import subprocess
import shutil
import random


class BilibiliCrawler:
    def __init__(self, cookies=None):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Referer': 'https://www.bilibili.com/',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
        self.base_url = "https://www.bilibili.com"
        self.api_base = "https://api.bilibili.com"
        
        # 设置Cookie（如果提供）
        if cookies:
            self.set_cookies(cookies)
    
    def set_cookies(self, cookies):
        """设置Cookie，支持字符串或字典格式"""
        if isinstance(cookies, str):
            # 如果是字符串，解析为字典
            cookie_dict = {}
            for item in cookies.split(';'):
                if '=' in item:
                    key, value = item.strip().split('=', 1)
                    cookie_dict[key] = value
            cookies = cookie_dict
        
        # 设置Cookie到session
        for key, value in cookies.items():
            self.session.cookies.set(key, value, domain='.bilibili.com')
        
    def extract_bvid(self, url):
        """从URL中提取BV号"""
        # 支持多种URL格式
        patterns = [
            r'BV([a-zA-Z0-9]+)',  # BV号格式
            r'video/([a-zA-Z0-9]+)',  # /video/BVxxx格式
            r'bvid=([a-zA-Z0-9]+)',  # 参数格式
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                bvid = match.group(1)
                if not bvid.startswith('BV'):
                    bvid = 'BV' + bvid
                return bvid
        
        raise ValueError(f"无法从URL中提取BV号: {url}")
    
    def get_video_info(self, bvid):
        """获取视频基本信息"""
        url = f"{self.api_base}/x/web-interface/view"
        params = {'bvid': bvid}
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('code') != 0:
                raise Exception(f"API返回错误: {data.get('message', '未知错误')}")
            
            return data.get('data', {})
        except requests.RequestException as e:
            raise Exception(f"请求失败: {str(e)}")
    
    def get_video_stat(self, bvid):
        """获取视频统计数据（点赞、投币、收藏、转发）"""
        video_info = self.get_video_info(bvid)
        
        stat = video_info.get('stat', {})
        return {
            '点赞': stat.get('like', 0),
            '投币': stat.get('coin', 0),
            '收藏': stat.get('favorite', 0),
            '转发': stat.get('share', 0),
            '播放': stat.get('view', 0),
            '弹幕': stat.get('danmaku', 0),
            '评论': stat.get('reply', 0),
        }
    
    def send_comment(self, bvid, message):
        """发送评论"""
        # 获取视频信息以获取aid
        video_info = self.get_video_info(bvid)
        aid = video_info.get('aid')
        
        if not aid:
            raise Exception("无法获取视频aid")
        
        url = f"{self.api_base}/x/v2/reply/add"
        
        # B站评论API需要的参数
        data = {
            'oid': aid,  # 视频aid
            'type': 1,   # 1表示视频
            'message': message,
            'plat': 1,   # 平台类型
            'jsonp': 'jsonp',
            'csrf': self.session.cookies.get('bili_jct', ''),  # 需要csrf token
        }
        
        # 检查是否有必要的Cookie
        if not self.session.cookies.get('SESSDATA'):
            raise Exception("需要登录Cookie（SESSDATA）才能发送评论。请查看README了解如何获取Cookie。")
        
        if not data['csrf']:
            raise Exception("需要CSRF token（bili_jct Cookie）才能发送评论。请查看README了解如何获取Cookie。")
        
        try:
            response = self.session.post(url, data=data, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if result.get('code') != 0:
                error_msg = result.get('message', '未知错误')
                raise Exception(f"评论发送失败: {error_msg}")
            
            print(f"✅ 评论发送成功！")
            if 'data' in result and 'rpid' in result['data']:
                print(f"   评论ID: {result['data']['rpid']}")
            
            return result
        except requests.RequestException as e:
            raise Exception(f"请求失败: {str(e)}")
    
    def human_like_delay(self, min_seconds=2, max_seconds=5):
        """模拟人类操作的随机延迟"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
        return delay
    
    def get_comments(self, bvid, max_pages=100, use_cursor=True):
        """获取视频的所有评论（模拟人工操作）"""
        # 获取视频信息以获取aid
        video_info = self.get_video_info(bvid)
        aid = video_info.get('aid')
        
        if not aid:
            raise Exception("无法获取视频aid")
        
        url = f"{self.api_base}/x/v2/reply/main"
        all_comments = []
        seen_rpids = set()  # 用于去重
        
        # 尝试两种排序方式获取更多评论
        modes = [3, 2]  # 3=按时间，2=按热度
        mode_names = {3: "按时间", 2: "按热度"}
        
        print(f"开始爬取评论（视频aid: {aid}，模拟人工操作）...")
        print("提示：为避免被识别为爬虫，已添加随机延迟")
        print("策略：使用多种排序方式获取完整评论\n")
        
        for mode in modes:
            print(f"\n{'='*50}")
            print(f"开始爬取 {mode_names[mode]} 排序的评论...")
            print(f"{'='*50}\n")
            
            page = 1
            next_cursor = 0
            consecutive_empty = 0
            max_consecutive_empty = 3
            mode_comments = 0
            
            while page <= max_pages:
                # 使用游标方式获取（更准确）
                if use_cursor and page > 1 and next_cursor > 0:
                    params = {
                        'oid': aid,
                        'type': 1,
                        'mode': mode,
                        'next': next_cursor,  # 使用游标
                        'ps': 20,
                    }
                else:
                    # 第一页或非游标模式
                    params = {
                        'oid': aid,
                        'type': 1,
                        'mode': mode,
                        'next': page,
                        'ps': 20,
                    }
                
                try:
                    # 模拟人类浏览前的延迟
                    if page > 1:
                        delay = self.human_like_delay(min_seconds=2.5, max_seconds=6.0)
                        print(f"等待 {delay:.1f} 秒（模拟阅读时间）...")
                    
                    # 添加随机User-Agent变化（轻微）
                    original_ua = self.session.headers.get('User-Agent', '')
                    
                    response = self.session.get(url, params=params, timeout=15)
                    response.raise_for_status()
                    data = response.json()
                    
                    if data.get('code') != 0:
                        error_msg = data.get('message', '未知错误')
                        if page == 1:
                            raise Exception(f"API返回错误: {error_msg}")
                        else:
                            print(f"⚠️  第 {page} 页API返回错误: {error_msg}，跳过...")
                            consecutive_empty += 1
                            if consecutive_empty >= max_consecutive_empty:
                                print("连续多次获取失败，可能已到最后一页")
                                break
                            page += 1
                            continue
                    
                    replies_data = data.get('data', {}).get('replies', [])
                    
                    if not replies_data:
                        consecutive_empty += 1
                        print(f"第 {page} 页没有评论（连续空页: {consecutive_empty}/{max_consecutive_empty}）")
                        if consecutive_empty >= max_consecutive_empty:
                            print("连续多页无数据，判断为已爬取完成")
                            break
                        page += 1
                        continue
                    
                    # 重置连续空页计数
                    consecutive_empty = 0
                    
                    # 更新游标（如果有）
                    if use_cursor:
                        cursor_info = data.get('data', {}).get('cursor', {})
                        if cursor_info:
                            next_cursor = cursor_info.get('next', 0)
                            if next_cursor == 0:
                                # 游标为0表示没有更多了
                                consecutive_empty += 1
                                if consecutive_empty >= 2:
                                    print("游标已归零，没有更多评论")
                                    break
                    
                    # 处理评论数据
                    new_comments_count = 0
                    for reply in replies_data:
                        rpid = reply.get('rpid')
                        
                        # 跳过已存在的评论（去重）
                        if rpid in seen_rpids:
                            continue
                        seen_rpids.add(rpid)
                        comment_info = {
                            'rpid': reply.get('rpid'),  # 评论ID
                            'mid': reply.get('mid'),     # 用户ID
                            'uname': reply.get('member', {}).get('uname', '未知用户'),  # 用户名
                            'message': reply.get('content', {}).get('message', ''),  # 评论内容
                            'like': reply.get('like', 0),  # 点赞数
                            'ctime': reply.get('ctime', 0),  # 评论时间戳
                            'replies': reply.get('replies', 0),  # 回复数
                            'page': page,  # 记录所在页码
                        }
                        
                        # 获取回复的评论（二级评论）
                        if reply.get('replies'):
                            comment_info['sub_comments'] = []
                            for sub_reply in reply['replies']:
                                sub_comment = {
                                    'rpid': sub_reply.get('rpid'),
                                    'mid': sub_reply.get('mid'),
                                    'uname': sub_reply.get('member', {}).get('uname', '未知用户'),
                                    'message': sub_reply.get('content', {}).get('message', ''),
                                    'like': sub_reply.get('like', 0),
                                    'ctime': sub_reply.get('ctime', 0),
                                }
                                comment_info['sub_comments'].append(sub_comment)
                        
                        all_comments.append(comment_info)
                        new_comments_count += 1
                        mode_comments += 1
                    
                    print(f"✅ {mode_names[mode]} 第 {page} 页：获取 {len(replies_data)} 条评论（新增 {new_comments_count} 条），累计 {len(all_comments)} 条（{mode_names[mode]}: {mode_comments} 条）")
                    
                    # 如果这页没有新评论，说明可能重复或已到底
                    if new_comments_count == 0 and len(replies_data) > 0:
                        print("⚠️  本页评论都是重复的，可能已爬取完成")
                        consecutive_empty += 1
                        if consecutive_empty >= 2:
                            break
                    
                    # 检查是否还有更多（如果这一页少于20条，可能是最后一页，但继续尝试）
                    if len(replies_data) < 20:
                        consecutive_empty += 1
                        print(f"⚠️  本页评论数少于20条（{len(replies_data)}条），可能是最后一页")
                        if consecutive_empty >= 2:
                            print(f"{mode_names[mode]} 排序的评论已爬取完成")
                            break
                    
                    page += 1
                    
                    # 每10页添加一次较长的休息时间，模拟人类疲劳
                    if page % 10 == 0:
                        rest_time = random.uniform(8, 15)
                        print(f"\n💤 已爬取 {page-1} 页，休息 {rest_time:.1f} 秒（模拟休息）...\n")
                        time.sleep(rest_time)
                        
                except requests.RequestException as e:
                    if page == 1:
                        print(f"⚠️  {mode_names[mode]} 排序请求失败: {str(e)}，切换到下一个排序方式")
                        break
                    else:
                        print(f"⚠️  第 {page} 页请求失败: {str(e)}")
                        consecutive_empty += 1
                        if consecutive_empty >= max_consecutive_empty:
                            print(f"{mode_names[mode]} 排序爬取停止")
                            break
                        # 失败后等待更长时间再重试
                        retry_delay = random.uniform(5, 10)
                        print(f"等待 {retry_delay:.1f} 秒后继续...")
                        time.sleep(retry_delay)
                        page += 1
                        continue
            
            print(f"\n✅ {mode_names[mode]} 排序完成，获取 {mode_comments} 条新评论")
            
            # 两种排序方式之间休息更长时间
            if mode == modes[0] and len(modes) > 1:
                rest_between_modes = random.uniform(10, 20)
                print(f"\n💤 切换排序方式前休息 {rest_between_modes:.1f} 秒...\n")
                time.sleep(rest_between_modes)
        
        print(f"\n✅ 评论爬取完成！共获取 {len(all_comments)} 条唯一评论")
        return all_comments
    
    def get_video_download_urls(self, bvid, cid):
        """获取视频和音频下载地址"""
        url = f"{self.api_base}/x/player/playurl"
        params = {
            'bvid': bvid,
            'cid': cid,
            'qn': 112,  # 1080P高码率
            'fnval': 16,  # 获取dash格式
        }
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get('code') != 0:
                raise Exception(f"API返回错误: {data.get('message', '未知错误')}")
            
            dash = data.get('data', {}).get('dash', {})
            video_urls = []
            audio_urls = []
            
            # 获取视频流
            if 'video' in dash:
                for video in dash['video']:
                    video_urls.append({
                        'url': video.get('base_url', ''),
                        'quality': video.get('id', 0),
                        'codecs': video.get('codecs', ''),
                    })
            
            # 获取音频流
            if 'audio' in dash:
                for audio in dash['audio']:
                    audio_urls.append({
                        'url': audio.get('base_url', ''),
                        'quality': audio.get('id', 0),
                        'codecs': audio.get('codecs', ''),
                    })
            
            return {
                'video': video_urls,
                'audio': audio_urls
            }
        except requests.RequestException as e:
            raise Exception(f"请求失败: {str(e)}")
    
    def download_file(self, url, filepath, desc=""):
        """下载文件"""
        try:
            print(f"正在下载 {desc}...")
            response = self.session.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            percent = (downloaded / total_size) * 100
                            print(f"\r进度: {percent:.1f}% ({downloaded}/{total_size} bytes)", end='', flush=True)
            
            print(f"\n{desc} 下载完成: {filepath}")
            return True
        except Exception as e:
            print(f"\n下载失败: {str(e)}")
            return False
    
    def get_ffmpeg_path(self):
        """获取ffmpeg路径（优先系统，其次imageio-ffmpeg）"""
        # 先尝试系统ffmpeg
        if shutil.which('ffmpeg'):
            return 'ffmpeg'
        
        # 尝试使用imageio-ffmpeg提供的ffmpeg
        try:
            import imageio_ffmpeg
            return imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            pass
        
        return None
    
    def merge_video_audio(self, video_path, audio_path, output_path):
        """合并视频和音频"""
        if not os.path.exists(video_path) or not os.path.exists(audio_path):
            print("视频或音频文件不存在，无法合并")
            return False
        
        # 优先使用ffmpeg（速度快，不重新编码）
        ffmpeg_path = self.get_ffmpeg_path()
        if ffmpeg_path:
            try:
                print(f"\n正在合并视频和音频...")
                cmd = [
                    ffmpeg_path,
                    '-i', video_path,
                    '-i', audio_path,
                    '-c:v', 'copy',  # 视频流直接复制，不重新编码
                    '-c:a', 'copy',  # 音频流直接复制，不重新编码
                    '-y',  # 覆盖输出文件
                    output_path
                ]
                
                result = subprocess.run(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                
                if result.returncode == 0:
                    print(f"合并完成: {output_path}")
                    # 删除临时文件
                    try:
                        os.remove(video_path)
                        os.remove(audio_path)
                        print("已删除临时视频和音频文件")
                    except:
                        pass
                    return True
                else:
                    print(f"ffmpeg合并失败: {result.stderr}")
            except Exception as e:
                print(f"ffmpeg合并失败: {str(e)}")
        
        # 如果ffmpeg不可用，给出提示
        print("\n警告: 未找到ffmpeg，无法自动合并视频和音频")
        print("\n解决方案: 安装moviepy（会自动安装imageio-ffmpeg）")
        print("  pip install moviepy")
        print("\n或者手动合并:")
        print(f"  ffmpeg -i '{video_path}' -i '{audio_path}' -c copy '{output_path}'")
        print(f"\n视频文件: {video_path}")
        print(f"音频文件: {audio_path}")
        return False
    
    def crawl_video(self, video_url, download_media=False, output_dir='downloads', crawl_comments=False):
        """爬取视频信息"""
        print(f"开始爬取视频: {video_url}")
        
        # 提取BV号
        bvid = self.extract_bvid(video_url)
        print(f"BV号: {bvid}")
        
        # 获取视频信息
        print("\n正在获取视频信息...")
        video_info = self.get_video_info(bvid)
        
        title = video_info.get('title', '未知标题')
        owner = video_info.get('owner', {})
        owner_name = owner.get('name', '未知UP主')
        
        print(f"\n视频标题: {title}")
        print(f"UP主: {owner_name}")
        
        # 获取统计数据
        print("\n正在获取统计数据...")
        stats = self.get_video_stat(bvid)
        
        print("\n=== 视频统计数据 ===")
        for key, value in stats.items():
            print(f"{key}: {value:,}")
        
        # 保存统计信息到JSON
        output_path = os.path.join(output_dir, f"{bvid}_info.json")
        os.makedirs(output_dir, exist_ok=True)
        
        result = {
            'bvid': bvid,
            'title': title,
            'owner': owner_name,
            'stats': stats,
            'video_info': {
                'description': video_info.get('desc', ''),
                'duration': video_info.get('duration', 0),
                'pubdate': video_info.get('pubdate', 0),
                'tname': video_info.get('tname', ''),
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print(f"\n信息已保存到: {output_path}")
        
        # 爬取评论
        if crawl_comments:
            print("\n开始爬取评论（模拟人工操作模式）...")
            try:
                comments = self.get_comments(bvid, max_pages=200)  # 最多爬取200页
                
                # 保存评论到JSON文件
                comments_path = os.path.join(output_dir, f"{bvid}_comments.json")
                with open(comments_path, 'w', encoding='utf-8') as f:
                    json.dump(comments, f, ensure_ascii=False, indent=2)
                
                print(f"评论已保存到: {comments_path}")
                print(f"\n=== 评论统计 ===")
                print(f"总评论数: {len(comments)}")
                
                # 统计带回复的评论
                comments_with_replies = sum(1 for c in comments if c.get('sub_comments'))
                total_replies = sum(len(c.get('sub_comments', [])) for c in comments)
                print(f"带回复的评论: {comments_with_replies}")
                print(f"总回复数: {total_replies}")
                
                # 显示前几条评论
                if comments:
                    print(f"\n=== 前5条评论预览 ===")
                    for i, comment in enumerate(comments[:5], 1):
                        print(f"\n{i}. {comment['uname']}: {comment['message'][:50]}")
                        if comment.get('like', 0) > 0:
                            print(f"   点赞: {comment['like']}")
                
                result['comments'] = comments
            except Exception as e:
                print(f"⚠️  爬取评论失败: {str(e)}")
        
        # 下载视频和音频
        if download_media:
            print("\n开始下载视频和音频...")
            pages = video_info.get('pages', [])
            
            if not pages:
                print("未找到视频分P信息")
                return result
            
            # 下载第一P（通常是最主要的）
            first_page = pages[0]
            cid = first_page.get('cid', 0)
            page_title = first_page.get('part', title)
            
            print(f"\n正在获取下载地址 (分P: {page_title})...")
            download_urls = self.get_video_download_urls(bvid, cid)
            
            # 下载视频和音频
            video_path = None
            audio_path = None
            final_video_path = os.path.join(output_dir, f"{bvid}.mp4")
            
            if download_urls['video']:
                video_url = download_urls['video'][0]['url']
                video_path = os.path.join(output_dir, f"{bvid}_video_temp.mp4")
                self.download_file(video_url, video_path, "视频")
            
            if download_urls['audio']:
                audio_url = download_urls['audio'][0]['url']
                audio_path = os.path.join(output_dir, f"{bvid}_audio_temp.m4a")
                self.download_file(audio_url, audio_path, "音频")
            
            # 合并视频和音频
            if video_path and audio_path:
                if self.merge_video_audio(video_path, audio_path, final_video_path):
                    print(f"\n最终视频文件: {final_video_path}")
                else:
                    print(f"\n注意: 视频和音频文件分别保存在:")
                    if os.path.exists(video_path):
                        print(f"  视频: {video_path}")
                    if os.path.exists(audio_path):
                        print(f"  音频: {audio_path}")
        
        return result


def main():
    """主函数"""
    import sys
    
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  1. 获取视频信息: python bilibili_crawler.py <视频URL> [--download] [--comments]")
        print("  2. 发送评论: python bilibili_crawler.py <视频URL> --comment <评论内容> --cookies <Cookie字符串>")
        print("\n示例:")
        print("  python bilibili_crawler.py https://www.bilibili.com/video/BV1qU2eB6E6t --download")
        print("  python bilibili_crawler.py https://www.bilibili.com/video/BV1qU2eB6E6t --comments")
        print("  python bilibili_crawler.py https://www.bilibili.com/video/BV1qU2eB6E6t --comment '哈哈哈太好了' --cookies 'SESSDATA=xxx;bili_jct=xxx'")
        sys.exit(1)
    
    video_url = sys.argv[1]
    download_media = '--download' in sys.argv
    comment_mode = '--comment' in sys.argv
    crawl_comments = '--comments' in sys.argv
    
    # 解析Cookie（如果提供）
    cookies = None
    if '--cookies' in sys.argv:
        try:
            cookie_index = sys.argv.index('--cookies') + 1
            if cookie_index < len(sys.argv):
                cookies_str = sys.argv[cookie_index]
                cookies = {}
                for item in cookies_str.split(';'):
                    if '=' in item:
                        key, value = item.strip().split('=', 1)
                        cookies[key] = value
        except:
            print("警告: Cookie格式错误，将使用空Cookie")
    else:
        # 尝试从cookies.txt文件读取
        cookie_file = 'cookies.txt'
        if os.path.exists(cookie_file):
            try:
                cookies = {}
                with open(cookie_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if '=' in line and not line.startswith('#'):
                            key, value = line.split('=', 1)
                            cookies[key.strip()] = value.strip()
                if cookies:
                    print(f"✅ 已从 {cookie_file} 加载Cookie")
            except Exception as e:
                print(f"警告: 读取Cookie文件失败: {e}")
    
    crawler = BilibiliCrawler(cookies=cookies)
    
    try:
        if comment_mode:
            # 评论模式
            try:
                comment_index = sys.argv.index('--comment') + 1
                if comment_index >= len(sys.argv) or sys.argv[comment_index].startswith('--'):
                    raise ValueError("请提供评论内容")
                comment_text = sys.argv[comment_index]
            except:
                comment_text = "哈哈哈太好了"  # 默认评论
            
            bvid = crawler.extract_bvid(video_url)
            print(f"准备发送评论到视频: {bvid}")
            print(f"评论内容: {comment_text}\n")
            
            crawler.send_comment(bvid, comment_text)
            print("\n评论发送完成！")
        else:
            # 爬取模式
            crawler.crawl_video(video_url, download_media=download_media, crawl_comments=crawl_comments)
            print("\n爬取完成！")
    except Exception as e:
        print(f"\n错误: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()

