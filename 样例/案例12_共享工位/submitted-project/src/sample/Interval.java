package sample;

public record Interval(int start, int end) {
    public Interval {
        if (start < 0 || end > 1440 || start >= end) {
            throw new IllegalArgumentException("时间范围须满足 0 <= 开始 < 结束 <= 1440");
        }
    }

    public int minutes() {
        return end - start;
    }

    public boolean overlaps(Interval other) {
        return start < other.end && other.start < end;
    }
}
