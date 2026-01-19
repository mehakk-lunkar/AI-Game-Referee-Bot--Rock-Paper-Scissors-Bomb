"""
Simple web server for Rock-Paper-Scissors-Bomb game
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import webbrowser
import os

class GameHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/game':
            self.path = '/game.html'
        return super().do_GET()

def run_server(port=8000):
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    server = HTTPServer(('localhost', port), GameHandler)
    
    print(f"🎮 Rock-Paper-Scissors-Bomb Web Server")
    print(f"🌐 Open: http://localhost:{port}")
    print("Press Ctrl+C to stop")
    
    webbrowser.open(f'http://localhost:{port}')
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
        server.shutdown()

if __name__ == "__main__":
    run_server()