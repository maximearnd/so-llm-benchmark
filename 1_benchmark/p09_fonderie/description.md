# Electricity hedging for an aluminium foundry

A foundry in the Nord department consumes a large and fairly stable amount of electricity:
18 GWh over the coming quarter, give or take a few percent. The purchasing manager buys
part of that volume in advance, in forward blocks of 1 GWh at 118 EUR per MWh, and takes
the rest on the spot market, whose price over the quarter is the problem.

Spot prices in recent quarters have behaved in five recognisable ways. A calm quarter
averages 71 EUR per MWh and happens about 40% of the time. A mildly tight quarter averages
88 EUR and happens 25% of the time. A tight quarter averages 112 EUR, 20% of the time. A
cold snap with low wind pushes the average to 185 EUR, 10% of the time. And once in
twenty quarters, a plant outage somewhere on the network combined with a cold spell has
taken the quarterly average to 340 EUR.

Buying forward is not free insurance: at 118 EUR, the forward price sits above the average
spot price the foundry expects to pay, so a manager who only cares about the average bill
would hedge very little.

But the foundry's treasury cannot absorb a very bad quarter. The board has asked the
purchasing manager to protect the company against the worst quarters specifically: what
matters is the average cost of the 5% worst outcomes, not the average outcome.

How many forward blocks should the manager buy?
