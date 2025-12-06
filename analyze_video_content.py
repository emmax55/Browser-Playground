#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""真正的视频内容分析 - 通过语音识别分析视频实际内容"""

import json
import os
import subprocess
import shutil
import re
from bilibili_crawler import BilibiliCrawler

def extract_audio_from_video(video_path, audio_output):
    """从视频中提取音频"""
    ffmpeg_path = None
    # 尝试获取ffmpeg
    if shutil.which('ffmpeg'):
        ffmpeg_path = 'ffmpeg'
    else:
        try:
            import imageio_ffmpeg
            ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
        except:
            pass
    
    if not ffmpeg_path:
        raise Exception("需要ffmpeg来提取音频，请安装moviepy或ffmpeg")
    
    print(f"使用ffmpeg提取音频...")
    cmd = [
        ffmpeg_path,
        '-i', video_path,
        '-vn',  # 不包含视频
        '-acodec', 'pcm_s16le',  # 转换为PCM格式
        '-ar', '16000',  # 采样率16kHz（适合语音识别）
        '-ac', '1',  # 单声道
        '-y',
        audio_output
    ]
    
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode != 0:
        raise Exception(f"音频提取失败: {result.stderr.decode()}")
    
    return audio_output

def speech_to_text(audio_path, language='auto'):
    """将音频转换为文本（语音识别）"""
    # 首先尝试使用whisper（推荐）
    try:
        import whisper
        import os
        import subprocess
        import tempfile
        import shutil
        
        # 设置ffmpeg路径（如果系统没有ffmpeg，使用imageio-ffmpeg提供的）
        ffmpeg_path = None
        try:
            import imageio_ffmpeg
            ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
            
            # 方法1: 添加到PATH
            ffmpeg_dir = os.path.dirname(ffmpeg_path)
            os.environ['PATH'] = ffmpeg_dir + os.pathsep + os.environ.get('PATH', '')
            
            # 方法2: 创建临时符号链接到系统可执行路径
            temp_dir = tempfile.gettempdir()
            temp_ffmpeg = os.path.join(temp_dir, 'ffmpeg')
            if not os.path.exists(temp_ffmpeg) and os.path.exists(ffmpeg_path):
                try:
                    # 复制ffmpeg到临时目录
                    shutil.copy(ffmpeg_path, temp_ffmpeg)
                    os.chmod(temp_ffmpeg, 0o755)
                    os.environ['PATH'] = temp_dir + os.pathsep + os.environ.get('PATH', '')
                except Exception as e:
                    print(f"⚠ 无法创建临时ffmpeg链接: {e}")
            
            print(f"✓ 使用imageio-ffmpeg提供的ffmpeg: {ffmpeg_path}")
        except Exception as e:
            print(f"⚠ 无法设置ffmpeg路径: {e}")
        
        # 验证ffmpeg是否可用
        try:
            result = subprocess.run(['ffmpeg', '-version'], capture_output=True, timeout=5)
            if result.returncode == 0:
                print("✓ ffmpeg验证成功")
        except (subprocess.TimeoutExpired, FileNotFoundError):
            print("⚠ ffmpeg不可用，尝试直接使用音频文件...")
        
        print("使用Whisper进行语音识别（首次运行会下载模型，请稍候）...")
        
        # 根据音频长度选择合适的模型
        # tiny/base/small/medium/large，越大越准确但越慢
        model_size = "base"  # base模型平衡速度和准确性
        
        print(f"加载Whisper模型: {model_size}...")
        model = whisper.load_model(model_size)
        
        print("开始转录音频...")
        # 如果指定了语言，直接传入；否则让whisper自动检测
        transcribe_lang = None if language == 'auto' else language
        
        # 方法：直接加载WAV文件（不使用ffmpeg）
        # WAV文件已经是PCM格式，可以用soundfile直接读取
        try:
            import soundfile as sf
            import numpy as np
            print("使用soundfile加载音频数据...")
            audio_data, sample_rate = sf.read(audio_path)
            # 转换为单声道（如果是立体声）
            if len(audio_data.shape) > 1:
                audio_data = np.mean(audio_data, axis=1)
            # 转换为float32
            audio_data = audio_data.astype(np.float32)
            print(f"音频加载成功，长度: {len(audio_data)} 采样点，采样率: {sample_rate}Hz")
            
            print("开始转写...")
            result = model.transcribe(audio_data, language=transcribe_lang, fp16=False)
        except ImportError:
            print("soundfile未安装，尝试使用其他方法...")
            # 备选：尝试直接传文件路径（whisper可能会处理）
            result = model.transcribe(audio_path, language=transcribe_lang, fp16=False)
        
        return result['text'], result.get('segments', [])
    
    except ImportError:
        print("Whisper未安装，尝试其他方法...")
        try:
            # 备选方案：使用speech_recognition
            import speech_recognition as sr
            r = sr.Recognizer()
            
            print("使用speech_recognition进行语音识别...")
            # 需要先将音频转换为wav格式
            with sr.AudioFile(audio_path) as source:
                audio = r.record(source)
            
            # 尝试Google语音识别
            lang_code = 'en-US' if language == 'en' else ('zh-CN' if language == 'zh' else 'en-US')
            text = r.recognize_google(audio, language=lang_code)
            return text, []
            
        except ImportError:
            raise Exception(
                "需要安装语音识别库。请选择以下之一:\n"
                "  1. pip install openai-whisper (推荐，准确率高)\n"
                "  2. pip install SpeechRecognition (需要网络连接)"
            )
        except Exception as e:
            raise Exception(f"语音识别失败: {str(e)}")

