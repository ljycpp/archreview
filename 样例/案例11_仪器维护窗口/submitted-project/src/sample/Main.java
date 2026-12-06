package sample;

public final class Main {
    public static void main(String[] args) {
        try {
            if (args.length != 2) {
                throw new IllegalArgumentException("用法：仪器编号 数据模式");
            }
            var planner = new Planner(new WindowSource(args[1]));
            System.out.println(planner.lookup(args[0]));
        } catch (Planner.UnknownInstrument e) {
            System.out.println("空闲时段：无");
        } catch (WindowSource.Offline e) {
            System.err.println("维护目录暂不可用，请稍后重试");
            System.exit(3);
        } catch (IllegalArgumentException e) {
            System.err.println(e.getMessage());
            System.exit(2);
        }
    }
}
