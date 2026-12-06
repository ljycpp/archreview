package sample;

public final class Main {
    public static void main(String[] args) {
        try {
            if (args.length < 2 || args.length > 3) {
                throw new IllegalArgumentException("用法：站数 起点 [终点]");
            }
            var planner = new TripPlanner(ShuttleNetwork.corridor(Integer.parseInt(args[0])));
            int from = Integer.parseInt(args[1]);
            if (args.length == 3) {
                int hops = planner.distance(from, Integer.parseInt(args[2]));
                System.out.println(hops < 0 ? "NO_ROUTE" : "hops=" + hops);
            } else {
                var result = planner.summary(from);
                System.out.printf("reachable=%d hopsTotal=%d edgeVisits=%d%n",
                        result.reachable(), result.hopsTotal(), result.edgeVisits());
            }
        } catch (NumberFormatException e) {
            System.err.println("站数和站点编号须为整数");
            System.exit(2);
        } catch (IllegalArgumentException e) {
            System.err.println(e.getMessage());
            System.exit(2);
        }
    }
}
