from flask import Flask, request, Response
import grpc
import chat_pb2
import chat_pb2_grpc

app = Flask(__name__)

# Initialize the gRPC client channel globally
channel = grpc.insecure_channel('localhost:50051')
stub = chat_pb2_grpc.ChatServiceStub(channel)

HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>gRPC Direct Chat</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 700px; margin: 40px auto; padding: 20px; background: #f9f9f9; }
        #chat { height: 450px; background: white; border: 1px solid #e0e0e0; border-radius: 8px; overflow-y: auto; padding: 15px; margin-bottom: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); }
        .msg { margin-bottom: 10px; padding: 8px 12px; background: #f1f3f5; border-radius: 6px; display: inline-block; clear: both; float: left; width: fit-content; max-width: 80%; }
        .username { font-weight: 600; color: #2b8a3e; margin-right: 5px; }
        .controls { display: flex; gap: 10px; }
        input { padding: 10px; border: 1px solid #ccc; border-radius: 4px; font-size: 14px; }
        #username { width: 20%; }
        #message { width: 65%; flex-grow: 1; }
        button { padding: 10px 20px; background: #2b8a3e; color: white; border: none; border-radius: 4px; cursor: pointer; font-weight: bold; transition: background 0.2s; }
        button:hover { background: #237032; }
    </style>
</head>
<body>
    <h2>⚡ gRPC Stream Chat</h2>
    <div id="chat"></div>
    <div class="controls">
        <input type="text" id="username" placeholder="Name" value="User">
        <input type="text" id="message" placeholder="Type your message..." onkeypress="if(event.key === 'Enter') sendMessage()">
        <button onclick="sendMessage()">Send</button>
    </div>

    <script>
        // Connect to the Flask SSE endpoint which bridges to the gRPC stream
        const source = new EventSource('/stream');
        
        source.onmessage = function(event) {
            // Unpack the payload
            const separatorIndex = event.data.indexOf('|');
            const username = event.data.substring(0, separatorIndex);
            const text = event.data.substring(separatorIndex + 1);
            
            // Append to DOM efficiently
            const chat = document.getElementById('chat');
            const msgDiv = document.createElement('div');
            msgDiv.className = 'msg';
            msgDiv.innerHTML = `<span class="username">${username}</span> ${text}`;
            
            chat.appendChild(msgDiv);
            chat.appendChild(document.createElement('br'));
            chat.scrollTop = chat.scrollHeight; // Auto-scroll
        };

        function sendMessage() {
            const user = document.getElementById('username').value;
            const msgInput = document.getElementById('message');
            const msg = msgInput.value;
            
            if (!msg.trim()) return;
            
            // Send to Flask via hidden POST request
            const formData = new FormData();
            formData.append('username', user);
            formData.append('text', msg);
            
            fetch('/send', { method: 'POST', body: formData });
            msgInput.value = ''; // Clear input
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return HTML_PAGE

@app.route('/send', methods=['POST'])
def send():
    # Unary gRPC call to send the message
    username = request.form['username']
    text = request.form['text']
    stub.SendMessage(chat_pb2.Message(username=username, text=text))
    return "OK", 200

@app.route('/stream')
def stream():
    def generate():
        # Open the gRPC stream and yield incoming messages formatted for SSE
        responses = stub.ReceiveMessages(chat_pb2.Empty())
        for msg in responses:
            # We use a pipe '|' to delimit username and text for the frontend
            yield f"data: {msg.username}|{msg.text}\n\n"
            
    return Response(generate(), mimetype='text/event-stream')

if __name__ == '__main__':
    # Threaded=True is required to handle multiple simultaneous SSE connections
    app.run(port=5000, threaded=True)