# Шаг 1. Создайте функцию классификации
import os
import json
import logging
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

def classify(text):
    if not isinstance(text,str) or not 1<=len(text.strip())<=200:
        raise ValueError('Текст: от 1 до 200 символов')
    text = text.lower()
    if 'ошиб' in text or 'завис' in text:
        return 'technical'
    if 'оплат' in text or 'билет' in text:
        return 'payment'
    return 'other'

# Шаг 2. Создайте обработчик HTTP
class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass
    def do_GET(self):
        start = time.perf_counter()
        route = urlparse(self.path)
        status = 200
        try:
            if route.path=='/health':
                result = {'status':'ok'}
            elif route.path=='/predict':
                text = parse_qs(route.query).get('text',[''])[0]
                result = {'category':classify(text)}
            else:
                status,result = 404,{'error':'not found'}
        except ValueError as e:
            status,result = 400,{'error':str(e)}
        body = json.dumps(result,ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        logging.info('status=%s ms=%.2f',status,
                     (time.perf_counter()-start)*1000)

# Шаг 3. Запустите сервер и проверьте
if __name__=='__main__':
    logging.basicConfig(filename=os.getenv('LOG_FILE','service.log'),
                        level=logging.INFO,format='%(message)s')
    host = os.getenv('HOST','127.0.0.1')
    port = int(os.getenv('PORT','8765'))
    print(f'Service: {host}:{port}',flush=True)
    HTTPServer((host,port),Handler).serve_forever()
