from __future__ import print_function
import os
import sys
import random
import subprocess
import optparse

if 'SUMO_HOME' in os.environ:
    sys.path.append(os.path.join(os.environ['SUMO_HOME'], 'tools'))
import sumolib
from sumolib.miscutils import euclidean

DUAROUTER = sumolib.checkBinary('duarouter')

def get_options():
    optParser = optparse.OptionParser()
    optParser.add_option("-n", "--net-file", dest="netfile",
                        help="define the net file (mandatory)")
    optParser.add_option("-o", "--output-trip-file", dest="tripfile",
                        default="trips.trips.xml", help="output trip filename")
    optParser.add_option("-r", "--route-file", dest="routefile",
                        help="generate route file with duarouter")
    optParser.add_option("-b", "--begin", default=0, help="begin time")
    optParser.add_option("-e", "--end", default=3600, help="end time")
    optParser.add_option("-p", "--period", type="float", default=1,
                        help="period between vehicle departures")
    optParser.add_option("--seed", type="int", default=42, help="random seed")
    optParser.add_option("-v", "--verbose", action="store_true",
                        default=False, help="verbose output")
    
    (options, args) = optParser.parse_args()
    if not options.netfile:
        optParser.print_help()
        sys.exit(1)
    return options

class RandomEdgeGenerator:
    def __init__(self, net):
        self.net = net
        self.edges = net.getEdges()
    
    def get(self):
        return random.choice(self.edges)

class RandomTripGenerator:
    def __init__(self, net):
        self.source_generator = RandomEdgeGenerator(net)
        self.sink_generator = RandomEdgeGenerator(net)
    
    def get_trip(self):
        source_edge = self.source_generator.get()
        sink_edge = self.sink_generator.get()
        return source_edge, sink_edge

def main(options):
    random.seed(options.seed)
    net = sumolib.net.readNet(options.netfile)
    trip_generator = RandomTripGenerator(net)
    
    with open(options.tripfile, 'w') as fout:
        fout.write('<routes>\n')
        
        depart = float(options.begin)
        while depart < float(options.end):
            source, sink = trip_generator.get_trip()
            fout.write(f'    <trip id="veh{depart:.0f}" depart="{depart:.2f}" '
                      f'from="{source.getID()}" to="{sink.getID()}"/>\n')
            depart += float(options.period)
        
        fout.write('</routes>\n')
    
    if options.routefile:
        args = [DUAROUTER, '-n', options.netfile, '-r', options.tripfile, 
                '--ignore-errors', '-o', options.routefile]
        if options.verbose:
            print("Calling duarouter:", " ".join(args))
        subprocess.call(args)
    
    if options.verbose:
        print(f"Generated trips between {options.begin} and {options.end} "
              f"with period {options.period}")

if __name__ == "__main__":
    main(get_options())