# 快速获取Cookie步骤（图文指南）

## Chrome/Edge浏览器（最常用）

1. **登录B站**
   - 打开 https://www.bilibili.com
   - 确保你已经登录

2. **打开开发者工具**
   - 按键盘上的 `F12` 键
   - 或者：右键点击页面 → 选择"检查"（Inspect）

3. **找到Application标签**
   - 在开发者工具顶部，点击 **"Application"** 标签
   - （如果是中文界面，可能是"应用"标签）

4. **打开Cookies列表**
   - 在左侧栏找到 **"Cookies"**（或"存储"）
   - 点击展开
   - 点击 **"https://www.bilibili.com"**

5. **复制Cookie值**
   在右侧表格中，找到以下两行：
   
   | Name | Value |
   |------|-------|
   | `SESSDATA` | `很长的一串字符...` ← 复制这个 |
   | `bili_jct` | `一串字符...` ← 复制这个 |

6. **创建Cookie文件**
   - 复制完成后，告诉我这两个值，我会帮你创建文件
   - 或者手动创建 `cookies.txt` 文件，内容：
   ```
   SESSDATA=你复制的SESSDATA值
   bili_jct=你复制的bili_jct值
   ```

## 注意事项

- `SESSDATA` 通常是一串很长的字符串（包含百分号%）
- `bili_jct` 通常是较短的字符串
- 两个值都要完整复制，不要遗漏任何字符
- Cookie会过期（通常几个月），过期后需要重新获取

## 完成后

告诉我你已经获取了Cookie，我会帮你运行脚本发送评论！

