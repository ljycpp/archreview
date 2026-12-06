package sample;

public record Ticket(String id, String kind) {
    public Ticket {
        if (!id.matches("[a-zA-Z][a-zA-Z0-9-]{0,15}")) {
            throw new IllegalArgumentException("工单编号须以字母开头，最长 16 个字符");
        }
        if (!kind.equals("tire") && !kind.equals("brake")) {
            throw new IllegalArgumentException("工单类型须为 tire 或 brake");
        }
    }

    static Ticket parse(String arg) {
        String[] fields = arg.split(":", -1);
        if (fields.length != 2) {
            throw new IllegalArgumentException("工单格式须为 id:类型");
        }
        return new Ticket(fields[0], fields[1]);
    }

    int minutes() {
        return kind.equals("tire") ? 15 : 25;
    }
}
