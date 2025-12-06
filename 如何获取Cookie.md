# 如何获取B站Cookie用于发送评论

## 方法一：从浏览器开发者工具获取（推荐）

### Chrome/Edge浏览器：

1. **登录B站**
   - 打开 https://www.bilibili.com
   - 登录你的账号

2. **打开开发者工具**
   - 按 `F12` 或右键页面选择"检查"
   - 点击顶部菜单栏的 **"Application"**（应用）标签

3. **找到Cookies**
   - 在左侧栏展开 **"Cookies"**
   - 点击 **"https://www.bilibili.com"**

4. **复制需要的Cookie值**
   - 找到 `SESSDATA` - 复制它的值
   - 找到 `bili_jct` - 复制它的值

5. **创建Cookie文件**
   - 在项目目录下创建 `cookies.txt` 文件
   - 添加以下内容（替换为你的实际值）：
   ```
   SESSDATA=你的SESSDATA值
   bili_jct=你的bili_jct值
   ```

### 示例：
```
SESSDATA=a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
bili_jct=1234567890abcdef
```

## 方法二：使用浏览器扩展（简单）

1. 安装浏览器扩展（如：EditThisCookie、Cookie-Editor）
2. 在B站页面点击扩展图标
3. 导出Cookie，找到 `SESSDATA` 和 `bili_jct` 的值

## 注意事项

⚠️ **安全提示**：
- Cookie包含你的登录凭证，**请勿分享给他人**
- **不要**将 `cookies.txt` 提交到Git仓库
- Cookie会过期，过期后需要重新获取

## 使用Cookie发送评论

```bash
# 使用便捷脚本
python send_comment.py https://www.bilibili.com/video/BV1qU2eB6E6t "哈哈哈太好了"

# 或使用主脚本
python bilibili_crawler.py https://www.bilibili.com/video/BV1qU2eB6E6t --comment "哈哈哈太好了" --cookies "SESSDATA=xxx;bili_jct=xxx"
```

