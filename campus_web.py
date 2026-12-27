"""Local browser interface for CampusQA."""
import argparse, json, pathlib, subprocess, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import assistant

HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CampusQA</title><style>
*{box-sizing:border-box}body{margin:0;background:#f2f5fa;color:#182840;font:16px system-ui,sans-serif}
main{max-width:850px;margin:40px auto;padding:0 20px}header{background:#172d50;color:white;padding:28px;border-radius:18px}
small{letter-spacing:.12em;color:#a8c8ff}h1{margin:8px 0;font-size:34px}p{line-height:1.55}
section,article{background:white;border:1px solid #dbe3ef;border-radius:14px;padding:20px;margin-top:16px}
textarea{width:100%;min-height:85px;border:1px solid #aabbd1;border-radius:9px;padding:12px;font:inherit}
button{background:#245dd8;color:white;border:0;border-radius:9px;padding:11px 17px;font:inherit;cursor:pointer;margin:8px 5px 0 0}
button.example{background:#e7efff;color:#204b98;font-size:14px}button:disabled{opacity:.6}
article{white-space:pre-wrap}details{margin:12px 0;color:#344864}summary{cursor:pointer;font-weight:600}
.muted{color:#536681;font-size:14px}.label{font-weight:700;color:#245dd8}#status{min-height:24px}
</style></head><body><main>
<header><small>LOCAL AI · NIELIT SYLLABUS</small><h1>CampusQA</h1><p>Ask questions about the B.Tech CSE AI/ML minor syllabus. Review the source pages with every answer.</p></header>
<section><form id="form"><label for="q"><b>Your question</b></label><p><textarea id="q" required placeholder="How many credits does the semester 8 Project and Thesis carry?"></textarea></p><button id="ask">Ask CampusQA</button></form>
<div id="examples"><button class="example">How many credits does Project and Thesis carry in semester 8?</button><button class="example">What AI tools are named in Introduction to Generative AI?</button></div>
<p id="status" class="muted">Ready. All answers are generated locally.</p></section>
<div id="answers"></div><p class="muted">Source: NIELIT public syllabus, 2026–27. AI answers can be incorrect. Check the retrieved passages.</p>
</main><script>
const q=document.querySelector('#q'), status=document.querySelector('#status'), ask=document.querySelector('#ask');
document.querySelectorAll('.example').forEach(b=>b.onclick=()=>{q.value=b.textContent;q.focus()});
document.querySelector('#form').onsubmit=async e=>{
 e.preventDefault();const question=q.value.trim();if(!question)return;
 ask.disabled=true;status.textContent='Reading the syllabus and generating an answer…';
 try{
 const res=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question})});
 const r=await res.json();if(!res.ok)throw Error(r.error||'Request failed');
 const card=document.createElement('article');
 const title=document.createElement('div');title.className='label';title.textContent=question;card.append(title);
 const answer=document.createElement('p');answer.textContent=r.answer;card.append(answer);
 const label=document.createElement('b');label.textContent='Retrieved source passages';card.append(label);
 r.passages.forEach(([p,t])=>{const d=document.createElement('details'),s=document.createElement('summary'),v=document.createElement('p');s.textContent='PDF page '+p;v.textContent=t;d.append(s,v);card.append(d)});
 const time=document.createElement('div');time.className='muted';time.textContent='Response time '+r.seconds+' s';card.append(time);
 document.querySelector('#answers').prepend(card);status.textContent='Answer ready.';
 }catch(err){status.textContent=err.message}finally{ask.disabled=false}
};
</script></body></html>"""

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--server',default=str(assistant.ROOT/'runtime'/'llama-server.exe'))
    ap.add_argument('--model',default=str(assistant.ROOT/'model.gguf'))
    ap.add_argument('--port',type=int,default=8765)
    ap.add_argument('--no-browser',action='store_true')
    a=ap.parse_args()
    retriever=assistant.Retriever()
    class Handler(BaseHTTPRequestHandler):
        def send(self,status,body,kind):
            self.send_response(status);self.send_header('Content-Type',kind);self.end_headers();self.wfile.write(body)
        def do_GET(self):
            if self.path=='/':self.send(200,HTML.encode(),'text/html; charset=utf-8')
            else:self.send(404,b'Not found','text/plain')
        def do_POST(self):
            if self.path!='/ask':self.send(404,b'Not found','text/plain');return
            try:
                length=int(self.headers.get('Content-Length','0'))
                if length>12000:raise ValueError('Question is too long')
                q=json.loads(self.rfile.read(length))['question'].strip()
                if not q or len(q)>2000:raise ValueError('Enter a question under 2,000 characters')
                result=assistant.answer(retriever,q,3)
                self.send(200,json.dumps(result).encode(),'application/json')
            except Exception as e:self.send(400,json.dumps({'error':str(e)}).encode(),'application/json')
    with (assistant.ROOT/'web-model.log').open('w',encoding='utf8') as log:
        proc=subprocess.Popen([a.server,'-m',a.model,'--host','127.0.0.1','--port','18765','-c','4096','-t','8'],stdout=log,stderr=log)
        http=None
        try:
            for _ in range(180):
                if proc.poll() is not None:raise RuntimeError('Model stopped. See web-model.log')
                try:assistant.request('/health');break
                except Exception:time.sleep(1)
            else:raise TimeoutError('Model startup timed out')
            http=ThreadingHTTPServer(('127.0.0.1',a.port),Handler)
            url=f'http://127.0.0.1:{a.port}/'
            print('CampusQA is ready at '+url,flush=True)
            if not a.no_browser:webbrowser.open(url)
            http.serve_forever()
        except KeyboardInterrupt:pass
        finally:
            if http:http.server_close()
            proc.terminate()
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:proc.kill()
if __name__=='__main__':main()
