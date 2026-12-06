package sample;

import java.util.Arrays;

public final class Main {
    public static void main(String[] args) {
        try {
            var input = ElevationInput.parse(args);
            var result = new RollingPeak().maxima(input.points(), input.width());
            System.out.println("maxima=" + Arrays.toString(result.values()) + " sampleReads=" + result.sampleReads());
        } catch (NumberFormatException e) {
            System.err.println("点数、窗口与海拔须为整数");
            System.exit(2);
        } catch (IllegalArgumentException e) {
            System.err.println(e.getMessage());
            System.exit(2);
        }
    }
}
