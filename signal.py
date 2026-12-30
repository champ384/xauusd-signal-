import os, json, requests #
# XAUUSD Signal OANDA
TOKEN=os.environ.get("LINE_TOKEN","")
USER=os.environ.get("LINE_USER_ID","")
COLS=["close"]
for tf in ["15","30"]:
    COLS+=["EMA9|"+tf,"EMA21|"+tf,"EMA200|"+tf,"RSI|"+tf]
r=requests.post("https://scanner.tradingview.com/forex/scan",json={"symbols":{"tickers":["OANDA:XAUUSD"]},"columns":COLS},timeout=30)
d=r.json()["data"][0]["d"]
price=d[0]
try:
    state=json.load(open("state.json"))
except:
    state={}
for i,tf in enumerate(["15","30"]):
    e9,e21,e200,rsi=d[1+i*4:5+i*4]
    if e9>e21 and price>e200 and rsi>50:
        sig="BUY"
    elif e9<e21 and price<e200 and rsi<50:
        sig="SELL"
    else:
        sig="WAIT"
    print(tf,sig,price,e9,e21,e200,rsi)
    if sig in ("BUY","SELL") and state.get(tf)!=sig:
        sl=price-30 if sig=="BUY" else price+30
        tp=price+60 if sig=="BUY" else price-60
        msg=f"{'🟢' if sig=='BUY' else '🔴'} XAUUSD {sig} TF{tf}\nEntry: {price:.2f}\nSL: {sl:.2f} (3000 จุด)\nTP: {tp:.2f} (6000 จุด)\nRSI: {rsi:.1f}"
        requests.post("https://api.line.me/v2/bot/message/push",headers={"Authorization":"Bearer "+TOKEN},json={"to":USER,"messages":[{"type":"text","text":msg}]},timeout=30)
    state[tf]=sig
json.dump(state,open("state.json","w"))
