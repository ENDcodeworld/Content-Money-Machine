"""
内容赚钱机器 - 核心引擎
自动化内容生成、改写、分发系统
"""

import random
import json
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import requests
from bs4 import BeautifulSoup


class HotTopicScraper:
    """热点话题抓取器"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def get_weibo_hot(self) -> List[Dict]:
        """抓取微博热搜"""
        try:
            url = 'https://s.weibo.com/top/summary'
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            topics = []
            for i, item in enumerate(soup.select('#pl_top_realtimehot tbody tr')[:20]):
                if i == 0:
                    continue
                try:
                    rank = item.select_one('td.ranktop')
                    title = item.select_one('td a')
                    if title:
                        topics.append({
                            'rank': rank.text if rank else str(i),
                            'title': title.text.strip(),
                            'source': 'weibo',
                            'time': datetime.now().strftime('%Y-%m-%d %H:%M')
                        })
                except:
                    continue
            return topics[:15]
        except Exception as e:
            print(f"抓取微博热搜失败: {e}")
            return []
    
    def get_zhihu_hot(self) -> List[Dict]:
        """抓取知乎热榜"""
        try:
            url = 'https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total'
            response = requests.get(url, headers=self.headers, timeout=10)
            data = response.json()
            
            topics = []
            for item in data.get('data', [])[:15]:
                topics.append({
                    'rank': item.get('detail_text', ''),
                    'title': item.get('target', {}).get('title', ''),
                    'source': 'zhihu',
                    'time': datetime.now().strftime('%Y-%m-%d %H:%M')
                })
            return topics
        except Exception as e:
            print(f"抓取知乎热榜失败: {e}")
            return []
    
    def get_baidu_hot(self) -> List[Dict]:
        """抓取百度热搜"""
        try:
            url = 'https://top.baidu.com/board?tab=realtime'
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            topics = []
            for item in soup.select('.category-wrap_iQLoo')[:15]:
                try:
                    title = item.select_one('.c-single-text-ellipsis')
                    if title:
                        topics.append({
                            'rank': len(topics) + 1,
                            'title': title.text.strip(),
                            'source': 'baidu',
                            'time': datetime.now().strftime('%Y-%m-%d %H:%M')
                        })
                except:
                    continue
            return topics
        except Exception as e:
            print(f"抓取百度热搜失败: {e}")
            return []
    
    def get_all_hot_topics(self) -> List[Dict]:
        """获取所有热点"""
        all_topics = []
        all_topics.extend(self.get_weibo_hot())
        all_topics.extend(self.get_zhihu_hot())
        all_topics.extend(self.get_baidu_hot())
        
        # 去重
        seen = set()
        unique_topics = []
        for t in all_topics:
            if t['title'] not in seen:
                seen.add(t['title'])
                unique_topics.append(t)
        
        return unique_topics[:30]


class ContentGenerator:
    """内容生成器"""
    
    # 文章模板库
    TEMPLATES = {
        'news': [
            "【热点解读】{topic}引发全网热议，背后真相令人深思...",
            "刚刚！{topic}冲上热搜，网友：太真实了",
            "深度分析：{topic}背后的逻辑，看完恍然大悟",
            "{topic}刷屏朋友圈，这几点是关键...",
        ],
        'guide': [
            "如何正确看待{topic}？专家给出这5点建议",
            "关于{topic}，你必须知道的3件事",
            "{topic}全攻略：从入门到精通",
            "手把手教你：{topic}的正确打开方式",
        ],
        'opinion': [
            "说实话，关于{topic}，我有不同看法...",
            "{topic}火了，但我想泼点冷水",
            "从另一个角度看{topic}，你会发现...",
            "为什么我说{topic}没那么简单？",
        ],
        'story': [
            "亲身经历：{topic}改变了我的人生轨迹",
            "一个{topic}引发的故事，看完泪目...",
            "关于{topic}，我想讲个真实的故事",
            "从{topic}说起：那些不为人知的真相",
        ]
    }
    
    # 文章结构模板
    ARTICLE_STRUCTURE = {
        'intro': [
            "最近，{topic}引发了广泛关注。",
            "相信很多人都注意到了，{topic}成为了热门话题。",
            "今天我们来聊聊{topic}这个话题。",
            "关于{topic}，你有什么看法？",
        ],
        'body': [
            "首先，我们需要了解{topic}的背景...",
            "从数据角度来看，{topic}呈现出明显的趋势...",
            "值得注意的是，{topic}背后的原因并不简单...",
            "有专家指出，{topic}反映了一个深层问题...",
            "与此同时，{topic}也带来了一系列影响...",
        ],
        'example': [
            "比如，有人这样描述自己的经历...",
            "举个例子，{topic}在实际生活中表现为...",
            "具体案例显示，{topic}确实产生了显著效果...",
        ],
        'conclusion': [
            "综上所述，{topic}值得我们深入思考。",
            "总的来说，{topic}既有机遇也有挑战。",
            "面对{topic}，我们需要保持理性和客观。",
            "关于{topic}，你怎么看？欢迎在评论区留言。",
        ]
    }
    
    def __init__(self):
        self.scraper = HotTopicScraper()
    
    def generate_title(self, topic: str, style: str = 'news') -> str:
        """生成标题"""
        template = random.choice(self.TEMPLATES.get(style, self.TEMPLATES['news']))
        return template.format(topic=topic)
    
    def generate_article(self, topic: str, word_count: int = 800) -> Dict:
        """生成文章"""
        # 选择风格
        style = random.choice(list(self.TEMPLATES.keys()))
        title = self.generate_title(topic, style)
        
        # 构建文章
        paragraphs = []
        
        # 开头
        intro = random.choice(self.ARTICLE_STRUCTURE['intro']).format(topic=topic)
        paragraphs.append(intro)
        
        # 正文（随机选3-5段）
        body_paras = random.sample(self.ARTICLE_STRUCTURE['body'], 
                                   min(4, len(self.ARTICLE_STRUCTURE['body'])))
        for para in body_paras:
            paragraphs.append(para.format(topic=topic))
        
        # 例子
        if random.random() > 0.3:
            example = random.choice(self.ARTICLE_STRUCTURE['example']).format(topic=topic)
            paragraphs.append(example)
        
        # 结尾
        conclusion = random.choice(self.ARTICLE_STRUCTURE['conclusion']).format(topic=topic)
        paragraphs.append(conclusion)
        
        # 添加互动引导
        paragraphs.append("\n如果觉得有帮助，别忘了点赞收藏转发！")
        paragraphs.append("关注我，每天分享更多干货内容！")
        
        content = '\n\n'.join(paragraphs)
        
        # 计算实际字数
        actual_words = len(content)
        
        return {
            'title': title,
            'content': content,
            'topic': topic,
            'style': style,
            'word_count': actual_words,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'tags': self._generate_tags(topic),
            'summary': self._generate_summary(content)
        }
    
    def _generate_tags(self, topic: str) -> List[str]:
        """生成标签"""
        common_tags = ['热点', '资讯', '干货', '推荐', '必看']
        topic_words = [w for w in topic[:10]]
        return list(set([topic[:4]] + random.sample(common_tags, 3)))
    
    def _generate_summary(self, content: str, max_length: int = 100) -> str:
        """生成摘要"""
        # 简单取前N个字符
        text = content.replace('\n', ' ')
        if len(text) > max_length:
            return text[:max_length] + '...'
        return text
    
    def batch_generate(self, topics: List[str], articles_per_topic: int = 1) -> List[Dict]:
        """批量生成"""
        articles = []
        for topic in topics:
            for _ in range(articles_per_topic):
                article = self.generate_article(topic)
                articles.append(article)
        return articles


class PlatformAdapter:
    """平台适配器 - 针对不同平台调整内容格式"""
    
    @staticmethod
    def adapt_for_wechat(article: Dict) -> Dict:
        """适配微信公众号"""
        content = article['content']
        # 添加微信样式
        content = f"# {article['title']}\n\n{content}"
        content += "\n\n---\n\n**推荐阅读：**"
        content += "\n• 点击关注，不错过每一条干货"
        content += "\n• 转发给朋友，一起涨知识"
        
        return {
            **article,
            'content': content,
            'platform': 'wechat'
        }
    
    @staticmethod
    def adapt_for_zhihu(article: Dict) -> Dict:
        """适配知乎"""
        content = article['content']
        # 知乎风格：更正式，引用更多
        content = f"## {article['title']}\n\n{content}"
        content += "\n\n---\n\n**赞同请点👍，喜欢请收藏⭐**"
        
        return {
            **article,
            'content': content,
            'platform': 'zhihu'
        }
    
    @staticmethod
    def adapt_for_xiaohongshu(article: Dict) -> Dict:
        """适配小红书"""
        # 小红书：短内容，多表情，多tag
        content = article['content'][:500]  # 限制长度
        
        # 添加表情
        emojis = ['🔥', '💯', '✨', '📌', '💡', '⭐', '❤️', '📢']
        for emoji in random.sample(emojis, 4):
            content = content.replace('. ', f'. {emoji} ', 1)
        
        # 添加hashtag
        tags = ' '.join([f'#{tag}#' for tag in article['tags']])
        content = f"{article['title']}\n\n{content}\n\n{tags}"
        
        return {
            **article,
            'content': content,
            'platform': 'xiaohongshu'
        }
    
    @staticmethod
    def adapt_for_toutiao(article: Dict) -> Dict:
        """适配今日头条"""
        content = article['content']
        # 头条：标题党，分段多
        content = content.replace('\n\n', '\n')
        content += "\n\n**你对这件事怎么看？欢迎留言讨论！**"
        
        return {
            **article,
            'content': content,
            'platform': 'toutiao'
        }


class MoneyMachine:
    """赚钱机器主控"""
    
    def __init__(self):
        self.scraper = HotTopicScraper()
        self.generator = ContentGenerator()
        self.adapter = PlatformAdapter()
        self.stats = {
            'articles_generated': 0,
            'topics_scraped': 0,
            'last_run': None
        }
    
    def run(self, topic_count: int = 10, articles_per_topic: int = 2) -> Dict:
        """
        运行赚钱机器
        
        Args:
            topic_count: 抓取热点数量
            articles_per_topic: 每个热点生成文章数
            
        Returns:
            运行结果统计
        """
        print("=" * 60)
        print("💰 内容赚钱机器启动")
        print("=" * 60)
        
        # 1. 抓取热点
        print("\n🔥 正在抓取热点话题...")
        hot_topics = self.scraper.get_all_hot_topics()
        selected_topics = hot_topics[:topic_count]
        print(f"✅ 获取 {len(selected_topics)} 个热点")
        
        # 2. 生成内容
        print(f"\n📝 正在生成内容（每个热点{articles_per_topic}篇）...")
        articles = []
        for topic_info in selected_topics:
            topic = topic_info['title']
            for i in range(articles_per_topic):
                article = self.generator.generate_article(topic)
                articles.append(article)
                print(f"  ✓ 已生成: {article['title'][:30]}...")
        
        print(f"✅ 共生成 {len(articles)} 篇文章")
        
        # 3. 适配各平台
        print("\n📱 正在适配各平台...")
        platform_contents = {
            'wechat': [],
            'zhihu': [],
            'xiaohongshu': [],
            'toutiao': []
        }
        
        for article in articles:
            platform_contents['wechat'].append(
                self.adapter.adapt_for_wechat(article)
            )
            platform_contents['zhihu'].append(
                self.adapter.adapt_for_zhihu(article)
            )
            platform_contents['xiaohongshu'].append(
                self.adapter.adapt_for_xiaohongshu(article)
            )
            platform_contents['toutiao'].append(
                self.adapter.adapt_for_toutiao(article)
            )
        
        print("✅ 已适配4个平台")
        
        # 4. 更新统计
        self.stats['articles_generated'] += len(articles)
        self.stats['topics_scraped'] += len(selected_topics)
        self.stats['last_run'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # 5. 显示收益预估
        print("\n" + "=" * 60)
        print("💵 收益预估")
        print("=" * 60)
        
        estimated_revenue = self._estimate_revenue(len(articles))
        print(f"📊 生成文章数: {len(articles)}")
        print(f"📊 覆盖平台: 4个")
        print(f"💰 预估收益: ¥{estimated_revenue['min']} - ¥{estimated_revenue['max']}")
        print(f"💡 收益来源: 广告分成 + 流量主 + 带货")
        
        print("\n" + "=" * 60)
        print("✅ 运行完成！内容已准备就绪，可以开始发布！")
        print("=" * 60)
        
        return {
            'topics': selected_topics,
            'articles': articles,
            'platform_contents': platform_contents,
            'stats': self.stats,
            'estimated_revenue': estimated_revenue
        }
    
    def _estimate_revenue(self, article_count: int) -> Dict:
        """预估收益"""
        # 假设每篇文章的收益范围
        min_per_article = 5   # 最低5元
        max_per_article = 50  # 最高50元
        
        return {
            'min': article_count * min_per_article,
            'max': article_count * max_per_article,
            'per_article': {
                'min': min_per_article,
                'max': max_per_article
            }
        }
    
    def export_articles(self, articles: List[Dict], output_dir: str = './output'):
        """导出文章到文件"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        for i, article in enumerate(articles, 1):
            filename = f"{i:03d}_{article['title'][:20]}.md"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"# {article['title']}\n\n")
                f.write(f"**话题**: {article['topic']}\n")
                f.write(f"**风格**: {article['style']}\n")
                f.write(f"**字数**: {article['word_count']}\n")
                f.write(f"**标签**: {', '.join(article['tags'])}\n")
                f.write(f"**生成时间**: {article['created_at']}\n\n")
                f.write("---\n\n")
                f.write(article['content'])
            
            print(f"  ✓ 已导出: {filename}")


# 演示
if __name__ == '__main__':
    machine = MoneyMachine()
    
    # 运行机器（抓取5个热点，每个生成2篇文章）
    result = machine.run(topic_count=5, articles_per_topic=2)
    
    # 导出文章
    print("\n💾 正在导出文章...")
    machine.export_articles(result['articles'])
    
    # 显示示例
    print("\n" + "=" * 60)
    print("📄 示例文章")
    print("=" * 60)
    if result['articles']:
        sample = result['articles'][0]
        print(f"\n标题: {sample['title']}")
        print(f"话题: {sample['topic']}")
        print(f"\n内容预览:\n{sample['content'][:300]}...")