def analyze_transcript(transcript, title, description):
    """分析转录文本内容"""
    transcript_lower = transcript.lower()
    
    # 提取关键知识点
    key_points = []
    
    # 物理相关知识点
    physics_keywords = {
        'kinematics': '运动学',
        'velocity': '速度',
        'acceleration': '加速度',
        'displacement': '位移',
        'position': '位置',
        'motion': '运动',
        'force': '力',
        'energy': '能量',
        'momentum': '动量',
        'kinetic': '动能',
        'potential': '势能',
        'friction': '摩擦力',
        'gravity': '重力',
        'projectile': '抛体运动',
    }
    
    # 数学相关
    math_keywords = {
        'derivative': '导数',
        'integral': '积分',
        'equation': '方程',
        'function': '函数',
        'graph': '图像',
        'slope': '斜率',
    }
    
    found_concepts = []
    for eng, chn in {**physics_keywords, **math_keywords}.items():
        if eng in transcript_lower:
            found_concepts.append(f"{chn} ({eng})")
    
    # 提取重要术语
    important_terms = []
    words = transcript.split()
    word_freq = {}
    for word in words:
        word_clean = re.sub(r'[^\w]', '', word.lower())
        if len(word_clean) > 4 and word_clean.isalpha():
            word_freq[word_clean] = word_freq.get(word_clean, 0) + 1
    
    # 找出高频术语
    for word, count in sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]:
        if count >= 2:
            important_terms.append(word)
    
    # 生成摘要（取前200个词）
    summary_words = words[:200]
    summary = ' '.join(summary_words) + '...' if len(words) > 200 else transcript
    
    # 判断难度
    difficulty = '入门'
    advanced_words = ['advanced', 'complex', 'derivative', 'integral', 'theorem', 'proof', 'hypothesis']
    intermediate_words = ['example', 'problem', 'solution', 'calculate', 'formula']
    
    if any(word in transcript_lower for word in advanced_words):
        difficulty = '高级'
    elif any(word in transcript_lower for word in intermediate_words):
        difficulty = '中级'
    
    # 判断是否适合初学者
    beginner_indicators = ['first', 'introduction', 'basic', 'chapter 1', 'start', 'begin', 'learn']
    is_beginner = any(indicator in transcript_lower for indicator in beginner_indicators)
    
    # 检测语言
    chinese_chars = len(re.findall(r'[\u4e00-\u9fa5]', transcript))
    is_bilingual = chinese_chars > 0 and len(re.findall(r'[a-zA-Z]', transcript)) > 100
    
    # 评估价值
    value_score = 0
    value_factors = []
    
    if is_beginner:
        value_score += 2
        value_factors.append("适合初学者的内容")
    
    if found_concepts:
        value_score += min(len(found_concepts), 3)
        value_factors.append(f"包含{len(found_concepts)}个关键概念")
    
    if len(transcript) > 500:
        value_score += 2
        value_factors.append("内容充实")
    
    if 'example' in transcript_lower or 'exercise' in transcript_lower:
        value_score += 1
        value_factors.append("包含实例或练习")
    
    if is_bilingual:
        value_score += 1
        value_factors.append("双语内容，适合国际化学习")
    
    value_comments = {
        0: "内容较少或无法识别",
        1: "内容较少",
        2: "内容一般",
        3: "内容充实",
        4: "内容很好",
        5: "内容优秀，强烈推荐"
    }
    
    value_comment = value_comments.get(min(value_score, 5), "需要进一步评估")
    
    suitable_for = []
    if is_beginner:
        suitable_for.append("初学者")
    if found_concepts:
        suitable_for.append(f"需要学习{found_concepts[0].split('(')[0]}的学生")
    if 'english' in title.lower() or is_bilingual:
        suitable_for.append("想通过英语学习的学生")
    if difficulty == '入门':
        suitable_for.append("刚开始学习该主题的学生")
    
    return {
        'transcript': transcript,
        'summary': summary,
        'key_concepts': found_concepts[:15],
        'important_terms': important_terms[:10],
        'difficulty': difficulty,
        'is_beginner': is_beginner,
        'is_bilingual': is_bilingual,
        'word_count': len(words),
        'char_count': len(transcript),
        'suitable_for': suitable_for if suitable_for else ["对主题感兴趣的学习者"],
        'value_score': value_score,
        'value_comment': value_comment,
        'value_factors': value_factors
    }

