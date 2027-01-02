def nccl_bus_bandwidth(bytes_count, elapsed_sec, num_ranks):
    """Compute NCCL AllReduce algorithm bandwidth and bus bandwidth (GB/s)."""
    if (
        isinstance(bytes_count, bool)
        or not isinstance(bytes_count, (int, float))
        or bytes_count < 0
    ):
        raise ValueError("bytes_count must be a non-negative number")
    if (
        isinstance(elapsed_sec, bool)
        or not isinstance(elapsed_sec, (int, float))
        or elapsed_sec <= 0
    ):
        raise ValueError("elapsed_sec must be a positive number")
    if isinstance(num_ranks, bool) or not isinstance(num_ranks, int) or num_ranks < 1:
        raise ValueError("num_ranks must be an integer >= 1")

    algbw = (bytes_count / 1e9) / elapsed_sec
    busbw = 0.0 if num_ranks == 1 else algbw * (2 * (num_ranks - 1) / num_ranks)
    return {
        "algbw_gbps": round(algbw, 3),
        "busbw_gbps": round(busbw, 3),
    }


def classify_network_bottleneck(metrics):
    """Classify a GPU cluster network health snapshot in exact cascade order."""
    if not metrics["link_up"]:
        return "LinkDown"
    if metrics["fec_uncorrectable"] > 0 or metrics["ber_high"]:
        return "OpticsOrCableDegradation"
    if metrics["pfc_pause_pct"] >= 5.0:
        return "CongestionOrPFCStorm"
    if metrics["busbw_ratio"] < 0.8:
        return "TopologyOrRoutingBottleneck"
    return "Healthy"


def estimate_checkpoint_io_time(param_billions, bytes_per_param, storage_cap_gbps, writers, per_writer_gbps):
    """Estimate distributed checkpoint write time in seconds."""
    values = (param_billions, bytes_per_param, storage_cap_gbps, writers, per_writer_gbps)
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("All checkpoint I/O parameters must be positive numbers")

    total_gb = param_billions * bytes_per_param
    effective_gbps = min(storage_cap_gbps, writers * per_writer_gbps)
    return round(total_gb / effective_gbps, 2)
