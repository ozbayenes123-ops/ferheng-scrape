# -*- coding: utf-8 -*-
import requests, json, sys
BASE='https://tirsik.net/index.php'
s=requests.Session()
s.headers.update({'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36','Accept':'application/json, text/plain, */*','Referer':BASE+'/ferheng'})
for params in [{'query':'kirin','pair':'herziman','offset':500},{'query':'kirin','pair':'herziman','page':2},{'query':'kirin','pair':'herziman','start':500}]:
    try:
        r=s.get(BASE+'/ferheng/search',params=params,timeout=45)
        d=r.json()
        res=d.get('result',{})
        rr=res.get('results',{})
        n=len(rr) if isinstance(rr,list) else sum(len(v) for v in rr.values()) if isinstance(rr,dict) else 0
        line=f"{params} -> {r.status_code} total: {res.get('totalCount')} results: {n}"
        print(line, flush=True)
    except Exception as e:
        print(f"{params} HATA: {type(e).__name__} {e}", flush=True)
