# Theater Volume Relay

Home Assistant integration. The TV (Sony Bravia, speaker output) receives volume presses over CEC.
This polls the TV volume every 100 ms while the receiver is on, turns each notch away from a baseline
into one receiver volume step, and puts the TV back to the baseline.

The TV needs IP control with a Pre-Shared Key. The key is entered in Home Assistant, never stored here.
Disable the integration to roll back.

For 90 s after the receiver turns on, a press only counts once the TV has stayed at the baseline for about a
second, and each off-baseline reading is logged. This stops a slow-starting TV from stepping the volume down.

A dropout in talking to the TV is logged when it starts and when it ends. A press made during a dropout shorter
than 10 s is still relayed.
