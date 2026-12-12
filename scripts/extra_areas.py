"""Run the same survey at two supplemental comparison points."""
import sys
from daylight import collect
from species import collect as pools
sys.argv=["survey","fremantle","royal_talbot"]
collect()
pools()
