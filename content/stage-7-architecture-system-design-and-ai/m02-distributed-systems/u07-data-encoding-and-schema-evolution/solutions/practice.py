def encode_varint(n):
    out = []
    while n >= 0x80:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    out.append(n)
    return out


def decode_tagged_record(wire_fields, schema):
    record = {name: default for name, default in schema.values()}
    for tag, value in wire_fields:
        if tag in schema:
            record[schema[tag][0]] = value
    return record


def resolve_avro_record(writer_schema, reader_schema, raw_values):
    written = dict(zip(writer_schema, raw_values))
    return {field: written.get(field, default) for field, default in reader_schema.items()}
