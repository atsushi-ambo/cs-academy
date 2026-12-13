# At home: connect two Linux netns with veth and routing

Run this lab inside a Linux VM (or Lima/OrbStack/Multipass Linux VM on macOS):

```sh
sudo ip netns add host1
sudo ip netns add host2
sudo ip link add veth1 type veth peer name veth2
sudo ip link set veth1 netns host1
sudo ip link set veth2 netns host2

sudo ip netns exec host1 ip addr add 10.0.1.1/24 dev veth1
sudo ip netns exec host2 ip addr add 10.0.1.2/24 dev veth2
sudo ip netns exec host1 ip link set veth1 up
sudo ip netns exec host2 ip link set veth2 up

sudo ip netns exec host1 ip route
sudo ip netns exec host1 ping -c 2 10.0.1.2
```

Clean up when finished:

```sh
sudo ip netns del host1
sudo ip netns del host2
```

- [ ] Confirm `ip route` inside `host1` shows `10.0.1.0/24 dev veth1`.
- [ ] Confirm `ping -c 2 10.0.1.2` succeeds with 0% packet loss.
- [ ] Clean up both namespaces with `ip netns del`.
