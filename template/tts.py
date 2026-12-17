import sherpa_onnx, numpy as np, soundfile as sf, json, time
d='kokoro-multi-lang-v1_0/'
cfg=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=d+'model.onnx',voices=d+'voices.bin',tokens=d+'tokens.txt',data_dir=d+'espeak-ng-data',lexicon=d+'lexicon-us-en.txt',dict_dir=d+'dict'),num_threads=1,provider='cpu'))
tts=sherpa_onnx.OfflineTts(cfg)
L=[(0,"One dollar. Always worth one dollar... right?"),
(0,"Not everywhere. In some places, money does not just fall. It melts."),
(1,"In Venezuela, one dollar now buys nine hundred thirty-eight bolivar."),
(2,"A year ago? Only two hundred sixty-two. That is a seventy-two percent collapse, in twelve months."),
(3,"Now Iran. One dollar costs over three million rial."),
(4,"A million rial? Thirty-three cents."),
(5,"Inflation. Sanctions. Lost trust. That is how a currency dies."),
(6,"Money is only as strong as the trust behind it. Follow for more money facts.")]
sr=24000;out=[];meta=[];t=0.0;t0=time.time()
out.append(np.zeros(int(.3*sr),dtype=np.float32));t=.3
for sc,txt in L:
    g=tts.generate(txt,sid=3,speed=1.12);a=np.array(g.samples,dtype=np.float32);sr=g.sample_rate
    meta.append(dict(scene=sc,text=txt,start=t,end=t+len(a)/sr));out.append(a);t+=len(a)/sr
    gap=.22;out.append(np.zeros(int(gap*sr),dtype=np.float32));t+=gap
out.append(np.zeros(int(.8*sr),dtype=np.float32));t+=.8
sf.write('voice.wav',np.concatenate(out),sr);json.dump(dict(meta=meta,total=t,sr=sr),open('meta.json','w'))
for m in meta:print(m['scene'],round(m['start'],2),round(m['end'],2))
print('total',round(t,2),'gen s',round(time.time()-t0,1))
