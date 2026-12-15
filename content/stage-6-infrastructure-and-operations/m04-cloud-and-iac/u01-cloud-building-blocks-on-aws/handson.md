# Explore AWS CIDR and IAM concepts locally

These optional commands run in your own terminal using Python (or the AWS CLI if you have a sandbox account). They are not graded.

## 1. Inspect a VPC CIDR and its subnets with Python

```sh
python3 -c '
import ipaddress
vpc = ipaddress.ip_network("10.0.0.0/16")
subs = list(vpc.subnets(new_prefix=24))
print("Total /24 subnets:", len(subs))
print("First two:", subs[0], subs[1])
print("AWS usable IPs in /24:", subs[0].num_addresses - 5)
'
```

## 2. Optional: check your AWS CLI identity (if configured)

```sh
aws sts get-caller-identity
```

Only run AWS CLI commands against a non-production sandbox account with least-privilege credentials.

## Check your notes
- Confirm a `/24` subnet has `256 - 5 = 251` AWS-usable IP addresses.
- List the three rules of IAM policy evaluation in order of precedence.
