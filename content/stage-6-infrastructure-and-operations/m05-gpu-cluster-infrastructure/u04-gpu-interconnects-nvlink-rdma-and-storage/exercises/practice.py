def nccl_bus_bandwidth(bytes_count, elapsed_sec, num_ranks):
    """Compute NCCL AllReduce algorithm bandwidth and bus bandwidth (GB/s).

    Raise ValueError if bytes_count < 0, elapsed_sec <= 0, or num_ranks < 1
    (also reject booleans for numeric parameters).

    Formulas (decimal GB = 1e9 bytes):
        algbw = (bytes_count / 1e9) / elapsed_sec
        busbw = 0.0 if num_ranks == 1 else algbw * (2 * (num_ranks - 1) / num_ranks)

    Return:
        {"algbw_gbps": round(algbw, 3), "busbw_gbps": round(busbw, 3)}
    """
    raise NotImplementedError("Implement nccl_bus_bandwidth")


def classify_network_bottleneck(metrics):
    """Classify a GPU cluster network health snapshot in exact cascade order.

    metrics dict keys:
        link_up (bool)
        fec_uncorrectable (int)
        ber_high (bool)
        pfc_pause_pct (float)
        busbw_ratio (float)

    Exact cascade:
        1. not link_up -> "LinkDown"
        2. fec_uncorrectable > 0 or ber_high -> "OpticsOrCableDegradation"
        3. pfc_pause_pct >= 5.0 -> "CongestionOrPFCStorm"
        4. busbw_ratio < 0.8 -> "TopologyOrRoutingBottleneck"
        5. else -> "Healthy"
    """
    raise NotImplementedError("Implement classify_network_bottleneck")


def estimate_checkpoint_io_time(param_billions, bytes_per_param, storage_cap_gbps, writers, per_writer_gbps):
    """Estimate distributed checkpoint write time in seconds.

    Raise ValueError if any argument is <= 0 (or a boolean).

    Formulas:
        total_gb = param_billions * bytes_per_param
        effective_gbps = min(storage_cap_gbps, writers * per_writer_gbps)
        return round(total_gb / effective_gbps, 2)
    """
    raise NotImplementedError("Implement estimate_checkpoint_io_time")
