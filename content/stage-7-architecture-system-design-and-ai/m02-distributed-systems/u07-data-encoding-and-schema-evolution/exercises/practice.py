def encode_varint(n):
    raise NotImplementedError


def decode_tagged_record(wire_fields, schema):
    raise NotImplementedError


def resolve_avro_record(writer_schema, reader_schema, raw_values):
    raise NotImplementedError
