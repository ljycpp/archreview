package sample;

import java.util.List;
import java.util.stream.IntStream;

record ShuttleNetwork(List<List<Integer>> neighbors) {
    static ShuttleNetwork corridor(int total) {
        if (total < 2 || total > 128) {
            throw new IllegalArgumentException("站数须为 2 到 128");
        }
        return new ShuttleNetwork(IntStream.range(0, total)
                .mapToObj(i -> i < total - 2 ? List.of(i + 1) : List.<Integer>of())
                .toList());
    }

    boolean contains(int station) {
        return station >= 0 && station < neighbors.size();
    }

    void requireStation(int station) {
        if (!contains(station)) {
            throw new IllegalArgumentException("站点编号超出线路站表，请核对 0 到 " + (neighbors.size() - 1));
        }
    }
}
