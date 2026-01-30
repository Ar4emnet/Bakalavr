from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from opcua import Client
from time import sleep
import threading

ENDPOINT = "opc.tcp://localhost:4840/freeopcua/server/"
URI = "http://example.org"  # можно оставить, но тут не нужен

app = FastAPI()

state = {
    "left": 0.0,
    "right": 0.0
}

def find_child_by_name(parent, name: str):
    for ch in parent.get_children():
        if ch.get_browse_name().Name == name:
            return ch
    raise RuntimeError(f"Node not found: {name}")

def opcua_loop():
    client = None
    while True:
        try:
            client = Client(ENDPOINT)
            client.connect()
            print("[OPCUA] connected")

            objects = client.get_objects_node()
            piston = find_child_by_name(objects, "PistonSimulator")
            left_node = find_child_by_name(piston, "Left_bar")
            right_node = find_child_by_name(piston, "Right_bar")

            while True:
                try:
                    state["left"] = float(left_node.get_value())
                    state["right"] = float(right_node.get_value())
                except Exception as e:
                    # если чтение упало — выходим во внешний try, чтобы переподключиться
                    print("[OPCUA] read error:", e)
                    break

                sleep(0.2)

        except Exception as e:
            print("[OPCUA] error:", e)
            sleep(1)

        finally:
            # обязательно закрываем клиент перед новой попыткой
            try:
                if client:
                    client.disconnect()
                    print("[OPCUA] disconnected")
            except Exception:
                pass
            client = None
            sleep(0.5)

@app.on_event("startup")
def start_opcua():
    threading.Thread(target=opcua_loop, daemon=True).start()

@app.get("/piston")
def get_piston():
    return state

# 1) раздаём папку static по /static
app.mount("/static", StaticFiles(directory="static"), name="static")

# 2) главная страница / -> static/index.html
@app.get("/")
def index():
    return FileResponse("static/index.html")
