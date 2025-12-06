#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并已下载的视频和音频文件"""

import os
import sys
import subprocess
import shutil

def get_ffmpeg_path():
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

def merge_with_ffmpeg(video_path, audio_path, output_path):
    """使用ffmpeg合并"""
    ffmpeg_path = get_ffmpeg_path()
    if not ffmpeg_path:
        return False
    
    try:
        if ffmpeg_path != 'ffmpeg':
            print("使用imageio-ffmpeg提供的ffmpeg合并（快速，不重新编码）...")
        else:
            print("使用系统ffmpeg合并（快速，不重新编码）...")
        
        cmd = [
            ffmpeg_path,
            '-i', video_path,
            '-i', audio_path,
            '-c:v', 'copy',
            '-c:a', 'copy',
            '-y',
            output_path
        ]
        
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if result.returncode != 0:
            print(f"ffmpeg错误: {result.stderr}")
        return result.returncode == 0
    except Exception as e:
        print(f"ffmpeg执行失败: {e}")
        return False

def merge_with_moviepy(video_path, audio_path, output_path):
    """使用moviepy合并"""
    try:
        from moviepy.editor import VideoFileClip, AudioFileClip
        print("使用moviepy合并（需要重新编码，可能需要一些时间）...")
        
        video = VideoFileClip(video_path)
        audio = AudioFileClip(audio_path)
        final = video.set_audio(audio)
        final.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            verbose=False,
            logger=None
        )
        video.close()
        audio.close()
        final.close()
        return True
    except ImportError as e:
        print(f"moviepy导入失败: {e}")
        return False
    except Exception as e:
        print(f"moviepy合并失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    video_path = "downloads/BV1qU2eB6E6t_video.mp4"
    audio_path = "downloads/BV1qU2eB6E6t_audio.m4a"
    output_path = "downloads/BV1qU2eB6E6t.mp4"
    
    if not os.path.exists(video_path):
        print(f"错误: 视频文件不存在: {video_path}")
        sys.exit(1)
    
    if not os.path.exists(audio_path):
        print(f"错误: 音频文件不存在: {audio_path}")
        sys.exit(1)
    
    print(f"视频文件: {video_path}")
    print(f"音频文件: {audio_path}")
    print(f"输出文件: {output_path}\n")
    
    # 尝试使用ffmpeg
    if merge_with_ffmpeg(video_path, audio_path, output_path):
        print(f"\n✅ 合并成功！输出文件: {output_path}")
        return
    
    # 尝试使用moviepy
    print("\nffmpeg不可用，尝试使用moviepy...")
    if merge_with_moviepy(video_path, audio_path, output_path):
        print(f"\n✅ 合并成功！输出文件: {output_path}")
        return
    
    # 都不可用，给出提示
    print("\n❌ 无法合并：未找到ffmpeg或moviepy")
    print("\n解决方案1: 安装ffmpeg（推荐，速度快）")
    print("  macOS: brew install ffmpeg")
    print("  Linux: sudo apt install ffmpeg")
    print("\n解决方案2: 安装moviepy（Python库，较慢）")
    print("  pip install moviepy")
    print("\n解决方案3: 手动合并")
    print(f"  ffmpeg -i '{video_path}' -i '{audio_path}' -c copy '{output_path}'")
    sys.exit(1)

if __name__ == '__main__':
    main()

