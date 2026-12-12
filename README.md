# Theater Volume Relay

Home Assistant integration. The TV (Sony Bravia, speaker output) receives volume presses over CEC.
This polls the TV volume every 100 ms while the receiver is on, turns each notch away from a baseline
into one receiver volume step, and puts the TV back to the baseline.

The TV needs IP control with a Pre-Shared Key. The key is entered in Home Assistant, never stored here.
Disable the integration to roll back.
