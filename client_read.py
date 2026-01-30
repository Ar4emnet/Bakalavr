from time import sleep
from opcua import Client

ENDPOINT = "opc.tcp://localhost:4840/freeopcua/server/"
URI = "http://example.org"  # тот же uri, что на сервере

def find_child_by_name(parent, name: str):
    for ch in parent.get_children():
        bn = ch.get_browse_name()
        if bn.Name == name:
            return ch
    raise RuntimeError(f"Не найден узел с именем: {name}")

if __name__ == "__main__":
    client = Client(ENDPOINT)

    try:
        client.connect()
        print("[CLIENT] Connected:", ENDPOINT)

        # 1) узнаём namespace index по URI (чтобы не гадать ns=2/3/4)
        nsidx = client.get_namespace_index(URI)
        print("[CLIENT] Namespace index =", nsidx)

        # 2) находим объект PistonSimulator в Objects
        objects = client.get_objects_node()
        piston_obj = find_child_by_name(objects, "PistonSimulator")

        # 3) внутри него находим переменные
        left_node = find_child_by_name(piston_obj, "Left_bar")
        right_node = find_child_by_name(piston_obj, "Right_bar")

        print("[CLIENT] Left NodeId :", left_node.nodeid)
        print("[CLIENT] Right NodeId:", right_node.nodeid)

        # 4) читаем значения
        while True:
            left_val = left_node.get_value()
            right_val = right_node.get_value()
            print(f"[CLIENT] left={left_val:.3f}  right={right_val:.3f}")
            sleep(1)

    except KeyboardInterrupt:
        print("\n[CLIENT] Stopping...")
    finally:
        client.disconnect()
        print("[CLIENT] Disconnected.")
