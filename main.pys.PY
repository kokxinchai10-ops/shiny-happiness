import os
import requests

# 从 GitHub 加密保险箱读取通行证（代码里不写任何明文密码！）
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

def ask_ai():
  url = "https://" + "api." + "groq.com" + "/openai/v1/chat/completions"
  headers = {
      "Authorization": f"Bearer {GROQ_API_KEY}",
      "Content-Type": "application/json",
  }
  data = {
      "model": "openai/gpt-oss-20b",
      "messages": [
          {
              "role": "system",
              "content": (
                  "你是一个专业、幽默的科技与学习助手，擅长用简洁的中文总结知识。"
              ),
          },
          {
              "role": "user",
              "content": (
                  "请为我生成一份今天的《每日极客小知识》，包含：1."
                  " 一个有趣的编程/AI冷知识；2. 一个实用的电脑效率技巧；3."
                  " 一句鼓励青少年开发者的名言。字数控制在200字以内。"
              ),
          },
      ],
  }
  response = requests.post(url, headers=headers, json=data)
  if response.status_code == 200:
    return response.json()["choices"][0]["message"]["content"]
  else:
    return f"AI 思考出错了：{response.text}"

def send_to_telegram(message):
  url = "https://" + "api." + "telegram.org" + "/bot" + BOT_TOKEN + "/sendMessage"
  data = {"chat_id": CHAT_ID, "text": message}
  res = requests.post(url, json=data)
  if res.status_code == 200:
    print("✅ 云端推送成功！")
  else:
    print("❌ 推送失败：", res.text)

if __name__ == "__main__":
  ai_reply = ask_ai()
  send_to_telegram(ai_reply)
