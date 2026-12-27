"""Page-cited local QA using a llama.cpp server and lexical retrieval."""
import argparse, json, math, os, pathlib, re, subprocess, time, urllib.request
from collections import Counter
ROOT = pathlib.Path(__file__).resolve().parent
STOP = set('a an the is are of in on to for and or by with what which how does do from this that it its be at their can'.split())
def tokens(s):
    return [w for w in re.findall(r'[a-z0-9]+', s.lower()) if w not in STOP]
class Retriever:
    def __init__(self):
        pages = json.loads((ROOT/'pages.json').read_text(encoding='utf-8'))
        self.chunks = []
        for p, text in enumerate(pages, 1):
            text = ' '.join(text.split())
            for start in range(0, len(text), 1200):
                self.chunks.append((p, text[max(0,start-180):start+1200]))
        self.counts = [Counter(tokens(t)) for _,t in self.chunks]
        self.df = Counter(w for c in self.counts for w in c)
        self.avg = sum(sum(c.values()) for c in self.counts)/len(self.counts)
    def search(self, q, k):
        terms, n = set(tokens(q)), len(self.counts)
        def score(c):
            length = sum(c.values())
            return sum(math.log(1+(n-self.df[w]+0.5)/(self.df[w]+0.5))*c[w]*2.2/(c[w]+1.2*(0.25+0.75*length/self.avg)) for w in terms if c[w])
        ranked = sorted(range(n), key=lambda i:score(self.counts[i]), reverse=True)
        return [self.chunks[i] for i in ranked[:k] if score(self.counts[i]) > 0]
def request(path, data=None):
    req = urllib.request.Request('http://127.0.0.1:18765'+path, data=None if data is None else json.dumps(data).encode(), headers={'Content-Type':'application/json'})
    with urllib.request.urlopen(req, timeout=180) as f: return json.load(f)
def answer(retriever, q, k):
    start = time.perf_counter()
    hits = retriever.search(q,k)
    context = '\n'.join(f'[p.{p}] {t}' for p,t in hits)
    prompt = ('<|im_start|>system\nAnswer only from the supplied excerpts. If absent, say NOT FOUND. Be concise. Cite factual answers as [p.N]. No guessing.<|im_end|>\n'
              f'<|im_start|>user\nExcerpts:\n{context}\nQuestion: {q}<|im_end|>\n<|im_start|>assistant\n')
    result = request('/completion', {'prompt':prompt,'n_predict':80,'temperature':0,'seed':42,'stop':['<|im_end|>']})
    return {'answer':result['content'].strip(),'pages':[p for p,_ in hits],'passages':hits,'seconds':round(time.perf_counter()-start,3)}
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--server',default=str(ROOT/'runtime'/'llama-server.exe'))
    ap.add_argument('--model',default=str(ROOT/'model.gguf'))
    ap.add_argument('--eval',action='store_true')
    ap.add_argument('--k',type=int,default=3)
    args=ap.parse_args(); retriever=Retriever()
    with (ROOT/'server.log').open('w',encoding='utf-8') as log:
        proc=subprocess.Popen([args.server,'-m',args.model,'--host','127.0.0.1','--port','18765','-c','4096','-t',str(min(8,os.cpu_count() or 4))],stdout=log,stderr=log)
        try:
            for _ in range(180):
                if proc.poll() is not None: raise RuntimeError('Server exited. See server.log')
                try: request('/health'); break
                except Exception: time.sleep(1)
            else: raise TimeoutError('Server did not start')
            if args.eval:
                questions=json.loads((ROOT/'questions.json').read_text(encoding='utf-8'))
                for k in (1,3):
                    rows=[]
                    for item in questions:
                        result=answer(retriever,item['question'],k)
                        rows.append({**item,**result})
                        print(k,item['id'],result['seconds'],result['answer'][:100],flush=True)
                        (ROOT/f'results_k{k}.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
            else:
                print('Ask about the NIELIT syllabus. Type exit to quit.')
                while True:
                    q=input('> ').strip()
                    if q.lower() in ('exit','quit'): break
                    if q:
                        r=answer(retriever,q,args.k); print(r['answer'])
                        for p,t in r['passages']: print(f'[p.{p}] {t[:350]}...')
        finally:
            proc.terminate()
            try: proc.wait(timeout=10)
            except subprocess.TimeoutExpired: proc.kill()
if __name__=='__main__': main()
