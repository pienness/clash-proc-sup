# Schemes live in the controller, not in Verge profiles

Named schemes and last-applied bindings are stored by the controller and re-applied when the mihomo core comes back. We do not persist process bindings by editing Verge merge or rules files: that would fight the profile editor and get clobbered by subscription updates.
