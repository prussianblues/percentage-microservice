import zmq

context = zmq.Context()
socket = context.socket(zmq.REP)
socket.bind("tcp://*:5558")
print("Percentage microservice listening on port 5558...")

while True:
    request = socket.recv_string()
    parts = [part.strip() for part in request.split(",")]
    command = parts[0]

    try:
        if command == "total" or command == "percent":

            sums = {} #each entry is category:total

            for i in range (1,len(parts)):
                # should be category:number format
                category, amount = parts[i].split(":")
                sums[category] = sums.get(category,0) +float(amount)

            if len(sums) ==0:
                raise ValueError("No label:number pairs detected")


            if command == "total":
                pieces = []
                for category, amount in sums.items():
                    pieces.append(f"{category}:{amount:g}")
                reply = ",".join(pieces)

            elif command =="percent":
                whole = sum(sums.values())

                pieces = []
                for category, amount in sums.items():
                    fraction = amount/whole
                    percent = fraction *100
                    pieces.append(f"{category}:{percent:.1f}")

                reply = ",".join(pieces)

        else: #invalid command
            reply = f"Error: Unknown command - '{command}'"

    except Exception:
        reply = "Error: bad request. Please use format 'total,category:number,...' or 'percent,category:number,...'"

    # send reply to client
    print(f"Sending reply: '{reply}'")
    socket.send_string(reply)