package sample;

import java.util.ArrayList;
import java.util.List;

public final class Main {
    public static void main(String[] args) {
        try {
            if (args.length < 2 || args.length > 33) {
                throw new IllegalArgumentException("用法：工时预算 至少一条 id:类型 工单");
            }
            int budget = Integer.parseInt(args[0]);
            List<Ticket> tickets = new ArrayList<>();
            for (int i = 1; i < args.length; i++) {
                tickets.add(Ticket.parse(args[i]));
            }
            Workshop.schedule(budget, tickets).forEach(decision -> System.out.println(
                    decision.id() + " " + decision.status() + " remaining=" + decision.remaining()));
        } catch (NumberFormatException e) {
            System.err.println("工时预算须为整数分钟");
            System.exit(2);
        } catch (IllegalArgumentException e) {
            System.err.println(e.getMessage());
            System.exit(2);
        }
    }
}
