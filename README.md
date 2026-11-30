# Percentage Microservice

A percentage microservice. It listens on a ZeroMQ socket, accepts requests as a single comma separated string of category and number pairs, and replies with the result. Supports adding up numbers by category (total) and finding each category's percentage of the whole (percent)

## Requirements

- Python 3.8+
- [pyzmq](https://pypi.org/project/pyzmq/)

```bash
pip install pyzmq
```

## Running the microservice

```bash
python percentage_microservice.py
```

## Protocol

The server uses a ZeroMQ **REP** socket, so clients must use a **REQ** socket and send one request at a time. 

### How to request data

Send one string formatted as `<action>,category:number,category2:number2` from a ZeroMQ REQ socket.

```python
import zmq

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5678")

socket.send_string("total,School:60,School:100,Misc:40")
```


| Request                          | What it does                                                       
|----------------------------------|-----------------------------------------------------------------
| `total,<category>:<number>,..`   | Adds up numbers for each category                                                
| `percent,<category>:<number>,..` | Gives each category's percentage                                                    
Same category can appear more than once and the numbers will be added together. 
Categories will appear in the reply in the same order they first appear in the request string.

### How to receive data
The microservice sends back exactly one string per request. The string is formatted as a separated list of `category:value` pairs. For example 'School:150, Sports:39' or `Error: <message>` if the request was invalid.
```python
reply = socket.recv_string()

if reply.startswith("error"):
    print(reply)
else:
    for piece in reply.split(","):
        category, value = piece.split(":")
        value = float(value)
        print(category, value)
```

### Reply format 
- **Total:** each category and its total, formatted as `<category>:<total>` and separated by commas
- **Percent:** each category and its total, formatted as `<category>:<percentage of total>` and separated by commas
- **Invalid input:** `Error: <message>`

### Examples

| Request | Meaning                                 | Example reply |
|-----|-----------------------------------------|---------------|
| `total,School:60,School:100,Misc:40` | add up numbers for each category        | `School:160,Misc:40`   |
| `percent,School:100,Misc:100` | find each category's share of the whole | `School:50.0,Misc:50.0`    |

### Error Examples

| Request                                     | Reply                                      | 
|---------------------------------------------|--------------------------------------------|
| `hop,School:5`                              | `Error: bad request. Please use format 'total,category:number,...' or 'percent,category:number,...'` | 
| `total`                                     | `Error: bad request. Please use format 'total,category:number,...' or 'percent,category:number,...'`              | 
| `total,School:College`                      | `Error: bad request. Please use format 'total,category:number,...' or 'percent,category:number,...'`         | 
| `percent,School:0,Misc:0` | `Error: bad request. Please use format 'total,category:number,...' or 'percent,category:number,...'` |  


## Example client

```python
import zmq

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://127.0.0.1:5558")

socket.send_string("total, School:60,School:100,Misc:40")

```
## Notes

- Percentages are rounded to one decimal place.
- Percentages cannot be calculated when every number is 0.