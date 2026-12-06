package sample;

import java.util.Set;

record Request(String number, boolean existing, String mode) {
    static Request parse(String[] args) {
        if (args.length != 3) throw new IllegalArgumentException("需要编号、申请状态和签章模式");
        if (!args[0].matches("[A-Za-z0-9-]{1,32}")) throw new IllegalArgumentException("编号无效");
        if (!Set.of("new", "existing").contains(args[1])) throw new IllegalArgumentException("申请状态无效");
        if (!Set.of("normal", "temporary", "offline").contains(args[2])) {
            throw new IllegalArgumentException("签章模式无效");
        }
        return new Request(args[0], args[1].equals("existing"), args[2]);
    }
}
