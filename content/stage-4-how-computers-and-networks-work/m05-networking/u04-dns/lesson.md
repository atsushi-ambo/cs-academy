# DNS

## Why

A stable name can outlive the address of a server. DNS lets the owner change addresses while users keep the name.

## Diagram

```text
client -> resolver -> root -> referral
                   -> TLD  -> referral
                   -> zone authority -> record
client <- resolver (can cache the record)
```

The resolver sends each question. Referrals lead it towards the zone that can give the record.

## Example

```python
row = "desk.example. 60 IN A 192.0.2.40"
fields = row.split()
print(fields[3], fields[4])
```

Expected output is `A 192.0.2.40`. This sample record gives one IPv4 address.

## Common mistakes

An existing name can lack the requested record type. That is different from NXDOMAIN.
A CNAME gives another name to look up. A cached answer does not change before the resolver refreshes it.

## At work

After a move, check the record type and compare a cached reply with one from the zone's authority.
Services such as Let's Encrypt use **ACME** to automate certificates.
Its DNS challenge uses a TXT record to help prove control of a name.

## Summary

DNS has a name tree, delegated zones, and typed records. A resolver follows referrals and uses TTLs to limit cache life.

## Unit checkpoint

A name has a cached A answer but no AAAA answer. Explain what a resolver must look up. Then explain what changes when the A answer expires.

## English model answer

The cached A answer only gives an IPv4 address. If the resolver has no usable cached AAAA result, it makes a separate AAAA lookup. Once the cached A answer expires, the next A request needs a fresh A lookup too.
