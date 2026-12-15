def select_pv_for_pvc(pvs, pvc):
    raise NotImplementedError


def stateful_pod_dns(sts_name, ordinal, service_name, namespace):
    raise NotImplementedError


def reclaim_outcome(reclaim_policy, pvc_deleted):
    raise NotImplementedError
