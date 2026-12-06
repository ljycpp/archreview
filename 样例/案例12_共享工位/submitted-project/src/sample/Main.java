package sample;

public final class Main {
    public static void main(String[] args) {
        try {
            if (args.length != 3) {
                throw new IllegalArgumentException("用法：计划 开始分钟 结束分钟");
            }
            String plan = BookingDesk.planCode(args[0]);
            var request = new Interval(Integer.parseInt(args[1]), Integer.parseInt(args[2]));
            String decision = new BookingDesk().check(plan, request);
            System.out.println(decision + " limit=" + ReceiptGuide.limit(plan));
        } catch (NumberFormatException e) {
            System.err.println("预约时间须使用整数分钟");
            System.exit(2);
        } catch (IllegalArgumentException e) {
            System.err.println(e.getMessage());
            System.exit(2);
        }
    }
}
