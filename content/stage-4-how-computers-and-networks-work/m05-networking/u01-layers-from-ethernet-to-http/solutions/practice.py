def wrap_layers(payload, headers):
    wrapped = payload
    for header in headers:
        wrapped = (header, wrapped)
    return wrapped


def read_status(line):
    fields = line.split()
    if len(fields) >= 2 and fields[0] == "HTTP/1.1":
        return fields[1]
    return None


def first_failed(checks):
    layers = ["link", "IP", "TCP", "HTTP"]
    for index in range(len(layers)):
        if not checks[index]:
            return layers[index]
    return "OK"
