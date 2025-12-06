# B站视频信息爬虫

这是一个用于爬取B站视频信息的Python脚本，可以获取视频的点赞、投币、收藏、转发等统计数据，并可选择下载视频和音频。

## 功能特性

- ✅ 获取视频基本信息（标题、UP主、描述等）
- ✅ 获取视频统计数据（点赞、投币、收藏、转发、播放、弹幕、评论）
- ✅ 下载视频文件（MP4格式）
- ✅ 下载音频文件（M4A格式）
- ✅ 保存信息到JSON文件
- ✅ 爬取所有评论（支持多种排序方式）
- ✅ 发送评论（需要登录Cookie）
- ✅ **视频内容分析（语音识别+内容提取）**
- ✅ **视频价值评估**
- ✅ **综合视频分析报告**

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 仅获取视频信息（不下载视频/音频）

```bash
python bilibili_crawler.py https://www.bilibili.com/video/BV1qU2eB6E6t
```

### 2. 获取信息并下载视频和音频

```bash
python bilibili_crawler.py https://www.bilibili.com/video/BV1qU2eB6E6t --download
```

### 3. 爬取所有评论

```bash
python bilibili_crawler.py https://www.bilibili.com/video/BV1qU2eB6E6t --comments
```

### 4. 分析视频实际内容（语音识别）

```bash
python analyze_video_content.py https://www.bilibili.com/video/BV1iSugzAEzb
```

这将执行以下步骤：
1. 下载视频（如果不存在）
2. 提取音频
3. 使用Whisper进行语音识别
4. 分析视频内容，提取关键知识点
5. 评估学习价值

### 5. 生成综合视频分析报告

```bash
# 先获取评论和视频内容分析
python bilibili_crawler.py <URL> --comments
python analyze_video_content.py <URL>

# 然后生成综合报告
python comprehensive_video_analysis.py <URL>
```

综合报告包含：
- 视频元数据分析
- 实际内容分析（基于语音识别）
- 用户评论分析
- 综合评估与学习建议

## 输出说明

脚本会在 `downloads` 目录下生成以下文件：

### 基础信息文件
- `{BV号}_info.json`: 包含视频的所有信息（标题、UP主、统计数据等）
- `{BV号}.mp4`: 合并后的完整视频文件（包含视频和音频，如果使用 `--download` 参数）
- `{BV号}_comments.json`: 所有评论数据（如果使用 `--comments` 参数）

### 内容分析文件
- `{BV号}_transcript.txt`: 视频语音识别的完整文本
- `{BV号}_transcript_segments.json`: 带时间戳的转录分段
- `{BV号}_audio.wav`: 提取的音频文件
- `{BV号}_content_analysis.json`: 视频内容分析结果

### 价值评估文件
- `{BV号}_value_report.json`: 视频价值评估报告
- `{BV号}_comprehensive_report.json`: 综合分析报告（包含元数据、内容、评论）

## 注意事项

1. 请遵守B站的使用条款，仅用于个人学习和研究
2. 下载的视频和音频仅供个人使用，请勿用于商业用途
3. 某些视频可能需要登录才能下载，此时可能需要添加Cookie
4. 下载速度取决于网络状况和视频大小
5. **视频合并**: 脚本会自动使用 `imageio-ffmpeg`（moviepy的依赖）提供的ffmpeg来合并视频和音频。如果合并失败，请确保已安装 `moviepy` 库

## 示例输出

```
开始爬取视频: https://www.bilibili.com/video/BV1qU2eB6E6t
BV号: BV1qU2eB6E6t

正在获取视频信息...

视频标题: [视频标题]
UP主: [UP主名称]

正在获取统计数据...

=== 视频统计数据 ===
点赞: 1,234
投币: 567
收藏: 890
转发: 123
播放: 10,000
弹幕: 456
评论: 789

信息已保存到: downloads/BV1qU2eB6E6t_info.json
```

## 技术说明

- 使用B站官方API获取视频信息
- 支持多种URL格式（BV号、完整URL等）
- 自动提取BV号
- 支持下载1080P视频和音频
- 使用Whisper进行语音识别（支持中英文）
- 自动合并视频和音频流（使用imageio-ffmpeg）
- 模拟人工操作，避免被限流

## 高级功能

### 视频内容分析

`analyze_video_content.py` 可以真正分析视频的实际内容：

1. **下载视频**：自动下载视频和音频
2. **提取音频**：从视频中提取音频流
3. **语音识别**：使用OpenAI Whisper进行转写
4. **内容分析**：
   - 提取关键知识点
   - 识别重要术语
   - 评估难度级别
   - 判断是否适合初学者
   - 生成学习价值评分

### 综合视频分析

`comprehensive_video_analysis.py` 结合多个维度的分析：

- **元数据分析**：基于标题、描述、统计数据
- **内容分析**：基于实际视频内容（语音识别）
- **评论分析**：基于用户反馈
- **综合评分**：多维度加权评分
- **学习建议**：个性化学习建议

这对于评估学习视频的价值特别有用，可以在观看前了解：
- 视频实际讲什么内容
- 是否适合你的学习水平
- 内容质量和价值如何
- 其他用户的反馈如何

