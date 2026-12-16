import os
import xml.etree.ElementTree as ET
import requests

# 从 GitHub 加密保险箱读取通行证
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHATXIN_ID")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

# 1. 抓取真实科技新闻头条（使用 Hacker News 官方最新热门源）
def get_real_news():
  rss_url = "https://" + "hnrss.org" + "/frontpage?count=6"
  try:
    res = requests.get(rss_url, timeout=15)
    root = ET.fromstring(res.content)
    news_list = []
    for item in root.findall("./channel/item")[:5]:
      title = item.find("title").text
      link = item.find("link").text
      news_list.append(f"- 标题: {title}\n  链接: {link}")
    return "\n".join(news_list)
  except Exception as e:
    return f"抓取新闻时遇到小问题：{e}"

# 2. 让 Groq AI 阅读真实新闻并总结成中文日报
def summarize_news(raw_news):
  url = "https://" + "api." + "groq.com" + "/openai/v1/chat/completions"
  headers = {
      "Authorization": f"Bearer {GROQ_API_KEY}",
      "Content-Type": "application/json",
  }
  prompt = f"""
以下是最新的全球科技与程序员热门新闻头条（英文）：
{raw_news}

请你作为我的私人科技情报官，完成以下任务：
1. 从中挑选最有趣的 3 条新闻，翻译成通俗易懂的中文标题，并用 1 句话总结它的核心看点。
2. 附上对应的新闻原链接，方便我点开看详情。
3. 最后附上一句给青少年开发者的每日鼓励。
整体排版清晰美观，字数控制在 350 字以内。
"""
  data = {
      "model": "openai/gpt-oss-20b",
      "messages": [
          {
              "role": "system",
              "content": "你是一个专业、风趣的科技新闻编辑，擅长提炼重点。",
          },
          {"role": "user", "content": prompt},
      ],
  }
  response = requests.post(url, headers=headers, json=data, timeout=25)
  if response.status_code == 200:
    return response.json()["choices"][0]["message"]["content"]
  else:
    return f"AI 总结出错了：{response.text}"

# 3. 发送到你的 Telegram
def send_to_telegram(message):
  url = "https://" + "api." + "telegram.org" + "/bot" + BOT_TOKEN + "/sendMessage"
  data = {
      "chat_id": CHAT_ID,
      "text": message,
      "disable_web_page_preview": True,
  }
  res = requests.post(url, json=data)
  if res.status_code == 200:
    print("✅ 真实新闻日报已成功推送！")
  else:
    print("❌ 推送失败：", res.text)

if __name__ == "__main__":
  print("🌐 正在抓取全球最新科技头条...")
  news = get_real_news()
  print("🤖 正在呼叫 AI 进行中文总结...")
  summary = summarize_news(news)
  print("📨 正在推送到 Telegram...")
  send_to_telegram(summary)
