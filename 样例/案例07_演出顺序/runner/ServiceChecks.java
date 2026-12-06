package sample;

import java.util.List;

public final class ServiceChecks {
    public static void main(String[] args) {
        Request tied = Request.parse(new String[]{"A:9,B:9,C:9"});
        var low = new Engine(() -> 0).order(tied).stream().map(Request.Performance::team).toList();
        var high = new Engine(() -> 0.99).order(tied).stream().map(Request.Performance::team).toList();
        if (!low.equals(List.of("B","C","A")) || !high.equals(List.of("A","B","C"))) {
            throw new AssertionError("deterministic ties");
        }
        System.out.println("tie-orders: B,C,A and A,B,C");
    }
}
