# 交给系统 is not Clash DIRECT

飞连 is a separate company VPN for HPC and intranet, not a Clash node. Binding a process to it means Clash must stop capturing that process so Windows routing can send it through 飞连. Clash DIRECT still traverses the TUN stack and can leave via the ordinary NIC, missing 飞连; it cannot represent this case.
