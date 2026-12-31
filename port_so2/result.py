import json,statistics as st,random,sys
import wind as w, monthly as M
E=M.monthly(); Y=M.YEARS
X,O=w.excess(); fix=[s for s in w.ST if all((s,y,'SO2') in X for y in w.PRE+w.POST)]
def series(n,ss): return [round(st.mean(x),2) if (x:=[E[s,y,m,n] for s in ss if (s,y,m,n) in E]) else None for y in Y for m in range(1,13)]
bs=[s for s in fix if w.ST[s][0]=='부산']; ic=[s for s in fix if w.ST[s][0]=='인천']
R={'stations':len(fix),'busan':len(bs),'incheon':len(ic),'so2':series('SO2',fix),'summary':{f'{n} {c or "모두"}':[z if not isinstance(z,tuple) else list(z) for z in w.summary(X,n,c)] for n in('SO2','NO2') for c in(None,'부산','인천')},
 'other_so2':[round(st.mean(O[s,y,'SO2'] for s in fix),2) for y in w.PRE+w.POST],
 'turn':{t:[round(st.mean(x[0] for k,x in M.halves(M.monthly(turn=t),'SO2').items() if k[:4]==str(y)),2) for y in Y] for t in(90,270)},
 'each':[[w.ST[s][0],w.ST[s][1],w.ST[s][2],round(st.mean(X[s,y,'SO2'] for y in w.PRE),1),round(st.mean(X[s,y,'SO2'] for y in w.POST),1)] for s in fix],
 'no2_busan_2019':round(st.mean(X[s,2019,'NO2'] for s in bs),1)}
json.dump(R,open('result.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print({k:v for k,v in R.items() if k!='so2'}); print(R['so2'][24:48], None in R['so2'])
