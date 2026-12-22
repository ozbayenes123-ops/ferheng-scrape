# -*- coding: utf-8 -*-
import requests, time, random, sys
BASE='https://tirsik.net/index.php'
s=requests.Session()
s.headers.update({'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36','Accept':'application/json, text/plain, */*','Referer':BASE+'/ferheng'})

def search(query):
    r=s.get(BASE+'/ferheng/search',params={'query':query,'pair':'herziman'},timeout=45)
    d=r.json()
    res=d.get('result',{})
    rr=res.get('results',{})
    n=len(rr) if isinstance(rr,list) else sum(len(v) for v in rr.values()) if isinstance(rr,dict) else 0
    return res.get('totalCount') or 0, n

# 'kirin' 6 harflik cocuklarin tc degerleri
print("== 'kirin' cocuklari (6 harf) ==", flush=True)
big6=[]
for ch in "abcdefghijklmnopqrstuvwxyzçşğüöıêîûéàèùôâ":
    q='kirin'+ch
    tc,n=search(q)
    if tc>0:
        flag=' <-- 500 ustu!' if tc>500 else ''
        print(f"  {q}: tc={tc} got={n}{flag}", flush=True)
        if tc>500:
            big6.append(q)
    time.sleep(random.uniform(1.2,1.8))
print(f"\n6 harfte tc>500 olan: {big6}", flush=True)
