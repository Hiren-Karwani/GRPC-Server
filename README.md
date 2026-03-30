# gRPC React Web Chat

A modern, real-time web chat application built using **gRPC**, **Flask**, and **React**. 

This project demonstrates how to bridge high-performance backend gRPC streams to a modern web frontend using Server-Sent Events (SSE) and HTTP POSTs, completely bypassing the need for WebSockets or complex Node.js/NPM build pipelines.

## ✨ Features

* **WhatsApp-Style UI/UX**: Clean, responsive design with Light and Dark modes.
* **Real-time Streaming**: Instant message delivery powered by gRPC server streaming.
* **Direct Messaging**: Private 1-on-1 chat routing built on top of a global broadcast stream.
* **Presence & Discovery**: Automatic user discovery via background heartbeat pings.
* **Read Receipts**: WhatsApp-style grey and blue double-ticks for message read status.
* **Rich Interactions**: Custom virtual emoji keyboard, unread message badges, and smooth auto-scrolling.
* **Zero-Build Frontend**: React, Babel, and Tailwind CSS are served entirely via CDN, making the app runnable from a single Python file (`app.py`).

## 🏗️ Architecture

1. **gRPC Server (`grpc_server.py`)**: A multi-threaded Python server that receives messages (Unary) and broadcasts them to all connected listeners (Server-Streaming).
2. **Flask Bridge (`app.py`)**: Acts as a middleman. It serves the HTML/JS frontend, accepts POST requests to forward messages to gRPC, and opens an SSE (`text/event-stream`) connection to stream gRPC updates down to the browser.
3. **React Frontend**: Embedded directly inside `app.py`. Manages complex local state (read receipts, dynamic active user lists, UI themes) entirely in the browser.

## 🚀 Getting Started

### Prerequisites

Ensure you have Python 3.8+ installed on your machine.

### 1. Install Dependencies

Install the required Python packages using `pip`:

```bash
pip install -r requirements.txt
(This will install Flask, grpcio, and grpcio-tools)

2. Generate Protocol Buffers (Optional)
If you modify chat.proto, you will need to re-generate the Python gRPC classes. Run the following command in the project root:

Bash
python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. chat.proto
3. Run the Application
You need to run both the gRPC server and the Flask web server simultaneously. Open two terminal windows:

Terminal 1: Start the gRPC Server

Bash
python grpc_server.py
# Expected output: 🚀 gRPC Chat Server running on port 50051...
Terminal 2: Start the Flask Web Server

Bash
python app.py
# Expected output: Running on [http://127.0.0.1:5000](http://127.0.0.1:5000)
4. Open the App
Open your web browser and navigate to:
http://127.0.0.1:5000

To test the 1-on-1 functionality, open a second browser window (or Incognito mode), connect with a different username, and start chatting!

📂 Project Structure
Plaintext
.
├── app.py               # Flask web server & embedded React/Tailwind frontend
├── chat.proto           # Protocol Buffer definitions for the gRPC service
├── chat_pb2.py          # Auto-generated gRPC message classes
├── chat_pb2_grpc.py     # Auto-generated gRPC service classes
├── grpc_server.py       # Core gRPC backend server logic
└── requirements.txt     # Python dependencies
🛠️ Built With
gRPC (Python) - High performance RPC framework

Flask - Python web microframework

React 18 - Frontend UI library (via CDN)

Tailwind CSS - Utility-first CSS framework (via CDN)