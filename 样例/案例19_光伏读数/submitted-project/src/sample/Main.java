package sample;

import java.util.Arrays;
import java.util.List;

public final class Main {
    public static void main(String[] args) {
        try {
            if (args.length < 2 || args.length > 25) {
                throw new IllegalArgumentException("用法：读取模式 至少一个读数");
            }
            List<PowerReading> rows = Arrays.stream(args, 1, args.length)
                    .map(PowerReading::parse).toList();
            var result = new MeterAudit().report(new MeterSource(args[0], rows));
            System.out.printf("accepted=%d rejected=%d watts=%d source=%s%n", result.accepted(),
                    result.rejected(), result.watts(), result.source());
        } catch (MeterSource.Unavailable e) {
            System.err.println("读数源暂不可用");
            System.exit(3);
        } catch (IllegalArgumentException e) {
            System.err.println(e.getMessage());
            System.exit(2);
        }
    }
}
