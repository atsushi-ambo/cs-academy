# Solutions for GPU Cluster Interconnects & Storage: NVLink, InfiniBand, RoCEv2, and Parallel FS

## `nccl_bus_bandwidth`

Reject invalid inputs up front with `ValueError` (`bytes_count < 0`, `elapsed_sec <= 0`, `num_ranks < 1`, or booleans). Convert bytes to decimal GB using `1e9` to compute `algbw = (bytes_count / 1e9) / elapsed_sec`. For `num_ranks == 1`, no inter-rank traffic occurs so `busbw` is `0.0`; otherwise scale `algbw` by `2 * (num_ranks - 1) / num_ranks` and round both values to 3 decimal places.

## `classify_network_bottleneck`

Evaluate metrics strictly bottom-up from the physical layer to aggregate throughput: `not link_up` returns `"LinkDown"`, any uncorrectable FEC error or high BER returns `"OpticsOrCableDegradation"`, `pfc_pause_pct >= 5.0` returns `"CongestionOrPFCStorm"`, and `busbw_ratio < 0.8` returns `"TopologyOrRoutingBottleneck"`. Only when every check passes does it return `"Healthy"`.

## `estimate_checkpoint_io_time`

Validate that all five inputs are positive numbers (rejecting booleans with `ValueError`). Because `1e9` parameters times `bytes_per_param` divided by `1e9` bytes/GB simplifies cleanly, `total_gb = param_billions * bytes_per_param`. Cap aggregate writer speed at `storage_cap_gbps` via `min(storage_cap_gbps, writers * per_writer_gbps)`, divide `total_gb` by `effective_gbps`, and round to 2 decimal places.
