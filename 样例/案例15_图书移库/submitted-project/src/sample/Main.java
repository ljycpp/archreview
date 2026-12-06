package sample;

import java.util.ArrayList;
import java.util.List;
import sample.catalog.SectionLedger;
import sample.transfer.MoveOrder;
import sample.transfer.Relocator;

public final class Main {
    public static void main(String[] args) {
        try {
            if (args.length < 1 || args.length > 16) {
                throw new IllegalArgumentException("请提供 1 到 16 条 编号:书区 调拨指令");
            }
            List<MoveOrder> orders = new ArrayList<>();
            for (String arg : args) {
                orders.add(MoveOrder.parse(arg));
            }
            new Relocator(new SectionLedger()).move(orders).forEach(System.out::println);
        } catch (IllegalArgumentException e) {
            System.err.println(e.getMessage());
            System.exit(2);
        }
    }
}
