package sample;

final class Engine {
    private int evaluations;

    static String execute(String[] args) {
        Request request = Request.parse(args);
        if (request.slots() == 0) return "UNAVAILABLE ways=0 evaluations=0";
        Engine engine = new Engine();
        int count = engine.ways(request.slots());
        return "COUNT ways=" + count + " evaluations=" + engine.evaluations;
    }

    private int ways(int remaining) {
        evaluations++;
        if (remaining < 2) return 1;
        return ways(remaining - 1) + ways(remaining - 2);
    }
}
