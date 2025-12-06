#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""快速重新获取Cookie（如果浏览器已打开）"""

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time
import os

def quick_get_cookie():
    """快速获取Cookie（假设用户已经在浏览器中登录）"""
    print("正在启动浏览器获取最新Cookie...")
    
    chrome_options = Options()
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
    except Exception as e:
        print(f"❌ 启动浏览器失败: {e}")
        return None
    
    try:
        driver.get("https://www.bilibili.com")
        print("等待页面加载...")
        time.sleep(5)  # 等待页面加载和Cookie设置
        
        cookies = driver.get_cookies()
        sessdata = next((c for c in cookies if c['name'] == 'SESSDATA'), None)
        bili_jct = next((c for c in cookies if c['name'] == 'bili_jct'), None)
        
        if sessdata and bili_jct:
            # 保存Cookie
            cookie_file = 'cookies.txt'
            with open(cookie_file, 'w', encoding='utf-8') as f:
                f.write(f"SESSDATA={sessdata['value']}\n")
                f.write(f"bili_jct={bili_jct['value']}\n")
            
            print(f"✅ Cookie已更新到 {cookie_file}")
            print(f"   SESSDATA: {sessdata['value'][:50]}...")
            print(f"   bili_jct: {bili_jct['value']}")
            
            # 快速关闭浏览器
            driver.quit()
            return {'SESSDATA': sessdata['value'], 'bili_jct': bili_jct['value']}
        else:
            print("❌ 未找到Cookie，请确保在浏览器中已登录B站")
            print("   如果未登录，请在打开的浏览器窗口中登录")
            input("登录完成后按回车继续...")
            
            # 再次检查
            cookies = driver.get_cookies()
            sessdata = next((c for c in cookies if c['name'] == 'SESSDATA'), None)
            bili_jct = next((c for c in cookies if c['name'] == 'bili_jct'), None)
            
            if sessdata and bili_jct:
                cookie_file = 'cookies.txt'
                with open(cookie_file, 'w', encoding='utf-8') as f:
                    f.write(f"SESSDATA={sessdata['value']}\n")
                    f.write(f"bili_jct={bili_jct['value']}\n")
                print(f"✅ Cookie已保存")
                driver.quit()
                return {'SESSDATA': sessdata['value'], 'bili_jct': bili_jct['value']}
            else:
                print("❌ 仍未找到Cookie")
                driver.quit()
                return None
                
    except KeyboardInterrupt:
        print("\n\n用户中断")
        driver.quit()
        return None
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        driver.quit()
        return None

if __name__ == '__main__':
    quick_get_cookie()

