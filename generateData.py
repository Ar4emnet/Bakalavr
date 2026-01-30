from random import randint
from time import sleep
from opcua import Server

class Piston():
    def __init__(self):
        self.right_bar = 1.5
        self.left_bar = 1.5
        self.max_bar = 3

    def change_bar(self, changes):
        if changes < 0:
            if (changes - self.left_bar) >= self.max_bar:
                self.right_bar = 0
                self.left_bar = 3
            else:
                self.right_bar += changes
                self.left_bar -= changes
        else:
            if (changes +self.right_bar) >= self.max_bar:
                self.right_bar = 3
                self.left_bar = 0
            else:
                self.right_bar += changes
                self.left_bar -= changes

    def __str__(self):
        return f"Left bar = {self.left_bar:.3f}, right bar = {self.right_bar:.3f}"

def generate_changes():
    res = 0
    if randint(1,2) == 1:
        res = -1 * randint(1,100) * 0.001
    else:
        res = randint(1, 100) * 0.001
    return res

if __name__ == "__main__":
    piston = Piston()
    # Setup OPC UA Server
    server = Server()

    # Set endpoint
    server.set_endpoint("opc.tcp://localhost:4840/freeopcua/server/")

    # Setup server namespace
    uri = "http://example.org"
    idx = server.register_namespace(uri)

    # Create a new object for temperature simulation
    piston_obj = server.nodes.objects.add_object(idx, "PistonSimulator")

    # Add variables to the object
    left_bar = piston_obj.add_variable(idx, "Left_bar", piston.left_bar)
    right_bar = piston_obj.add_variable(idx, "Right_bar", piston.right_bar)
    left_bar.set_writable()  # Set variable as writable
    right_bar.set_writable()

    server.start()
    print("OPC UA Server started at {}".format(server.endpoint))

    for t in range(300):
        piston.change_bar(generate_changes())
        left_bar.set_value(piston.left_bar)
        right_bar.set_value(piston.right_bar)
        print(piston, f"sec {t}")
        sleep(1)

    server.stop()