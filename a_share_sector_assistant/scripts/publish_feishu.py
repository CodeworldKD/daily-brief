#!/usr/bin/env python3
"""
飞书消息发布脚本
支持发送文本、Markdown、卡片消息到飞书
"""
import os
import sys
import json
import logging
import argparse
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class FeishuPublisher:
    """飞书消息发布器"""
    
    def __init__(self, webhook_url: str = None, app_id: str = None, app_secret: str = None):
        """
        初始化
        
        Args:
            webhook_url: 飞书 webhook URL
            app_id: 飞书应用 ID
            app_secret: 飞书应用密钥
        """
        self.webhook_url = webhook_url or os.getenv("FEISHU_WEBHOOK_URL")
        self.app_id = app_id or os.getenv("FEISHU_APP_ID")
        self.app_secret = app_secret or os.getenv("FEISHU_APP_SECRET")
        
        if not self.webhook_url:
            raise ValueError("缺少飞书 webhook URL，请设置 FEISHU_WEBHOOK_URL 环境变量")
    
    def _send_request(self, payload: Dict) -> Dict:
        """
        发送 HTTP 请求到飞书
        
        Args:
            payload: 消息载荷
            
        Returns:
            飞书 API 响应
        """
        import urllib.request
        import urllib.error
        
        headers = {
            'Content-Type': 'application/json; charset=utf-8'
        }
        
        data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        
        try:
            req = urllib.request.Request(
                self.webhook_url,
                data=data,
                headers=headers,
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                
                if result.get('code') != 0:
                    raise Exception(f"飞书 API 错误: {result.get('msg')}")
                
                logger.info(f"✅ 消息发送成功: {result.get('data', {}).get('message_id', 'N/A')}")
                return result
                
        except urllib.error.URLError as e:
            logger.error(f"❌ 网络错误: {e}")
            raise
        except Exception as e:
            logger.error(f"❌ 发送失败: {e}")
            raise
    
    def send_text(self, text: str, at_all: bool = False, at_user_ids: List[str] = None) -> Dict:
        """
        发送文本消息
        
        Args:
            text: 消息内容
            at_all: 是否 @所有人
            at_user_ids: @特定用户列表
            
        Returns:
            API 响应
        """
        content = {"text": text}
        
        # 处理 @
        mentions = []
        if at_all:
            mentions.append({"tag": "at", "content": "", "target": "all"})
        if at_user_ids:
            for user_id in at_user_ids:
                mentions.append({"tag": "at", "content": "", "target": user_id})
        
        if mentions:
            content["mentions"] = mentions
        
        payload = {
            "msg_type": "text",
            "content": content
        }
        
        return self._send_request(payload)
    
    def send_markdown(self, title: str, content: str, at_all: bool = False) -> Dict:
        """
        发送 Markdown 消息
        
        Args:
            title: 消息标题
            content: Markdown 内容
            at_all: 是否 @所有人
            
        Returns:
            API 响应
        """
        payload = {
            "msg_type": "interactive",
            "card": {
                "config": {
                    "wide_screen_mode": True
                },
                "header": {
                    "title": {
                        "tag": "plain_text",
                        "content": title
                    },
                    "template": "blue"
                },
                "elements": [
                    {
                        "tag": "div",
                        "text": {
                            "tag": "lark_md",
                            "content": content
                        }
                    }
                ]
            }
        }
        
        if at_all:
            payload["card"]["elements"].append({
                "tag": "div",
                "text": {
                    "tag": "plain_text",
                    "content": "@所有人"
                }
            })
        
        return self._send_request(payload)
    
    def send_file(self, file_path: str, file_name: str = None) -> Dict:
        """
        发送文件（需要先上传到飞书，然后发送）
        
        Args:
            file_path: 本地文件路径
            file_name: 自定义文件名
            
        Returns:
            API 响应
        """
        # TODO: 实现文件上传逻辑
        # 需要先调用飞书文件上传 API，然后发送文件 key
        logger.warning("文件发送功能待实现")
        raise NotImplementedError("文件发送功能待实现")
    
    def publish_premarket_report(self, report_path: str = None) -> Dict:
        """
        发布盘前报告
        
        Args:
            report_path: 报告文件路径，如果不指定则自动查找今日报告
            
        Returns:
            API 响应
        """
        now = datetime.now(self.taipei_tz)
        date_str = now.strftime("%Y-%m-%d")
        
        # 如果未指定报告路径，查找今日报告
        if not report_path:
            report_path = os.path.join(self.reports_dir, f"premarket_{date_str}.md")
        
        # 检查报告是否存在
        if not os.path.exists(report_path):
            logger.error(f"❌ 报告文件不存在: {report_path}")
            raise FileNotFoundError(f"报告文件不存在: {report_path}")
        
        # 读取报告内容
        try:
            with open(report_path, 'r', encoding='utf-8') as f:
                report_content = f.read()
        except Exception as e:
            logger.error(f"❌ 读取报告失败: {e}")
            raise
        
        # 发送 Markdown 消息
        title = f"📊 盘前通报 {date_str}"
        result = self.send_markdown(title, report_content)
        
        logger.info(f"✅ 盘前报告发布成功: {report_path}")
        return result

def main():
    """主入口"""
    parser = argparse.ArgumentParser(description='飞书消息发布工具')
    parser.add_argument('--mode', choices=['text', 'markdown', 'premarket'], 
                       default='premarket', help='发送模式')
    parser.add_argument('--content', type=str, help='消息内容（text/markdown 模式）')
    parser.add_argument('--title', type=str, default='消息通知', help='消息标题')
    parser.add_argument('--report-path', type=str, help='盘前报告文件路径')
    parser.add_argument('--at-all', action='store_true', help='@所有人')
    
    args = parser.parse_args()
    
    try:
        # 初始化发布器
        publisher = FeishuPublisher()
        
        if args.mode == 'text':
            if not args.content:
                logger.error("❌ text 模式需要 --content 参数")
                return 1
            result = publisher.send_text(args.content, at_all=args.at_all)
            
        elif args.mode == 'markdown':
            if not args.content:
                logger.error("❌ markdown 模式需要 --content 参数")
                return 1
            result = publisher.send_markdown(args.title, args.content, at_all=args.at_all)
            
        elif args.mode == 'premarket':
            result = publisher.publish_premarket_report(args.report_path)
        
        logger.info(f"✅ 消息发送成功")
        return 0
        
    except Exception as e:
        logger.error(f"❌ 发送失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
