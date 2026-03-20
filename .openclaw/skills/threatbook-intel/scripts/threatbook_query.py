#!/usr/bin/env python3
"""
微步在线威胁情报查询工具

功能：
1. 查询IP/域名/文件哈希的威胁情报
2. 查询漏洞情报
3. 资产测绘

使用方法：
    python threatbook_query.py --query 8.8.8.8 --type ip
    python threatbook_query.py --query example.com --type domain
    python threatbook_query.py --query abc123... --type hash
"""

import argparse
import sys
import os
import json
import time
from datetime import datetime

# 添加父目录到路径，以便导入shared模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shared.browser_utils import BrowserAutomation

class ThreatBookQuery:
    """微步在线威胁情报查询类"""
    
    def __init__(self):
        self.browser = BrowserAutomation()
        self.base_url = "https://x.threatbook.com/"
        self.login_url = "https://passport.threatbook.cn/login"
        
    def query(self, query_text, query_type="ip"):
        """
        查询威胁情报
        
        Args:
            query_text: 查询内容（IP/域名/哈希）
            query_type: 查询类型（ip/domain/hash）
        
        Returns:
            dict: 查询结果
        """
        print(f"[*] 查询 {query_type}: {query_text}")
        
        # 1. 访问微步在线
        print("[*] 访问微步在线...")
        self.browser.navigate(self.base_url)
        time.sleep(2)
        
        # 2. 尝试搜索
        print("[*] 尝试搜索...")
        self.browser.input_text('input[placeholder*="搜索"]', query_text)
        self.browser.submit()
        time.sleep(2)
        
        # 3. 检查是否跳转到登录页面
        current_url = self.browser.get_current_url()
        if "passport.threatbook.cn/login" in current_url:
            print("[!] 需要登录")
            return {
                "status": "need_login",
                "message": "需要登录才能查询，请使用APP扫码登录或密码登录",
                "login_url": current_url
            }
        
        # 4. 获取查询结果
        print("[*] 获取查询结果...")
        result = self.browser.get_page_content()
        
        return {
            "status": "success",
            "query": query_text,
            "type": query_type,
            "result": result
        }
    
    def login_with_wechat(self):
        """
        使用微信扫码登录（推荐）
        
        Returns:
            str: 登录二维码截图路径
        """
        print("[*] 准备微信扫码登录...")
        
        # 1. 访问登录页面（带service参数）
        login_url = "https://passport.threatbook.cn/login?service=x"
        self.browser.navigate(login_url)
        time.sleep(2)
        
        # 2. 点击微信登录图标（选择器：.wx）
        print("[*] 点击微信登录图标...")
        self.browser.click('.wx')
        time.sleep(2)
        
        # 3. 页面跳转到 /oauth 页面
        current_url = self.browser.get_current_url()
        if "/oauth" not in current_url:
            print("[-] 未跳转到微信登录页面")
            return None
        
        # 4. 点击同意隐私协议checkbox（选择器：.checkbox）
        print("[*] 点击同意隐私协议...")
        self.browser.click('.checkbox')
        time.sleep(1)
        
        # 5. 截图二维码
        screenshot_path = f"/tmp/threatbook_wechat_login_{int(time.time())}.png"
        self.browser.screenshot(screenshot_path)
        
        print(f"[*] 微信登录二维码已保存到: {screenshot_path}")
        print("[*] 请使用微信扫描二维码登录")
        
        return screenshot_path
    
    def check_login_status(self):
        """
        检查登录状态
        
        Returns:
            bool: 是否已登录
        """
        # 检查是否有"登录"按钮
        has_login_button = self.browser.check_element_exists('text=登录')
        
        # 如果有"登录"按钮，说明未登录
        return not has_login_button
    
    def login_with_app(self):
        """
        使用APP扫码登录
        
        Returns:
            str: 登录页面截图路径
        """
        print("[*] 准备APP扫码登录...")
        
        # 1. 访问登录页面
        self.browser.navigate(self.login_url)
        time.sleep(2)
        
        # 2. 选择APP登录
        self.browser.click('text=APP登录')
        time.sleep(1)
        
        # 3. 同意隐私协议
        self.browser.click('text=已阅读并同意')
        time.sleep(1)
        
        # 4. 截图
        screenshot_path = f"/tmp/threatbook_login_{int(time.time())}.png"
        self.browser.screenshot(screenshot_path)
        
        print(f"[*] 登录二维码已保存到: {screenshot_path}")
        print("[*] 请使用微步情报社区APP扫描二维码登录")
        
        return screenshot_path
    
    def login_with_password(self, username, password):
        """
        使用密码登录
        
        Args:
            username: 用户名（手机号/邮箱）
            password: 密码
        
        Returns:
            bool: 登录是否成功
        """
        print(f"[*] 使用密码登录: {username}")
        
        # 1. 访问登录页面
        self.browser.navigate(self.login_url)
        time.sleep(2)
        
        # 2. 选择密码登录
        self.browser.click('text=密码登录')
        time.sleep(1)
        
        # 3. 输入用户名和密码
        self.browser.input_text('input[placeholder="请输入手机号/邮箱"]', username)
        self.browser.input_text('input[placeholder="请输入密码"]', password)
        
        # 4. 同意隐私协议
        self.browser.click('text=已阅读并同意')
        time.sleep(1)
        
        # 5. 点击登录
        self.browser.click('button:has-text("登录")')
        time.sleep(3)
        
        # 6. 检查是否登录成功
        current_url = self.browser.get_current_url()
        if "passport.threatbook.cn/login" not in current_url:
            print("[+] 登录成功")
            return True
        else:
            print("[-] 登录失败")
            return False
    
    def close(self):
        """关闭浏览器"""
        self.browser.close()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='微步在线威胁情报查询工具')
    parser.add_argument('--query', '-q', required=True, help='查询内容（IP/域名/哈希）')
    parser.add_argument('--type', '-t', choices=['ip', 'domain', 'hash'], default='ip', help='查询类型')
    parser.add_argument('--login', choices=['wechat', 'app', 'password'], help='登录方式（推荐wechat）')
    parser.add_argument('--username', help='用户名（手机号/邮箱）')
    parser.add_argument('--password', help='密码')
    
    args = parser.parse_args()
    
    tb = ThreatBookQuery()
    
    try:
        # 如果指定了登录方式
        if args.login:
            if args.login == 'wechat':
                screenshot_path = tb.login_with_wechat()
                if screenshot_path:
                    print(f"[*] 请扫描微信二维码登录: {screenshot_path}")
                    print("[*] 登录后请重新运行查询命令")
                else:
                    print("[-] 微信登录页面加载失败")
                    sys.exit(1)
            elif args.login == 'app':
                screenshot_path = tb.login_with_app()
                print(f"[*] 请扫描二维码登录: {screenshot_path}")
                print("[*] 登录后请重新运行查询命令")
            elif args.login == 'password':
                if not args.username or not args.password:
                    print("[-] 密码登录需要提供用户名和密码")
                    sys.exit(1)
                success = tb.login_with_password(args.username, args.password)
                if not success:
                    sys.exit(1)
        else:
            # 直接查询
            result = tb.query(args.query, args.type)
            print(json.dumps(result, indent=2, ensure_ascii=False))
    finally:
        tb.close()


if __name__ == '__main__':
    main()
