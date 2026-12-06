package sample;

final class RollingPeak {
    record Result(int[] values, int sampleReads) {}

    Result maxima(int[] data, int width) {
        int[] maxima = new int[data.length - width + 1];
        int reads = 0;
        for (int start = 0; start < maxima.length; start++) {
            int max = Integer.MIN_VALUE;
            for (int i = start; i < start + width; i++) {
                max = Math.max(max, data[i]);
                reads++;
            }
            maxima[start] = max;
        }
        return new Result(maxima, reads);
    }
}
