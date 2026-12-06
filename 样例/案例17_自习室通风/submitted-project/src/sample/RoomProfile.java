package sample;

record RoomProfile(int openingThreshold, int closingThreshold) {
    static RoomProfile from(String name) {
        return switch (name) {
            case "quiet" -> new RoomProfile(1000, 800);
            case "active" -> new RoomProfile(1200, 900);
            default -> throw new IllegalArgumentException("档位须为 quiet 或 active");
        };
    }
}
