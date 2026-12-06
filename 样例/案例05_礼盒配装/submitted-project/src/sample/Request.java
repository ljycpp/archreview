package sample;

record Request(int slots) {
    static Request parse(String[] args) {
        if (args.length != 1) throw new IllegalArgumentException("需要一个槽位数");
        try {
            int slots = Integer.parseInt(args[0]);
            if (slots >= 0 && slots <= 20) return new Request(slots);
        } catch (NumberFormatException ignored) {
            // Out-of-range and non-integer values use one diagnostic.
        }
        throw new IllegalArgumentException("槽位数须为 0 到 20 的整数");
    }
}
