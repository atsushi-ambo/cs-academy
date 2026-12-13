def reverse_c_string(buf):
    end = buf.index(0)
    return buf[:end][::-1] + buf[end:]


def bounded_strcpy(src_text, buf_size):
    copied = [ord(ch) for ch in src_text[: buf_size - 1]]
    return copied + [0] * (buf_size - len(copied))
