package sample;

import java.util.ArrayDeque;
import java.util.Arrays;

final class TripPlanner {
    record Summary(int reachable, int hopsTotal, int edgeVisits) {}
    private record Walk(int[] hops, int edgeVisits) {}
    private final ShuttleNetwork network;

    TripPlanner(ShuttleNetwork network) {
        this.network = network;
    }

    int distance(int from, int to) {
        network.requireStation(from);
        if (!network.contains(to)) {
            return -1;
        }
        return walk(from).hops()[to];
    }

    Summary summary(int from) {
        network.requireStation(from);
        int reachable = 0;
        int total = 0;
        int edges = 0;
        for (int to = 0; to < network.neighbors().size(); to++) {
            Walk route = walk(from);
            if (route.hops()[to] >= 0) {
                reachable++;
                total += route.hops()[to];
            }
            edges += route.edgeVisits();
        }
        return new Summary(reachable, total, edges);
    }

    private Walk walk(int from) {
        int[] hops = new int[network.neighbors().size()];
        Arrays.fill(hops, -1);
        hops[from] = 0;
        int edges = 0;
        var queue = new ArrayDeque<Integer>();
        queue.addLast(from);
        while (!queue.isEmpty()) {
            int current = queue.removeFirst();
            for (int next : network.neighbors().get(current)) {
                edges++;
                if (hops[next] == -1) {
                    hops[next] = hops[current] + 1;
                    queue.addLast(next);
                }
            }
        }
        return new Walk(hops, edges);
    }
}
