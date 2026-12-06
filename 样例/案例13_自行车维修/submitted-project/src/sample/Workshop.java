package sample;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

public final class Workshop {
    public record Decision(String id, String status, int remaining) {}

    public static List<Decision> schedule(int budget, List<Ticket> tickets) {
        if (budget < 0 || budget > 240 || tickets.isEmpty() || tickets.size() > 32) {
            throw new IllegalArgumentException("预约批次或工时预算超出范围");
        }
        List<Decision> result = new ArrayList<>();
        Set<String> seen = new HashSet<>();
        int remaining = budget;
        for (Ticket ticket : tickets) {
            String outcome;
            if (!seen.add(ticket.id())) {
                outcome = "DUPLICATE";
            } else if (ticket.minutes() > remaining) {
                outcome = "WAIT";
            } else {
                remaining -= ticket.minutes();
                outcome = "SCHEDULED";
            }
            result.add(new Decision(ticket.id(), outcome, remaining));
        }
        return List.copyOf(result);
    }
}
