
import os, json, requests
from bs4 import BeautifulSoup

BOT_TOKEN=os.environ["BOT_TOKEN"]
CHAT_ID=os.environ["CHAT_ID"]

URL="https://www.goodreturns.in/gold-rates/coimbatore.html"
STATE_FILE="last_price.json"

def fetch():
    html=requests.get(URL,timeout=20,headers={"User-Agent":"Mozilla/5.0"}).text
    soup=BeautifulSoup(html,"html.parser")
    text=soup.get_text(" ",strip=True)
    import re
    vals=re.findall(r"22 Carat.*?₹?\s*([\d,]+).*?24 Carat.*?₹?\s*([\d,]+)",text,re.I|re.S)
    if not vals:
        raise RuntimeError("Couldn't parse gold prices.")
    return {"22K":vals[0][0],"24K":vals[0][1]}

def send(msg):
    requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                  data={"chat_id":CHAT_ID,"text":msg})

current=fetch()
last={}
try:
    last=json.load(open(STATE_FILE))
except: pass

if current!=last:
    lines=["🔔 Coimbatore Gold Price Changed",""]
    for k,v in current.items():
        old=last.get(k,"-")
        lines.append(f"{k}: ₹{v} (Prev: {old})")
    send("\n".join(lines))
    json.dump(current,open(STATE_FILE,"w"))
