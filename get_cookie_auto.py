#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""自动打开浏览器获取B站Cookie"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os

def get_bilibili_cookies():
    """自动打开浏览器，等待用户登录，然后提取Cookie"""
    print("正在启动浏览器...")
    
    # Chrome选项
    chrome_options = Options()
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # 使用Chrome浏览器（需要有Chrome和ChromeDriver）
    try:
        driver = webdriver.Chrome(options=chrome_options)
    except Exception as e:
        print(f"❌ 启动Chrome失败: {e}")
        print("\n请确保已安装Chrome浏览器和ChromeDriver")
        print("安装方法: brew install chromedriver (macOS)")
        return None
    
    try:
        print("正在打开B站...")
        driver.get("https://www.bilibili.com")
        
        print("\n" + "="*50)
        print("请在浏览器中登录你的B站账号")
        print("登录成功后，脚本会自动提取Cookie")
        print("="*50 + "\n")
        
        # 等待页面加载
        print("等待页面加载...")
        time.sleep(3)
        
        # 检查是否已经登录（通过检查Cookie）
        max_wait = 300  # 5分钟
        start_time = time.time()
        last_check = 0
        
        while time.time() - start_time < max_wait:
            cookies = driver.get_cookies()
            sessdata = next((c for c in cookies if c['name'] == 'SESSDATA'), None)
            bili_jct = next((c for c in cookies if c['name'] == 'bili_jct'), None)
            
            if sessdata and bili_jct:
                print("\n✅ 检测到登录成功！正在提取Cookie...")
                break
            
            time.sleep(2)
            elapsed = int(time.time() - start_time)
            if elapsed >= last_check + 10:
                print(f"仍在等待登录... ({elapsed}秒)")
                last_check = elapsed
        else:
            print("\n❌ 等待超时，未检测到登录")
            print("请确保在浏览器中已登录B站账号")
            return None
        
        # 提取需要的Cookie
        cookies_dict = {}
        for cookie in cookies:
            if cookie['name'] in ['SESSDATA', 'bili_jct']:
                cookies_dict[cookie['name']] = cookie['value']
        
        if 'SESSDATA' not in cookies_dict or 'bili_jct' not in cookies_dict:
            print("❌ 未找到必要的Cookie")
            return None
        
        # 保存到文件
        cookie_file = 'cookies.txt'
        with open(cookie_file, 'w', encoding='utf-8') as f:
            f.write(f"SESSDATA={cookies_dict['SESSDATA']}\n")
            f.write(f"bili_jct={cookies_dict['bili_jct']}\n")
        
        print(f"✅ Cookie已保存到 {cookie_file}")
        print("\n提取的Cookie:")
        print(f"  SESSDATA: {cookies_dict['SESSDATA'][:50]}...")
        print(f"  bili_jct: {cookies_dict['bili_jct']}")
        
        return cookies_dict
        
    except KeyboardInterrupt:
        print("\n\n用户中断")
        return None
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return None
    finally:
        try:
            input("\n按回车键关闭浏览器...")
        except (EOFError, KeyboardInterrupt):
            print("\n自动关闭浏览器...")
        finally:
            driver.quit()

if __name__ == '__main__':
    get_bilibili_cookies()

