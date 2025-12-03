#credit: nguyenjord & jrenterial - github
import zmq, json
from datetime import datetime

def get_time(format):
    current = datetime.now()

    if format == "12":
        return current.strftime("%I:%M:%S %p") # %I: hour (12), #M: minute, %S: second, %p AM/PM (XX:XX:XX AM/PM)
    else:
        return current.strftime("%H:%M:%S") # %H: hour (24) , #M: minute, %S: second, %p AM/PM (XX:XX:XX AM/PM)
   
def main():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind("tcp://*:5556")
    print("Clock microservice running on port 5556")

    while True:
        message = socket.recv_string()
        request = json.loads(message)

        action = request.get("action", "")
        format = request.get("format", "24")

        if action == "get_time":
            current_time = get_time(format)
            response = {"status": "ok", "time": current_time}
        else:
            response = {"status": "error", "message": "Invalid action"}

        socket.send_string(json.dumps(response))

if __name__ == "__main__":
    main()