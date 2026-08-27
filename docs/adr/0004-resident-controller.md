# The controller is a resident process

Bindings, including TUN exclusions for 交给系统, disappear when mihomo restarts unless something writes them again. The controller therefore stays running in the background and re-applies the last named scheme when the core comes up. The web UI is a panel, not the process that keeps bindings alive.