def analyze_video_content(bvid, video_url, skip_download=False):
    """分析视频实际内容"""
    print("="*70)
    print("🎬 开始真正的视频内容分析")
    print("="*70)
    
    video_path = f'downloads/{bvid}.mp4'
    audio_path = f'downloads/{bvid}_audio.wav'
    
    # 1. 下载视频（如果不存在且未跳过）
    if not skip_download and not os.path.exists(video_path):
        print("\n【步骤1】下载视频...")
        crawler = BilibiliCrawler()
        
        # 先获取基本信息
        video_info = crawler.get_video_info(bvid)
        title = video_info.get('title', '')
        description = video_info.get('desc', '')
        
        # 下载视频
        result = crawler.crawl_video(video_url, download_media=True)
        
        if not os.path.exists(video_path):
            raise Exception("视频下载失败")
        
        print(f"✅ 视频下载完成: {video_path}")
    elif os.path.exists(video_path):
        print(f"\n✅ 发现已下载的视频: {video_path}")
        crawler = BilibiliCrawler()
        video_info = crawler.get_video_info(bvid)
        title = video_info.get('title', '')
        description = video_info.get('desc', '')
    else:
        raise Exception(f"视频文件不存在: {video_path}，请先下载")
    
    # 检测语言
    title_lower = title.lower()
    if any(keyword in title_lower for keyword in ['english', 'physics', 'chapter', 'conceptual']):
        language = 'en'
        print(f"检测到英语内容")
    else:
        language = 'zh'
        print(f"检测到中文内容")
    
    # 2. 提取音频（如果不存在）
    if not os.path.exists(audio_path):
        print("\n【步骤2】提取音频...")
        try:
            extract_audio_from_video(video_path, audio_path)
            print(f"✅ 音频提取完成: {audio_path}")
        except Exception as e:
            print(f"❌ 音频提取失败: {str(e)}")
            return None
    else:
        print(f"\n✅ 发现已提取的音频: {audio_path}")
    
    # 3. 语音识别
    print("\n【步骤3】进行语音识别（这可能需要一些时间，请耐心等待）...")
    transcript_file = f'downloads/{bvid}_transcript.txt'
    
    if os.path.exists(transcript_file):
        print(f"✅ 发现已有转录文本: {transcript_file}")
        with open(transcript_file, 'r', encoding='utf-8') as f:
            transcript = f.read()
        segments = []
    else:
        try:
            transcript, segments = speech_to_text(audio_path, language=language)
            
            # 保存转录文本
            with open(transcript_file, 'w', encoding='utf-8') as f:
                f.write(transcript)
            print(f"✅ 语音识别完成，转录文本已保存: {transcript_file}")
            
            # 如果有分段信息，保存详细时间戳
            if segments:
                segments_file = f'downloads/{bvid}_transcript_segments.json'
                with open(segments_file, 'w', encoding='utf-8') as f:
                    json.dump(segments, f, ensure_ascii=False, indent=2)
                print(f"✅ 时间戳信息已保存: {segments_file}")
        
        except Exception as e:
            print(f"❌ 语音识别失败: {str(e)}")
            return None
    
    # 4. 分析内容
    print("\n【步骤4】分析视频内容...")
    analysis = analyze_transcript(transcript, title, description)
    
    # 5. 保存分析结果
    analysis_file = f'downloads/{bvid}_content_analysis.json'
    analysis['title'] = title
    analysis['description'] = description
    analysis['bvid'] = bvid
    
    with open(analysis_file, 'w', encoding='utf-8') as f:
        json.dump(analysis, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 内容分析已保存: {analysis_file}")
    
    # 6. 显示分析结果
    print("\n" + "="*70)
    print("📝 视频内容分析结果")
    print("="*70)
    
    print(f"\n📺 视频信息:")
    print(f"  标题: {title}")
    print(f"  转录字数: {analysis['char_count']:,} 字")
    print(f"  转录词数: {analysis['word_count']:,} 词")
    
    print(f"\n【主要内容摘要】")
    print(f"{analysis['summary']}")
    
    if analysis['key_concepts']:
        print(f"\n【关键知识点】（共{len(analysis['key_concepts'])}个）")
        for i, concept in enumerate(analysis['key_concepts'][:10], 1):
            print(f"  {i}. {concept}")
    
    if analysis['important_terms']:
        print(f"\n【重要术语】")
        print(f"  {', '.join(analysis['important_terms'][:10])}")
    
    print(f"\n【内容特点】")
    print(f"  • 难度级别: {analysis['difficulty']}")
    print(f"  • 适合初学者: {'是' if analysis['is_beginner'] else '否'}")
    print(f"  • 双语内容: {'是' if analysis['is_bilingual'] else '否'}")
    
    print(f"\n【适合人群】")
    for item in analysis['suitable_for']:
        print(f"  • {item}")
    
    print(f"\n【学习价值评估】")
    print(f"  评分: {analysis['value_score']}/10")
    for factor in analysis['value_factors']:
        print(f"  ✓ {factor}")
    print(f"  评价: {analysis['value_comment']}")
    
    print("\n" + "="*70)
    
    return analysis

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 2:
        print("使用方法: python analyze_video_content.py <BV号或URL> [--skip-download]")
        print("\n示例:")
        print("  python analyze_video_content.py BV1iSugzAEzb")
        print("  python analyze_video_content.py https://www.bilibili.com/video/BV1iSugzAEzb")
        print("\n选项:")
        print("  --skip-download: 跳过下载，使用已有的视频文件")
        sys.exit(1)
    
    input_str = sys.argv[1]
    skip_download = '--skip-download' in sys.argv
    
    # 提取BV号
    if 'BV' in input_str:
        bvid_match = re.search(r'BV[a-zA-Z0-9]+', input_str)
        bvid = bvid_match.group() if bvid_match else input_str
    else:
        bvid = input_str
    
    video_url = input_str if 'http' in input_str else f"https://www.bilibili.com/video/{bvid}"
    
    try:
        analyze_video_content(bvid, video_url, skip_download=skip_download)
    except KeyboardInterrupt:
        print("\n\n用户中断")
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()

