"""Download pinned public model and Windows CPU runtime. Run once with Python 3.10+."""
import pathlib, urllib.request, zipfile, shutil, tempfile, os
root=pathlib.Path(__file__).resolve().parent
def download(url,path):
    req=urllib.request.Request(url,headers={'User-Agent':'CampusQA-setup'})
    with urllib.request.urlopen(req,timeout=300) as src, path.open('wb') as dst:
        shutil.copyfileobj(src,dst)
if not (root/'model.gguf').exists():
    download('https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf',root/'model.gguf.part')
    (root/'model.gguf.part').replace(root/'model.gguf')
if not (root/'runtime'/'llama-server.exe').exists():
    if os.name!='nt': raise SystemExit('Install llama.cpp for your OS and pass --server /path/to/llama-server')
    with tempfile.TemporaryDirectory() as tmp:
        archive=pathlib.Path(tmp)/'runtime.zip'
        download('https://github.com/ggml-org/llama.cpp/releases/download/b13729/llama-b13729-bin-win-cpu-x64.zip',archive)
        with zipfile.ZipFile(archive) as z:z.extractall(root/'runtime')
print('Ready. Run python assistant.py')
