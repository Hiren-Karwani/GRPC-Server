import grpc
from concurrent import futures
import queue
import chat_pb2
import chat_pb2_grpc

class ChatService(chat_pb2_grpc.ChatServiceServicer):
    def __init__(self):
        # Keep track of all connected client queues
        self.clients = []

    def SendMessage(self, request, context):
        print(f"Server received: [{request.username}] {request.text}")
        # Broadcast the message to all connected clients
        for client_queue in self.clients:
            client_queue.put(request)
        return chat_pb2.Empty()

    def ReceiveMessages(self, request, context):
        # Create a new queue for this specific client connection
        client_queue = queue.Queue()
        self.clients.append(client_queue)
        print("New client connected to stream.")
        
        try:
            # Keep the stream open and yield messages as they enter the queue
            while context.is_active():
                msg = client_queue.get()
                yield msg
        except Exception as e:
            print(f"Stream broken: {e}")
        finally:
            self.clients.remove(client_queue)

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    chat_pb2_grpc.add_ChatServiceServicer_to_server(ChatService(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    print("🚀 gRPC Chat Server running on port 50051...")
    server.wait_for_termination()

if __name__ == '__main__':
    serve()