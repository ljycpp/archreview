package sample;

import java.util.Arrays;
import java.util.stream.IntStream;

record ElevationInput(int width, int[] points) {
    static ElevationInput parse(String[] args) {
        if (args.length < 3) {
            throw new IllegalArgumentException("用法：manual 窗宽 海拔... 或 demo 窗宽 点数");
        }
        int width = Integer.parseInt(args[1]);
        int[] points;
        if (args[0].equals("demo") && args.length == 3) {
            int size = Integer.parseInt(args[2]);
            if (size < 1 || size > 256) {
                throw new IllegalArgumentException("点数须为 1 到 256");
            }
            points = IntStream.range(0, size).map(i -> 100 + i).toArray();
        } else if (args[0].equals("manual") && args.length <= 258) {
            points = Arrays.stream(args, 2, args.length).mapToInt(Integer::parseInt).toArray();
        } else {
            throw new IllegalArgumentException("输入须为 demo 窗宽 点数 或 manual 窗宽 海拔...");
        }
        if (width < 1 || width > points.length) {
            throw new IllegalArgumentException("窗宽须为 1 到点数");
        }
        for (int height : points) {
            if (height < -500 || height > 9000) {
                throw new IllegalArgumentException("海拔须为 -500 到 9000 米");
            }
        }
        return new ElevationInput(width, points);
    }
}
