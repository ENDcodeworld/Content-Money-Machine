#!/usr/bin/env python3
"""
内容赚钱机器 - 运行入口
一键启动自动化内容生产流水线
"""

import argparse
import os
import sys
from datetime import datetime

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from content_machine import MoneyMachine
from auto_publish import AutoPublisher, RevenueTracker


def print_banner():
    """打印启动画面"""
    banner = """
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║           💰 内容赚钱机器 💰                             ║
    ║     Content Money Machine v1.0                         ║
    ║                                                          ║
    ║     自动抓取热点 → 生成内容 → 多平台分发              ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """
    print(banner)


def main():
    parser = argparse.ArgumentParser(description='内容赚钱机器 - 自动化内容生成系统')
    parser.add_argument('-t', '--topics', type=int, default=10, 
                       help='抓取热点数量 (默认: 10)')
    parser.add_argument('-a', '--articles-per-topic', type=int, default=2,
                       help='每个热点生成文章数 (默认: 2)')
    parser.add_argument('-e', '--export', action='store_true',
                       help='导出文章到文件')
    parser.add_argument('-o', '--output', type=str, default='./output',
                       help='导出目录 (默认: ./output)')
    parser.add_argument('--publish', action='store_true',
                       help='模拟发布到各平台')
    parser.add_argument('--report', action='store_true',
                       help='生成收益报告')
    
    args = parser.parse_args()
    
    # 打印启动画面
    print_banner()
    
    # 创建输出目录
    if args.export:
        os.makedirs(args.output, exist_ok=True)
    
    # 初始化赚钱机器
    print("\n🔧 正在初始化内容赚钱机器...")
    machine = MoneyMachine()
    
    # 运行内容生成
    print(f"\n🎯 运行参数:")
    print(f"  - 抓取热点数: {args.topics}")
    print(f"  - 每热点文章数: {args.articles_per_topic}")
    print(f"  - 预计生成文章: {args.topics * args.articles_per_topic}")
    
    result = machine.run(
        topic_count=args.topics,
        articles_per_topic=args.articles_per_topic
    )
    
    # 导出文章
    if args.export:
        print(f"\n💾 正在导出文章到 {args.output}...")
        machine.export_articles(result['articles'], args.output)
        
        # 按平台导出
        for platform, articles in result['platform_contents'].items():
            platform_dir = os.path.join(args.output, platform)
            os.makedirs(platform_dir, exist_ok=True)
            
            for i, article in enumerate(articles, 1):
                filename = f"{i:03d}_{article['title'][:20]}.md"
                filepath = os.path.join(platform_dir, filename)
                
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(f"# {article['title']}\n\n")
                    f.write(f"**平台**: {platform}\n")
                    f.write(f"**话题**: {article['topic']}\n\n")
                    f.write("---\n\n")
                    f.write(article['content'])
        
        print(f"✅ 文章已导出到: {os.path.abspath(args.output)}")
    
    # 模拟发布
    if args.publish:
        print("\n" + "="*60)
        publisher = AutoPublisher()
        publisher.batch_publish(result['articles'][:5])  # 只发布前5篇
    
    # 生成收益报告
    if args.report:
        print("\n" + "="*60)
        tracker = RevenueTracker()
        print(tracker.generate_report())
    
    # 完成提示
    print("\n" + "="*60)
    print("🎉 运行完成！")
    print("="*60)
    print(f"\n📊 本次生成统计:")
    print(f"  - 抓取热点: {len(result['topics'])} 个")
    print(f"  - 生成文章: {len(result['articles'])} 篇")
    print(f"  - 预估收益: ¥{result['estimated_revenue']['min']} - ¥{result['estimated_revenue']['max']}")
    
    if args.export:
        print(f"\n💾 文章已保存到: {os.path.abspath(args.output)}")
        print(f"   快去发布赚钱吧！")
    
    print("\n💡 提示:")
    print("  1. 检查生成的文章，适当人工优化")
    print("  2. 登录各平台手动发布内容")
    print("  3. 持续更新，收益会越来越高！")
    print("\n" + "="*60)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断运行")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 运行出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
