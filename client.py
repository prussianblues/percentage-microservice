import zmq

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5558")

def percent_request(request):
    socket.send_string(request)
    return socket.recv_string()

print(percent_request("total, School:60,School:100,Misc:40"))
#checking for more types of category
print(percent_request("percent, School:60,Sports:45,Misc:40,Gaming:20"))
#checking negative numbers
print(percent_request("total, School:-60,School:100,Misc:40"))
