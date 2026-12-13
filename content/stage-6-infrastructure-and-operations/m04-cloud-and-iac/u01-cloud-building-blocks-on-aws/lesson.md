# Cloud building blocks on AWS

## Why
Deploying an app to the cloud means placing compute (EC2/EKS), object storage (S3), and managed databases (RDS) inside a private network with strict firewalls and access control. Understanding the core AWS primitives keeps your architecture resilient and secure.

## Core architecture layers

```text
AWS Region (e.g. ap-northeast-1)
  VPC (10.0.0.0/16)
    AZ-a: Public Subnet (10.0.1.0/24)  -> Load Balancer
          Private Subnet (10.0.2.0/24) -> App / RDS
    AZ-c: Public Subnet (10.0.3.0/24)  -> Load Balancer
          Private Subnet (10.0.4.0/24) -> App / RDS
```

- **Regions and AZs**: spread workloads across at least two Availability Zones in a Region so a single datacenter outage does not take down your app.
- **VPC and Subnets**: divide a VPC's CIDR block into public subnets (with a route to an Internet Gateway) and private subnets (no direct inbound internet access). Note that AWS reserves **5 IP addresses** in every VPC subnet (network, router, DNS, future use, broadcast).
- **Security Groups**: stateful allow-only firewalls attached to instances or load balancers.
- **IAM Policies**: start with **Implicit Deny**; an `Allow` grants access, and any matching **Explicit Deny** always wins.

## Example

```python
import ipaddress

subnet = ipaddress.ip_network("10.0.1.0/24")
print(ipaddress.ip_address("10.0.1.42") in subnet)
```

Expected output:

```text
True
```

## Common mistakes
- Opening port `22` or `5432` to `0.0.0.0/0` in a Security Group instead of restricting to a VPN CIDR or an app Security Group.
- Assuming an `Allow` statement overrides a `Deny` statement in IAM—an explicit `Deny` always takes precedence.
- Putting a database in a single Availability Zone or inside a public subnet.

## Real-world use
Place load balancers in public subnets, run app servers and RDS in private subnets across multiple AZs, restrict Security Groups to exact ports and CIDRs, and grant IAM roles only the minimum actions and resources needed.

## Model explanation
IAM starts with an implicit deny. Even if one policy statement explicitly allows `s3:GetObject`, any matching explicit `Deny` statement overrides the `Allow`, so the request is denied. Placing databases in private subnets with Security Groups that only allow traffic from the app tier adds defense in depth.

## Summary
Use multiple AZs for resilience, VPC subnets and Security Groups for network isolation, and IAM least privilege with Explicit Deny > Allow > Implicit Deny.
