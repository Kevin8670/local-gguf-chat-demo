import os
import html
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
try:
    from llama_cpp import Llama
except ImportError:
    Llama = None

MODEL = os.environ.get('GGUF_MODEL', '')
llm = None
if Llama and MODEL and os.path.exists(MODEL):
    llm = Llama(model_path=MODEL, n_ctx=2048, verbose=False)

PAGE = '''<!doctype html><html><head><meta charset=utf-8><title>Local GGUF Chat</title></head><body><h1>Local GGUF Chat</h1><form method=post><input name=q><button>Send</button></form><pre>{reply}</pre></body></html>'''

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.reply('Type a question. Model loaded: ' + str(bool(llm)))
    def do_POST(self):
        size = int(self.headers.get('Content-Length', 0))
        q = parse_qs(self.rfile.read(size).decode()).get('q', [''])[0]
        if not q:
            self.reply('')
            return
        if llm is None:
            answer = 'No model loaded. Set GGUF_MODEL and install llama-cpp-python.'
        else:
            result = llm(q, max_tokens=256, stop=['User:'], echo=False)
            answer = result['choices'][0]['text'].strip()
        self.reply(answer)
    def reply(self, text):
        body = PAGE.format(reply=html.escape(text)).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    print('Open http://localhost:8000')
    HTTPServer(('127.0.0.1', 8000), Handler).serve_forever()